from unittest import mock, TestCase

from multiprocessing import Queue

import pysolr
import requests
from pysolr import SolrError
from sqlalchemy import text
from sqlalchemy.exc import DataError, OperationalError

from sir import config, indexing
from sir.indexing import queue_to_solr, send_data_to_solr, FAILED


class ReindexTest(TestCase):
    @mock.patch("sir.indexing.util.check_solr_cores_version")
    @mock.patch("sir.indexing._multiprocessed_import")
    def test_id_range(self, mock_import, mock_check):
        indexing.reindex({"entity_type": ["recording"], "start_id": 5, "end_id": 20})
        mock_import.assert_called_once_with(["recording"], start_id=5, end_id=20)


class QueueToSolrTest(TestCase):
    def setUp(self):
        self.queue = Queue()
        self.queue.put({"foo": "bar"})
        self.queue.put(None)

    @mock.patch.object(requests.Session, "get")
    @mock.patch.object(pysolr.Solr, "commit")
    @mock.patch.object(pysolr.Solr, "add")
    def test_normal_send(self, mock_add, mock_commit, mock_get):
        queue_to_solr(self.queue, 1, "test")
        expected = [mock.call([{"foo": "bar"}]), mock.call([]),]
        mock_add.assert_has_calls(expected)
        mock_commit.assert_called()

    @mock.patch.object(requests.Session, "get")
    @mock.patch.object(pysolr.Solr, "commit")
    @mock.patch.object(pysolr.Solr, "add")
    def test_queue_drained_send(self, mock_add, mock_commit, mock_get):
        queue_to_solr(self.queue, 2, "test")
        mock_add.assert_called_once_with([{"foo": "bar"}])
        mock_commit.assert_called()

    @mock.patch.object(requests.Session, "get")
    @mock.patch.object(pysolr.Solr, "commit")
    @mock.patch.object(pysolr.Solr, "add")
    def test_logs_total_and_commit(self, mock_add, mock_commit, mock_get):
        with self.assertLogs("sir", "INFO") as logs:
            queue_to_solr(self.queue, 2, "test")
        output = "\n".join(logs.output)
        self.assertIn("Sent 1 documents to the test core in total", output)
        self.assertIn("Committing changes to the test core", output)
        self.assertRegex(output, r"Committed changes to the test core in [0-9.]+ s")


class SendDataToSolrTest(TestCase):
    def setUp(self):
        self.solr_connection = mock.MagicMock()
        self.solr_connection.add = mock.MagicMock()

    def test_logs_first_and_last_document_ids(self):
        data = [{"mbid": "a"}, {"mbid": "b"}, {"mbid": "c"}]
        with self.assertLogs("sir", "INFO") as logs:
            send_data_to_solr(self.solr_connection, data)
        self.assertIn("3 documents to Solr, from mbid a to c",
                      logs.output[0])

    def test_logs_first_and_last_internal_ids(self):
        data = [{"id": 1}, {"id": 7}]
        with self.assertLogs("sir", "INFO") as logs:
            send_data_to_solr(self.solr_connection, data)
        self.assertIn("2 documents to Solr, from id 1 to 7",
                      logs.output[0])

    def test_normal_send(self):
        send_data_to_solr(self.solr_connection, [{"foo": "bar"}])
        expected = [mock.call([{"foo": "bar"}])]
        calls = self.solr_connection.add.call_args_list
        self.assertEqual(calls, expected)

    def test_fail_send(self):
        self.solr_connection.add.side_effect = SolrError('Test Error')
        self.assertFalse(FAILED.value)
        send_data_to_solr(self.solr_connection, [{"foo": "bar"}])
        self.assertTrue(FAILED.value)

class LiveIndexFailTest(TestCase):
    @mock.patch.object(indexing, '_multiprocessed_import')
    def test_solr_add_failure_reaches_caller(self, run_import):
        self.addCleanup(setattr, FAILED, 'value', False)
        run_import.side_effect = lambda *args, **kwargs: setattr(FAILED, 'value', True)
        with self.assertRaisesRegex(Exception, 'Post to Solr failed'):
            indexing.live_index({'recording': [1]})


class DatabaseReadRetryTest(TestCase):
    def setUp(self):
        config.read_config()
        self.wait = self.enterContext(mock.patch.object(indexing, '_sleep'))

    def test_live_worker_recovers_from_a_dropped_connection(self):
        sessions = []

        def read(session, *args):
            sessions.append(session)
            if len(sessions) == 1:
                session.connection().connection.driver_connection.close()
            return session.scalar(text('SELECT 1'))

        with mock.patch.object(indexing, 'live_index_entity', read):
            result = indexing._index_entity_process_wrapper(
                ('recording', [42], None), live=True)
        self.assertEqual(result, 1)
        self.assertIsNot(sessions[0], sessions[1])
        self.wait.assert_called_once()

    def test_reindex_aborts_after_capped_backoff_for_a_server_error(self):
        def fail_query(session, *args):
            session.scalar(text('SELECT 1'))
            raise OperationalError('SELECT 1', None, Exception('server closed'))

        with mock.patch.object(indexing, 'uniform', return_value=1), \
                mock.patch.object(indexing, 'index_entity',
                                  side_effect=fail_query) as read:
            with self.assertRaises(indexing.SIR_EXIT) as caught:
                indexing._index_entity_process_wrapper(('recording', (1, 10), None))
        self.assertIsInstance(caught.exception.__cause__, OperationalError)
        self.assertEqual(read.call_count, 7)
        self.assertEqual(self.wait.call_args_list,
                         [mock.call(s) for s in (3, 5, 9, 17, 33, 64)])

    def test_query_error_is_not_retried(self):
        def fail_query(session, *args):
            session.scalar(text('SELECT 1 / 0'))

        with mock.patch.object(indexing, 'index_entity',
                               side_effect=fail_query) as read:
            with self.assertRaises(indexing.SIR_EXIT) as caught:
                indexing._index_entity_process_wrapper(('recording', (1, 10), None))
        self.assertIsInstance(caught.exception.__cause__, DataError)
        read.assert_called_once()
        self.wait.assert_not_called()

    def test_application_error_propagates_immediately(self):
        read = mock.Mock(side_effect=ValueError('invalid document'))
        with self.assertRaisesRegex(ValueError, 'invalid document'):
            indexing._read_with_retry(read, 'recording')
        read.assert_called_once()


class InterruptibleSleepTest(TestCase):
    def setUp(self):
        self.addCleanup(setattr, indexing.PROCESS_FLAG, 'value', True)

    def test_sleeps_in_slices(self):
        with mock.patch.object(indexing.time, 'sleep') as sleep:
            indexing._sleep(indexing._SLEEP_SLICE * 2 + 0.1)
        self.assertGreaterEqual(sleep.call_count, 3)
        self.assertTrue(all(c.args[0] <= indexing._SLEEP_SLICE
                            for c in sleep.call_args_list))

    def test_raises_when_flag_cleared_during_sleep(self):
        def stop(_):
            indexing.PROCESS_FLAG.value = False

        with mock.patch.object(indexing.time, 'sleep', side_effect=stop) as sleep:
            with self.assertRaises(indexing.SIR_EXIT):
                indexing._sleep(60)
        sleep.assert_called_once()


class ProgressMessagesTest(TestCase):
    def test_plan(self):
        self.assertEqual(
            indexing._plan_message("work", [(1, 20), (20, 40), (40, None)]),
            "work: 3 batches from id 1 to the end of the table")
        self.assertEqual(
            indexing._plan_message("work", [(5, 13), (13, 20)]),
            "work: 2 batches from id 5 to 20 (excluded)")
        self.assertEqual(indexing._plan_message("work", []),
                         "work: nothing to import")

    def test_progress(self):
        self.assertEqual(
            indexing._progress_message("work", 3, 12, 60000, 120.0),
            "work: 3/12 batches done, 60000 documents read, 500 documents/s")
        self.assertEqual(
            indexing._progress_message("work", 0, 12, 0, 0.0),
            "work: 0/12 batches done, 0 documents read, 0 documents/s")

