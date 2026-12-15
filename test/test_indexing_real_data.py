import os
import unittest
from pprint import pprint
from queue import Queue
from datetime import datetime, timezone

from sqlalchemy import text
from sqlalchemy.orm import Session

from sir import querying, util, config
from sir.indexing import index_entity
from sir.schema import SCHEMA


class IndexingTestCase(unittest.TestCase):
    TEST_SQL_FILES_DIR = os.path.join(
        os.path.dirname(os.path.realpath(__file__)), 'sql')

    @classmethod
    def setUpClass(cls):
        config.read_config()

    def setUp(self):
        self.connection = util.engine().connect()
        self.transaction = self.connection.begin()
        self.session = Session(bind=self.connection)
        self.maxDiff = None

    def tearDown(self):
        self.session.close()
        self.transaction.rollback()
        self.connection.close()

    def _test_index_entity(self, entity, expected_messages, key="mbid"):
        with open(
            os.path.join(self.TEST_SQL_FILES_DIR, f"{entity}.sql"),
            encoding="utf-8"
        ) as f:
            self.session.execute(text(f.read()))

        bounds = querying.iter_bounds(
            self.session, SCHEMA[entity].model, 100, 0
        )

        queue = Queue()
        read = index_entity(self.session, entity, bounds[0], queue)

        received_messages = []
        while not queue.empty():
            received_messages.append(queue.get_nowait())
        pprint(received_messages, indent=4)
        self.assertEqual(read, len(received_messages))

        self.assertEqual(len(expected_messages), len(received_messages))
        expected = {x[key]: x for x in expected_messages}
        received = {x[key]: x for x in received_messages}
        self.assertEqual(len(expected_messages), len(expected),
                         f"Expected messages for {entity} (from this file) "
                         f"have duplicate {key} keys")
        self.assertEqual(len(received_messages), len(received),
                         f"Received messages for {entity} (from .sql file) "
                         f"have duplicate {key} keys")
        for expected_key, expected_val in expected.items():
            self.assertIn(expected_key, received)
            received_val = received[expected_key]
            self.assertCountEqual(expected_val.keys(), received_val.keys())
            for k, v in expected_val.items():
                if isinstance(v, list):
                    self.assertCountEqual(v, received_val[k])
                else:
                    self.assertEqual(v, received_val[k])

    def test_index_area(self):
        expected = [
            {
                '_store': '<ns0:area-list xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:area id="89a675c2-3e37-3518-b83c-418bad59a85a" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>Europe</ns0:name><ns0:sort-name>Europe</ns0:sort-name><ns0:iso-3166-1-code-list><ns0:iso-3166-1-code>XE</ns0:iso-3166-1-code></ns0:iso-3166-1-code-list><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:area></ns0:area-list>',
                'area': u'Europe',
                'iso1': u'XE',
                'ended': 'false',
                'mbid': '89a675c2-3e37-3518-b83c-418bad59a85a',
                'type': u'Country'
            },
            {
                '_store': '<ns0:area-list xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:area id="489ce91b-6658-3307-9877-795b68554c98" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>United States</ns0:name><ns0:sort-name>United States</ns0:sort-name><ns0:iso-3166-1-code-list><ns0:iso-3166-1-code>US</ns0:iso-3166-1-code></ns0:iso-3166-1-code-list><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:area></ns0:area-list>',
                'area': u'United States',
                'iso1': u'US',
                'ended': 'false',
                'mbid': '489ce91b-6658-3307-9877-795b68554c98',
                'type': u'Country'
            },
            {
                '_store': '<ns0:area-list xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:area id="8a754a16-0027-3a29-b6d7-2b40ea0481ed" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>United Kingdom</ns0:name><ns0:sort-name>United Kingdom</ns0:sort-name><ns0:iso-3166-1-code-list><ns0:iso-3166-1-code>GB</ns0:iso-3166-1-code></ns0:iso-3166-1-code-list><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:area></ns0:area-list>',
                'area': u'United Kingdom',
                'iso1': u'GB',
                'ended': 'false',
                'mbid': '8a754a16-0027-3a29-b6d7-2b40ea0481ed',
                'type': u'Country'
            },
            {
                '_store': '<ns0:area-list xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:area id="2db42837-c832-3c27-b4a3-08198f75693c" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>Japan</ns0:name><ns0:sort-name>Japan</ns0:sort-name><ns0:iso-3166-1-code-list><ns0:iso-3166-1-code>JP</ns0:iso-3166-1-code></ns0:iso-3166-1-code-list><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:area></ns0:area-list>',
                'area': u'Japan',
                'iso1': u'JP',
                'ended': 'false',
                'mbid': '2db42837-c832-3c27-b4a3-08198f75693c',
                'type': u'Country'
            },
            {
                '_store': '<ns0:area-list xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:area id="85752fda-13c4-31a3-bee5-0e5cb1f51dad" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>Germany</ns0:name><ns0:sort-name>Germany</ns0:sort-name><ns0:iso-3166-1-code-list><ns0:iso-3166-1-code>DE</ns0:iso-3166-1-code></ns0:iso-3166-1-code-list><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:area></ns0:area-list>',
                'area': u'Germany',
                'iso1': u'DE',
                'ended': 'false',
                'mbid': '85752fda-13c4-31a3-bee5-0e5cb1f51dad',
                'type': u'Country'
            },
            {
                '_store': '<ns0:area-list xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:area id="106e0bec-b638-3b37-b731-f53d507dc00e" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>Australia</ns0:name><ns0:sort-name>Australia</ns0:sort-name><ns0:iso-3166-1-code-list><ns0:iso-3166-1-code>AU</ns0:iso-3166-1-code></ns0:iso-3166-1-code-list><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span><ns0:alias-list><ns0:alias sort-name="&#12458;&#12540;&#12473;&#12488;&#12521;&#12522;&#12450;">&#12458;&#12540;&#12473;&#12488;&#12521;&#12522;&#12450;</ns0:alias></ns0:alias-list></ns0:area></ns0:area-list>',
                'sortname': u'\u30aa\u30fc\u30b9\u30c8\u30e9\u30ea\u30a2',
                'ended': 'false',
                'area': u'Australia',
                'iso1': u'AU',
                'alias': u'\u30aa\u30fc\u30b9\u30c8\u30e9\u30ea\u30a2',
                'mbid': '106e0bec-b638-3b37-b731-f53d507dc00e',
                'type': u'Country'
            },
            {
                '_store': '<ns0:area-list xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:area id="3f179da4-83c6-4a28-a627-e46b4a8ff1ed" type="City" type-id="6fd8f29a-3d0a-32fc-980d-ea697b69da78"><ns0:name>Sydney</ns0:name><ns0:sort-name>Sydney</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span><ns0:relation-list target-type="area"><ns0:relation type="part of" type-id="de7cc874-8b1b-3a05-8272-f3834c968fb7"><ns0:target>106e0bec-b638-3b37-b731-f53d507dc00e</ns0:target><ns0:direction>backward</ns0:direction><ns0:area id="106e0bec-b638-3b37-b731-f53d507dc00e" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>Australia</ns0:name><ns0:sort-name>Australia</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:area></ns0:relation></ns0:relation-list></ns0:area></ns0:area-list>',
                'ended': 'false',
                'mbid': '3f179da4-83c6-4a28-a627-e46b4a8ff1ed',
                'type': u'City',
                'area': u'Sydney'
            }
        ]
        self._test_index_entity("area", expected)

    def test_index_artist(self):
        expected = [
            {
                'comment': u'Yet Another Test Artist',
                'begin': '2008-01-02',
                'endarea': u'United Kingdom',
                'end': '2009-03-04',
                'sortname': u'Artist, Test',
                'artist': u'Test Artist',
                'country': u'GB',
                'area': u'United Kingdom',
                'ended': 'true',
                'mbid': '745c079d-374e-4436-9448-da92dedef3ce',
                'gender': u'Male',
                '_store': '<ns0:artist xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="745c079d-374e-4436-9448-da92dedef3ce" type="Person" type-id="b6e035f4-3ce9-331c-97df-83397230b0df"><ns0:name>Test Artist</ns0:name><ns0:sort-name>Artist, Test</ns0:sort-name><ns0:gender id="36d3d30a-839d-3eda-8cb3-29be4384e4a9">male</ns0:gender><ns0:country>GB</ns0:country><ns0:area id="8a754a16-0027-3a29-b6d7-2b40ea0481ed" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>United Kingdom</ns0:name><ns0:sort-name>United Kingdom</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:area><ns0:begin-area id="8a754a16-0027-3a29-b6d7-2b40ea0481ed" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>United Kingdom</ns0:name><ns0:sort-name>United Kingdom</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:begin-area><ns0:end-area id="8a754a16-0027-3a29-b6d7-2b40ea0481ed" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>United Kingdom</ns0:name><ns0:sort-name>United Kingdom</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:end-area><ns0:disambiguation>Yet Another Test Artist</ns0:disambiguation><ns0:life-span><ns0:begin>2008-01-02</ns0:begin><ns0:end>2009-03-04</ns0:end><ns0:ended>true</ns0:ended></ns0:life-span></ns0:artist>',
                'type': u'Person',
                'beginarea': u'United Kingdom'
            },
            {
                'ended': 'false',
                'mbid': 'ca4c2228-227c-4904-932a-dff442c091ea',
                '_store': '<ns0:artist xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="ca4c2228-227c-4904-932a-dff442c091ea"><ns0:name>Annotated Artist B</ns0:name><ns0:sort-name>Annotated Artist B</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:artist>',
                'sortname': u'Annotated Artist B',
                'artist': u'Annotated Artist B'
            },
            {
                'ended': 'false',
                'mbid': 'dc19b13a-5ca5-44f5-8f0e-0c37a8ab1958',
                '_store': '<ns0:artist xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="dc19b13a-5ca5-44f5-8f0e-0c37a8ab1958"><ns0:name>Annotated Artist A</ns0:name><ns0:sort-name>Annotated Artist A</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:artist>',
                'sortname': u'Annotated Artist A',
                'artist': u'Annotated Artist A'
            },
            {
                'ended': 'false',
                'mbid': '945c079d-374e-4436-9448-da92dedef3cf',
                '_store': '<ns0:artist xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="945c079d-374e-4436-9448-da92dedef3cf"><ns0:name>Minimal Artist</ns0:name><ns0:sort-name>Minimal Artist</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:artist>',
                'sortname': u'Minimal Artist',
                'artist': u'Minimal Artist'
            }
        ]
        self._test_index_entity("artist", expected)

    def test_index_editor(self):
        expected = [
            {
                'bio': u'ModBot is a bot used by the MusicBrainz Server to perform a variety of automated functions. \\r+',
                '_store': '<ns0:editor xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="4"><ns0:name>ModBot</ns0:name><ns0:bio>ModBot is a bot used by the MusicBrainz Server to perform a variety of automated functions. \\r+</ns0:bio></ns0:editor>',
                'id': 4, 'editor': u'ModBot'
            },
            {
                'bio': u'biography',
                '_store': '<ns0:editor xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="1"><ns0:name>new_editor</ns0:name><ns0:bio>biography</ns0:bio></ns0:editor>',
                'id': 1,
                'editor': u'new_editor'
            },
            {
                'bio': u'second biography',
                '_store': '<ns0:editor xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="2"><ns0:name>Alice</ns0:name><ns0:bio>second biography</ns0:bio></ns0:editor>',
                'id': 2,
                'editor': u'Alice'
            },
            {
                'bio': u'donation check test user',
                '_store': '<ns0:editor xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="3"><ns0:name>kuno</ns0:name><ns0:bio>donation check test user</ns0:bio></ns0:editor>',
                'id': 3,
                'editor': u'kuno'
            },
            {
                'bio': u'out of range dates',
                '_store': '<ns0:editor xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="5"><ns0:name>far_future</ns0:name><ns0:bio>out of range dates</ns0:bio></ns0:editor>',
                'id': 5,
                'editor': u'far_future'
            }
        ]
        self._test_index_entity("editor", expected, key="id")

    def test_index_genre(self):
        expected = [
            {
                'comment': u'wump wump',
                '_store': '<ns0:genre xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="1b50083b-1afa-4778-82c8-548b309af783"><ns0:name>dubstep</ns0:name><ns0:disambiguation>wump wump</ns0:disambiguation><ns0:alias-list><ns0:alias sort-name="A Test Alias">A Test Alias</ns0:alias></ns0:alias-list></ns0:genre>',
                'alias': u'A Test Alias',
                'mbid': '1b50083b-1afa-4778-82c8-548b309af783',
                'genre': u'dubstep',
                'sortname': u'A Test Alias',
            }
        ]
        self._test_index_entity("genre", expected)

    def test_index_instrument(self):
        # Klavier/piano is present in the test database by default so account for that
        expected = [
            {
                '_store': '<ns0:instrument xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="b3eac5f9-7859-4416-ac39-7154e2e8d348" type="String instrument" type-id="cc00f97f-cf3d-3ae2-9163-041cb1a0d726"><ns0:name>piano</ns0:name><ns0:alias-list><ns0:alias locale="de" sort-name="Klavier" type="Instrument name" type-id="2322fc94-fbf3-3c09-b23c-aa5ec8d14fcd" primary="primary">Klavier</ns0:alias></ns0:alias-list></ns0:instrument>',
                'alias': 'Klavier',
                'instrument': 'piano',
                'mbid': 'b3eac5f9-7859-4416-ac39-7154e2e8d348',
                'type': 'String instrument'
            },
            {
                'comment': u'Yet Another Test Instrument',
                '_store': '<ns0:instrument xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="745c079d-374e-4436-9448-da92dedef3ce" type="String instrument" type-id="cc00f97f-cf3d-3ae2-9163-041cb1a0d726"><ns0:name>Test Instrument</ns0:name><ns0:disambiguation>Yet Another Test Instrument</ns0:disambiguation><ns0:description>This is a description!</ns0:description></ns0:instrument>',
                'description': u'This is a description!',
                'instrument': u'Test Instrument',
                'mbid': '745c079d-374e-4436-9448-da92dedef3ce',
                'type': u'String instrument'
            },
            {
                'instrument': u'Minimal Instrument 2',
                'mbid': 'a56d18ae-485f-5547-a559-eba3efef04d0',
                '_store': '<ns0:instrument xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="a56d18ae-485f-5547-a559-eba3efef04d0"><ns0:name>Minimal Instrument 2</ns0:name></ns0:instrument>'
            },
            {
                'instrument': u'Minimal Instrument',
                'mbid': '945c079d-374e-4436-9448-da92dedef3cf',
                '_store': '<ns0:instrument xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="945c079d-374e-4436-9448-da92dedef3cf"><ns0:name>Minimal Instrument</ns0:name></ns0:instrument>'
            }
        ]
        self._test_index_entity("instrument", expected)

    def test_index_label(self):
        expected = [
            {
                'comment': u'Sheffield based electronica label',
                'begin': '1989-02-03',
                'code': 2070,
                'end': '2008-05-19',
                'area': u'United Kingdom',
                'country': u'GB',
                'label': u'Warp Records',
                'ended': 'true',
                'mbid': '46f0f4cd-8aab-4b33-b698-f459faf64190',
                '_store': '<ns0:label xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="46f0f4cd-8aab-4b33-b698-f459faf64190" type="Production" type-id="a2426aab-2dd4-339c-b47d-b4923a241678"><ns0:name>Warp Records</ns0:name><ns0:sort-name>Warp Records</ns0:sort-name><ns0:label-code>2070</ns0:label-code><ns0:disambiguation>Sheffield based electronica label</ns0:disambiguation><ns0:country>GB</ns0:country><ns0:area id="8a754a16-0027-3a29-b6d7-2b40ea0481ed" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>United Kingdom</ns0:name><ns0:sort-name>United Kingdom</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:area><ns0:life-span><ns0:begin>1989-02-03</ns0:begin><ns0:end>2008-05-19</ns0:end><ns0:ended>true</ns0:ended></ns0:life-span></ns0:label>',
                'type': u'Production'
            },
            {
                'ended': 'false',
                'mbid': 'f2a9a3c0-72e3-11de-8a39-0800200c9a66',
                '_store': '<ns0:label xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="f2a9a3c0-72e3-11de-8a39-0800200c9a66"><ns0:name>To Merge</ns0:name><ns0:sort-name>To Merge</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:label>',
                'label': u'To Merge'
            },
            {
                'begin': '1953-03-15',
                'end': '1991-11-27',
                'area': u'Soviet Union',
                'country': u'SU',
                'label': u'U.S.S.R. Ministry of Culture',
                'ended': 'true',
                'mbid': '449ddb7e-4e92-41eb-a683-5bbcc7fd7d4a',
                '_store': '<ns0:label xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="449ddb7e-4e92-41eb-a683-5bbcc7fd7d4a"><ns0:name>U.S.S.R. Ministry of Culture</ns0:name><ns0:sort-name>U.S.S.R. Ministry of Culture</ns0:sort-name><ns0:country>SU</ns0:country><ns0:area id="32f90933-b4b4-3248-b98c-e573d5329f57" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>Soviet Union</ns0:name><ns0:sort-name>Soviet Union</ns0:sort-name><ns0:life-span><ns0:begin>1922</ns0:begin><ns0:end>1991</ns0:end><ns0:ended>true</ns0:ended></ns0:life-span></ns0:area><ns0:life-span><ns0:begin>1953-03-15</ns0:begin><ns0:end>1991-11-27</ns0:end><ns0:ended>true</ns0:ended></ns0:life-span></ns0:label>'
             }
        ]
        self._test_index_entity("label", expected)

    def test_index_place(self):
        expected = [
            {
                'comment': u'A PLACE!',
                'begin': '2013',
                '_store': '<ns0:place xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="df9269dd-0470-4ea2-97e8-c11e46080edd" type="Venue" type-id="cd92781a-a73f-30e8-a430-55d7521338db"><ns0:name>A Test Place</ns0:name><ns0:disambiguation>A PLACE!</ns0:disambiguation><ns0:address>An Address</ns0:address><ns0:coordinates><ns0:latitude>0.323</ns0:latitude><ns0:longitude>1.234</ns0:longitude></ns0:coordinates><ns0:area id="89a675c2-3e37-3518-b83c-418bad59a85a" type="Country" type-id="06dd0ae4-8c74-30bb-b43d-95dcedf961de"><ns0:name>Europe</ns0:name><ns0:sort-name>Europe</ns0:sort-name><ns0:life-span><ns0:ended>false</ns0:ended></ns0:life-span></ns0:area><ns0:life-span><ns0:begin>2013</ns0:begin><ns0:ended>false</ns0:ended></ns0:life-span><ns0:alias-list><ns0:alias sort-name="A Test Alias">A Test Alias</ns0:alias></ns0:alias-list></ns0:place>',
                'area': u'Europe',
                'long': 1.234,
                'alias': u'A Test Alias',
                'mbid': 'df9269dd-0470-4ea2-97e8-c11e46080edd',
                'ended': 'false',
                'address': u'An Address',
                'lat': 0.323,
                'place': u'A Test Place',
                'type': u'Venue'
            }
        ]
        self._test_index_entity("place", expected)

    def test_index_recording(self):
        expected = [
            {
                'primarytype': u'Album',
                'firstreleasedate': '2007',
                '_store': '<ns0:recording xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="54b9d183-7dab-42ba-94a3-7388a66604b8"><ns0:title>King of the Mountain</ns0:title><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Artist</ns0:name><ns0:artist id="945c079d-374e-4436-9448-da92dedef3cf"><ns0:name>Artist</ns0:name><ns0:sort-name>Artist</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:first-release-date>2007</ns0:first-release-date><ns0:release-list><ns0:release id="f205627f-b70a-409d-adbe-66289b614e80"><ns0:title>Aerial</ns0:title><ns0:release-group id="7c3218d7-75e0-4e8c-971f-f097b6c308c5" type="Album" type-id="f529b476-6e62-324f-b0aa-1f3e33d313fc"><ns0:title>Aerial</ns0:title><ns0:primary-type id="f529b476-6e62-324f-b0aa-1f3e33d313fc">Album</ns0:primary-type></ns0:release-group><ns0:medium-list count="2"><ns0:track-count>5</ns0:track-count><ns0:medium id="6e8ede88-4145-4412-8951-9e5ba757ea29"><ns0:position>1</ns0:position><ns0:format>Format</ns0:format><ns0:track-list count="5" offset="0"><ns0:track id="66c2ebff-86a8-4e12-a9a2-1650fb97d9d8"><ns0:number>1</ns0:number><ns0:title>King of the Mountain</ns0:title></ns0:track></ns0:track-list></ns0:medium></ns0:medium-list></ns0:release></ns0:release-list></ns0:recording>',
                'tracks': 5,
                'format': u'Format',
                'creditname': u'Artist',
                'reid': 'f205627f-b70a-409d-adbe-66289b614e80',
                'artist': u'Artist',
                'mbid': '54b9d183-7dab-42ba-94a3-7388a66604b8',
                'arid': '945c079d-374e-4436-9448-da92dedef3cf',
                'number': u'1',
                'recording': u'King of the Mountain',
                'tid': '66c2ebff-86a8-4e12-a9a2-1650fb97d9d8',
                'artistname': u'Artist',
                'video': 'f',
                'rgid': '7c3218d7-75e0-4e8c-971f-f097b6c308c5',
                'tracksrelease': 5,
                'release': u'Aerial',
                'position': 1,
                'tnum': 1
            },
            {
                '_store': '<ns0:recording xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="07614140-8bb8-4db9-9dcc-0917c3a8471b"><ns0:title>Joanni</ns0:title><ns0:length>296160</ns0:length><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Artist</ns0:name><ns0:artist id="945c079d-374e-4436-9448-da92dedef3cf"><ns0:name>Artist</ns0:name><ns0:sort-name>Artist</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit></ns0:recording>',
                'qdur': 148,
                'artist': u'Artist',
                'creditname': u'Artist',
                'artistname': u'Artist',
                'arid': '945c079d-374e-4436-9448-da92dedef3cf',
                'recording': u'Joanni',
                'mbid': '07614140-8bb8-4db9-9dcc-0917c3a8471b',
                'video': 'f',
                'dur': 296160
            },
            {
                'tnum': 5,
                'primarytype': u'Album',
                '_store': '<ns0:recording xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="44f52946-0c98-47ba-ba60-964774db56f0"><ns0:title>How to Be Invisible</ns0:title><ns0:length>332613</ns0:length><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Artist</ns0:name><ns0:artist id="945c079d-374e-4436-9448-da92dedef3cf"><ns0:name>Artist</ns0:name><ns0:sort-name>Artist</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:first-release-date>2007</ns0:first-release-date><ns0:release-list><ns0:release id="f205627f-b70a-409d-adbe-66289b614e80"><ns0:title>Aerial</ns0:title><ns0:release-group id="7c3218d7-75e0-4e8c-971f-f097b6c308c5" type="Album" type-id="f529b476-6e62-324f-b0aa-1f3e33d313fc"><ns0:title>Aerial</ns0:title><ns0:primary-type id="f529b476-6e62-324f-b0aa-1f3e33d313fc">Album</ns0:primary-type></ns0:release-group><ns0:medium-list count="2"><ns0:track-count>5</ns0:track-count><ns0:medium id="6e8ede88-4145-4412-8951-9e5ba757ea29"><ns0:position>1</ns0:position><ns0:format>Format</ns0:format><ns0:track-list count="5" offset="4"><ns0:track id="849dc232-c33a-4611-a6a5-5a0969d63422"><ns0:number>5</ns0:number><ns0:title>How to Be Invisible</ns0:title><ns0:length>332613</ns0:length></ns0:track></ns0:track-list></ns0:medium></ns0:medium-list></ns0:release></ns0:release-list></ns0:recording>',
                'qdur': 166,
                'number': u'5',
                'video': 'f',
                'recording': u'How to Be Invisible',
                'creditname': u'Artist',
                'arid': '945c079d-374e-4436-9448-da92dedef3cf',
                'tracksrelease': 5,
                'tid': '849dc232-c33a-4611-a6a5-5a0969d63422',
                'dur': 332613,
                'firstreleasedate': '2007',
                'format': u'Format',
                'rgid': '7c3218d7-75e0-4e8c-971f-f097b6c308c5',
                'artistname': u'Artist', 'artist': u'Artist',
                'tracks': 5,
                'reid': 'f205627f-b70a-409d-adbe-66289b614e80',
                'mbid': '44f52946-0c98-47ba-ba60-964774db56f0',
                'release': u'Aerial',
                'position': 1
            },
            {
                'tnum': 4,
                'primarytype': u'Album',
                '_store': '<ns0:recording xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="b1d58a57-a0f3-4db8-aa94-868cdc7bc3bb"><ns0:title>Mrs. Bartolozzi</ns0:title><ns0:length>358960</ns0:length><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Artist</ns0:name><ns0:artist id="945c079d-374e-4436-9448-da92dedef3cf"><ns0:name>Artist</ns0:name><ns0:sort-name>Artist</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:first-release-date>2007</ns0:first-release-date><ns0:release-list><ns0:release id="f205627f-b70a-409d-adbe-66289b614e80"><ns0:title>Aerial</ns0:title><ns0:release-group id="7c3218d7-75e0-4e8c-971f-f097b6c308c5" type="Album" type-id="f529b476-6e62-324f-b0aa-1f3e33d313fc"><ns0:title>Aerial</ns0:title><ns0:primary-type id="f529b476-6e62-324f-b0aa-1f3e33d313fc">Album</ns0:primary-type></ns0:release-group><ns0:medium-list count="2"><ns0:track-count>5</ns0:track-count><ns0:medium id="6e8ede88-4145-4412-8951-9e5ba757ea29"><ns0:position>1</ns0:position><ns0:format>Format</ns0:format><ns0:track-list count="5" offset="3"><ns0:track id="6c04d03c-4995-43be-8530-215ca911dcbf"><ns0:number>4</ns0:number><ns0:title>Mrs. Bartolozzi</ns0:title><ns0:length>358960</ns0:length></ns0:track></ns0:track-list></ns0:medium></ns0:medium-list></ns0:release></ns0:release-list></ns0:recording>',
                'qdur': 179,
                'number': u'4',
                'video': 'f',
                'recording': u'Mrs. Bartolozzi',
                'creditname': u'Artist',
                'arid': '945c079d-374e-4436-9448-da92dedef3cf',
                'tracksrelease': 5,
                'tid': '6c04d03c-4995-43be-8530-215ca911dcbf',
                'dur': 358960,
                'firstreleasedate': '2007',
                'format': u'Format',
                'rgid': '7c3218d7-75e0-4e8c-971f-f097b6c308c5',
                'artistname': u'Artist',
                'artist': u'Artist',
                'tracks': 5,
                'reid': 'f205627f-b70a-409d-adbe-66289b614e80',
                'mbid': 'b1d58a57-a0f3-4db8-aa94-868cdc7bc3bb',
                'release': u'Aerial',
                'position': 1
            },
            {
                'tnum': 3,
                'primarytype': u'Album',
                '_store': '<ns0:recording xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="ae674299-2824-4500-9516-653ac1bc6f80"><ns0:title>Bertie</ns0:title><ns0:length>258839</ns0:length><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Artist</ns0:name><ns0:artist id="945c079d-374e-4436-9448-da92dedef3cf"><ns0:name>Artist</ns0:name><ns0:sort-name>Artist</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:first-release-date>2007</ns0:first-release-date><ns0:release-list><ns0:release id="f205627f-b70a-409d-adbe-66289b614e80"><ns0:title>Aerial</ns0:title><ns0:release-group id="7c3218d7-75e0-4e8c-971f-f097b6c308c5" type="Album" type-id="f529b476-6e62-324f-b0aa-1f3e33d313fc"><ns0:title>Aerial</ns0:title><ns0:primary-type id="f529b476-6e62-324f-b0aa-1f3e33d313fc">Album</ns0:primary-type></ns0:release-group><ns0:medium-list count="2"><ns0:track-count>5</ns0:track-count><ns0:medium id="6e8ede88-4145-4412-8951-9e5ba757ea29"><ns0:position>1</ns0:position><ns0:format>Format</ns0:format><ns0:track-list count="5" offset="2"><ns0:track id="f891acda-39d6-4a7f-a9d1-dd87b7c46a0a"><ns0:number>3</ns0:number><ns0:title>Bertie</ns0:title><ns0:length>258839</ns0:length></ns0:track></ns0:track-list></ns0:medium></ns0:medium-list></ns0:release></ns0:release-list></ns0:recording>',
                'qdur': 129,
                'number': u'3',
                'video': 'f',
                'recording': u'Bertie',
                'creditname': u'Artist',
                'arid': '945c079d-374e-4436-9448-da92dedef3cf',
                'tracksrelease': 5,
                'tid': 'f891acda-39d6-4a7f-a9d1-dd87b7c46a0a',
                'dur': 258839,
                'firstreleasedate': '2007',
                'format': u'Format',
                'rgid': '7c3218d7-75e0-4e8c-971f-f097b6c308c5',
                'artistname': u'Artist',
                'artist': u'Artist',
                'tracks': 5,
                'reid': 'f205627f-b70a-409d-adbe-66289b614e80',
                'mbid': 'ae674299-2824-4500-9516-653ac1bc6f80',
                'release': u'Aerial',
                'position': 1
            },
            {
                'tnum': 2,
                'primarytype': u'Album',
                '_store': '<ns0:recording xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="659f405b-b4ee-4033-868a-0daa27784b89"><ns0:title>&#960;</ns0:title><ns0:length>369680</ns0:length><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Artist</ns0:name><ns0:artist id="945c079d-374e-4436-9448-da92dedef3cf"><ns0:name>Artist</ns0:name><ns0:sort-name>Artist</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:first-release-date>2007</ns0:first-release-date><ns0:release-list><ns0:release id="f205627f-b70a-409d-adbe-66289b614e80"><ns0:title>Aerial</ns0:title><ns0:release-group id="7c3218d7-75e0-4e8c-971f-f097b6c308c5" type="Album" type-id="f529b476-6e62-324f-b0aa-1f3e33d313fc"><ns0:title>Aerial</ns0:title><ns0:primary-type id="f529b476-6e62-324f-b0aa-1f3e33d313fc">Album</ns0:primary-type></ns0:release-group><ns0:medium-list count="2"><ns0:track-count>5</ns0:track-count><ns0:medium id="6e8ede88-4145-4412-8951-9e5ba757ea29"><ns0:position>1</ns0:position><ns0:format>Format</ns0:format><ns0:track-list count="5" offset="1"><ns0:track id="b0caa7d1-0d1e-483e-b22b-ec6ab7fada06"><ns0:number>2</ns0:number><ns0:title>&#960;</ns0:title><ns0:length>369680</ns0:length></ns0:track></ns0:track-list></ns0:medium></ns0:medium-list></ns0:release></ns0:release-list></ns0:recording>',
                'qdur': 184,
                'number': u'2',
                'video': 'f',
                'recording': u'\u03c0',
                'creditname': u'Artist',
                'arid': '945c079d-374e-4436-9448-da92dedef3cf',
                'tracksrelease': 5,
                'tid': 'b0caa7d1-0d1e-483e-b22b-ec6ab7fada06',
                'dur': 369680,
                'firstreleasedate': '2007',
                'format': u'Format',
                'rgid': '7c3218d7-75e0-4e8c-971f-f097b6c308c5',
                'artistname': u'Artist',
                'artist': u'Artist',
                'tracks': 5,
                'reid': 'f205627f-b70a-409d-adbe-66289b614e80',
                'mbid': '659f405b-b4ee-4033-868a-0daa27784b89',
                'release': u'Aerial',
                'position': 1
            }
        ]
        self._test_index_entity("recording", expected)

    def test_index_release(self):
        expected = [
            {
                'primarytype': u'Album',
                '_store': '<ns0:release xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="7a906020-72db-11de-8a39-0800200c9a66"><ns0:title>Release #2</ns0:title><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Name</ns0:name><ns0:artist id="a9d99e40-72d7-11de-8a39-0800200c9a66"><ns0:name>Name</ns0:name><ns0:sort-name>Name</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:release-group id="3b4faa80-72d9-11de-8a39-0800200c9a66" type="Album" type-id="f529b476-6e62-324f-b0aa-1f3e33d313fc"><ns0:title>Arrival</ns0:title><ns0:disambiguation>Comment</ns0:disambiguation><ns0:primary-type id="f529b476-6e62-324f-b0aa-1f3e33d313fc">Album</ns0:primary-type></ns0:release-group><ns0:tag-list /></ns0:release>',
                'artist': u'Name',
                'creditname': u'Name',
                'artistname': u'Name',
                'arid': 'a9d99e40-72d7-11de-8a39-0800200c9a66',
                'mbid': '7a906020-72db-11de-8a39-0800200c9a66',
                'rgid': '3b4faa80-72d9-11de-8a39-0800200c9a66',
                'release': u'Release #2',
                'quality': u'normal'
            },
            {
                'comment': u'Comment',
                'lang': u'deu',
                'script': u'Ugar',
                '_store': '<ns0:release xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="f34c079d-374e-4436-9448-da92dedef3ce"><ns0:title>Arrival</ns0:title><ns0:status id="4e304316-386d-3409-af2e-78857eec5cfe">Official</ns0:status><ns0:disambiguation>Comment</ns0:disambiguation><ns0:packaging id="ec27701a-4a22-37f4-bfac-6616e0f9750a">Jewel Case</ns0:packaging><ns0:text-representation><ns0:language>deu</ns0:language><ns0:script>Ugar</ns0:script></ns0:text-representation><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Name</ns0:name><ns0:artist id="a9d99e40-72d7-11de-8a39-0800200c9a66"><ns0:name>Name</ns0:name><ns0:sort-name>Name</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:release-group id="3b4faa80-72d9-11de-8a39-0800200c9a66" type="Album" type-id="f529b476-6e62-324f-b0aa-1f3e33d313fc"><ns0:title>Arrival</ns0:title><ns0:disambiguation>Comment</ns0:disambiguation><ns0:primary-type id="f529b476-6e62-324f-b0aa-1f3e33d313fc">Album</ns0:primary-type></ns0:release-group><ns0:date>2009-05-08</ns0:date><ns0:country>GB</ns0:country><ns0:release-event-list><ns0:release-event><ns0:date>2009-05-08</ns0:date><ns0:area id="8a754a16-0027-3a29-b6d7-2b40ea0481ed"><ns0:name>United Kingdom</ns0:name><ns0:sort-name>United Kingdom</ns0:sort-name><ns0:iso-3166-1-code-list><ns0:iso-3166-1-code>GB</ns0:iso-3166-1-code></ns0:iso-3166-1-code-list></ns0:area></ns0:release-event></ns0:release-event-list><ns0:barcode>731453398122</ns0:barcode><ns0:label-info-list><ns0:label-info><ns0:catalog-number>ABC-123-X</ns0:catalog-number><ns0:label id="00a23bd0-72db-11de-8a39-0800200c9a66"><ns0:name>Label</ns0:name></ns0:label></ns0:label-info><ns0:label-info><ns0:catalog-number>ABC-123</ns0:catalog-number><ns0:label id="00a23bd0-72db-11de-8a39-0800200c9a66"><ns0:name>Label</ns0:name></ns0:label></ns0:label-info></ns0:label-info-list><ns0:tag-list /></ns0:release>',
                'artist': u'Name',
                'creditname': u'Name',
                'country': u'GB',
                'barcode': u'731453398122',
                'status': u'Official',
                'artistname': u'Name',
                'arid': 'a9d99e40-72d7-11de-8a39-0800200c9a66',
                'label': u'Label',
                'packaging': u'Jewel Case',
                'date': '2009-05-08',
                'mbid': 'f34c079d-374e-4436-9448-da92dedef3ce',
                'catno': [u'ABC-123', u'ABC-123-X'],
                'rgid': '3b4faa80-72d9-11de-8a39-0800200c9a66',
                'laid': '00a23bd0-72db-11de-8a39-0800200c9a66',
                'release': u'Arrival',
                'quality': u'high',
                'primarytype': u'Album'
            },
            {
                '_store': '<ns0:release xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="538aff00-a009-4515-a064-11a6d5a502ee"><ns0:title>Blonde on Blonde</ns0:title><ns0:artist-credit id="c44109ce-57d7-3691-84c8-37926e3d41d2"><ns0:name-credit><ns0:name>Various Artists</ns0:name><ns0:artist id="7a906020-72db-11de-8a39-0800200c9a66"><ns0:name>Various Artists</ns0:name><ns0:sort-name>Various Artists</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:release-group id="329fb554-2a81-3d8a-8e22-ec2c66810019"><ns0:title>Blonde on Blonde</ns0:title></ns0:release-group><ns0:tag-list /></ns0:release>',
                'artist': u'Various Artists',
                'creditname': u'Various Artists',
                'artistname': u'Various Artists',
                'arid': '7a906020-72db-11de-8a39-0800200c9a66',
                'mbid': '538aff00-a009-4515-a064-11a6d5a502ee',
                'rgid': '329fb554-2a81-3d8a-8e22-ec2c66810019',
                'release': u'Blonde on Blonde',
                'quality': u'low'},
            {
                '_store': '<ns0:release xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="25b6fe30-ff5b-11de-8a39-0800200c9a66"><ns0:title>Various Release</ns0:title><ns0:artist-credit id="c44109ce-57d7-3691-84c8-37926e3d41d2"><ns0:name-credit><ns0:name>Various Artists</ns0:name><ns0:artist id="7a906020-72db-11de-8a39-0800200c9a66"><ns0:name>Various Artists</ns0:name><ns0:sort-name>Various Artists</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:release-group id="25b6fe30-ff5b-11de-8a39-0800200c9a66"><ns0:title>Various Release</ns0:title></ns0:release-group><ns0:medium-list count="1"><ns0:track-count>3</ns0:track-count><ns0:medium id="c517968f-afd0-48e6-ab4b-dfdae888ad9d"><ns0:disc-list count="0" /><ns0:track-list count="3" /></ns0:medium></ns0:medium-list><ns0:tag-list /></ns0:release>',
                'tracks': 3, 'artist': u'Various Artists',
                'creditname': u'Various Artists',
                'artistname': u'Various Artists',
                'arid': '7a906020-72db-11de-8a39-0800200c9a66',
                'tracksmedium': 3,
                'mbid': '25b6fe30-ff5b-11de-8a39-0800200c9a66',
                'mediumid': 'c517968f-afd0-48e6-ab4b-dfdae888ad9d',
                'rgid': '25b6fe30-ff5b-11de-8a39-0800200c9a66',
                'release': u'Various Release',
                'mediums': 1,
                'quality': u'normal'
            }
        ]
        self._test_index_entity("release", expected)

    def test_index_release_group(self):
        expected = [
            {
                'reid': '25b6fe30-ff5b-11de-8a39-0800200c9a66',
                '_store': '<ns0:release-group xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="25b6fe30-ff5b-11de-8a39-0800200c9a66"><ns0:title>Various Release</ns0:title><ns0:artist-credit id="c44109ce-57d7-3691-84c8-37926e3d41d2"><ns0:name-credit><ns0:name>Various Artists</ns0:name><ns0:artist id="7a906020-72db-11de-8a39-0800200c9a66"><ns0:name>Various Artists</ns0:name><ns0:sort-name>Various Artists</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:release-list count="1"><ns0:release id="25b6fe30-ff5b-11de-8a39-0800200c9a66"><ns0:title>Various Release</ns0:title></ns0:release></ns0:release-list></ns0:release-group>',
                'releases': 1,
                'artist': u'Various Artists',
                'creditname': u'Various Artists',
                'artistname': u'Various Artists',
                'arid': '7a906020-72db-11de-8a39-0800200c9a66',
                'releasegroup': u'Various Release',
                'mbid': '25b6fe30-ff5b-11de-8a39-0800200c9a66',
                'release': u'Various Release'
            },
            {
                'comment': u'Comment',
                'reid': '4c767e70-72d8-11de-8a39-0800200c9a66',
                '_store': '<ns0:release-group xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="7b5d22d0-72d7-11de-8a39-0800200c9a66" type="Album" type-id="f529b476-6e62-324f-b0aa-1f3e33d313fc"><ns0:title>Release Group</ns0:title><ns0:disambiguation>Comment</ns0:disambiguation><ns0:primary-type id="f529b476-6e62-324f-b0aa-1f3e33d313fc">Album</ns0:primary-type><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Name</ns0:name><ns0:artist id="a9d99e40-72d7-11de-8a39-0800200c9a66"><ns0:name>Name</ns0:name><ns0:sort-name>1</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:release-list count="1"><ns0:release id="4c767e70-72d8-11de-8a39-0800200c9a66"><ns0:title>Release Name</ns0:title></ns0:release></ns0:release-list></ns0:release-group>',
                'releases': 1,
                'artist': u'Name',
                'creditname': u'Name',
                'primarytype': u'Album',
                'artistname': u'Name',
                'arid': 'a9d99e40-72d7-11de-8a39-0800200c9a66',
                'releasegroup': u'Release Group',
                'mbid': '7b5d22d0-72d7-11de-8a39-0800200c9a66',
                'release': u'Release Name'
            },
            {
                'comment': u'Comment',
                'primarytype': u'Album',
                '_store': '<ns0:release-group xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="3b4faa80-72d9-11de-8a39-0800200c9a66" type="Album" type-id="f529b476-6e62-324f-b0aa-1f3e33d313fc"><ns0:title>Release Name</ns0:title><ns0:disambiguation>Comment</ns0:disambiguation><ns0:primary-type id="f529b476-6e62-324f-b0aa-1f3e33d313fc">Album</ns0:primary-type><ns0:artist-credit id="949a7fd5-fe73-3e8f-922e-01ff4ca958f7"><ns0:name-credit><ns0:name>Name</ns0:name><ns0:artist id="a9d99e40-72d7-11de-8a39-0800200c9a66"><ns0:name>Name</ns0:name><ns0:sort-name>1</ns0:sort-name></ns0:artist></ns0:name-credit></ns0:artist-credit><ns0:release-list count="0" /></ns0:release-group>',
                'artist': u'Name',
                'creditname': u'Name',
                'artistname': u'Name',
                'arid': 'a9d99e40-72d7-11de-8a39-0800200c9a66',
                'releasegroup': u'Release Name',
                'mbid': '3b4faa80-72d9-11de-8a39-0800200c9a66'
            }
        ]
        self._test_index_entity("release-group", expected)

    def test_index_series(self):
        expected = [
            {
                'series': u'Dumb Recording Series',
                'mbid': 'dbb23c50-d4e4-11e3-9c1a-0800200c9a66',
                'type': u'Recording series',
                '_store': '<ns0:series xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="dbb23c50-d4e4-11e3-9c1a-0800200c9a66" type="Recording series" type-id="dd968243-7128-30a2-81f0-79843430a8e2"><ns0:name>Dumb Recording Series</ns0:name></ns0:series>'
            },
            {
                'comment': u'test comment 1',
                '_store': '<ns0:series xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="a8749d0c-4a5a-4403-97c5-f6cd018f8e6d" type="Recording series" type-id="dd968243-7128-30a2-81f0-79843430a8e2"><ns0:name>Test Recording Series</ns0:name><ns0:disambiguation>test comment 1</ns0:disambiguation><ns0:alias-list><ns0:alias sort-name="Test Recording Series Alias" type="Search hint" type-id="8950366b-5ea3-32f2-bf74-ee482474c18b">Test Recording Series Alias</ns0:alias></ns0:alias-list></ns0:series>',
                'series': u'Test Recording Series',
                'alias': u'Test Recording Series Alias',
                'mbid': 'a8749d0c-4a5a-4403-97c5-f6cd018f8e6d',
                'type': u'Recording series',
            },
            {
                'comment': u'test comment 2',
                'series': u'Test Work Series',
                'mbid': '2e8872b9-2745-4807-a84e-094d425ec267',
                'type': u'Work series',
                '_store': '<ns0:series xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="2e8872b9-2745-4807-a84e-094d425ec267" type="Work series" type-id="b689f694-6305-3d78-954d-df6759a1877b"><ns0:name>Test Work Series</ns0:name><ns0:disambiguation>test comment 2</ns0:disambiguation></ns0:series>'
            }
        ]
        self._test_index_entity("series", expected)

    def test_index_tag(self):
        expected = [
            {
                'tag': u'musical',
                '_store': '<ns0:tag xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:name>musical</ns0:name></ns0:tag>',
                'id': 1
            },
            {
                'tag': u'rock',
                '_store': '<ns0:tag xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:name>rock</ns0:name></ns0:tag>',
                'id': 2
            },
            {
                'tag': u'jazz',
                '_store': '<ns0:tag xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:name>jazz</ns0:name></ns0:tag>',
                'id': 3
            },
            {
                'tag': u'world music',
                '_store': '<ns0:tag xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#"><ns0:name>world music</ns0:name></ns0:tag>',
                'id': 4
            }
        ]
        self._test_index_entity("tag", expected, key="id")

    def test_index_url(self):
        expected = [
            {
                'url': u'http://musicbrainz.org/',
                'mbid': '9201840b-d810-4e0f-bb75-c791205f5b24',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="9201840b-d810-4e0f-bb75-c791205f5b24"><ns0:resource>http://musicbrainz.org/</ns0:resource></ns0:url>'
            },
            {
                'url': u'http://microsoft.com',
                'mbid': '9b3c5c67-572a-4822-82a3-bdd3f35cf152',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="9b3c5c67-572a-4822-82a3-bdd3f35cf152"><ns0:resource>http://microsoft.com</ns0:resource></ns0:url>'
            },
            {
                'targettype': 'artist',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="25d6b63a-12dc-41c9-858a-2f42ae610a7d"><ns0:resource>http://zh-yue.wikipedia.org/wiki/%E7%8E%8B%E8%8F%B2</ns0:resource><ns0:relation-list target-type="artist"><ns0:relation type="wikipedia" type-id="29651736-fa6d-48e4-aadc-a557c6add1cb"><ns0:direction>backward</ns0:direction><ns0:artist id="acd58926-4243-40bb-a2e5-c7464b3ce577"><ns0:name>Faye Wong</ns0:name><ns0:sort-name>Faye Wong</ns0:sort-name></ns0:artist></ns0:relation></ns0:relation-list></ns0:url>',
                'url': u'http://zh-yue.wikipedia.org/wiki/%E7%8E%8B%E8%8F%B2',
                'targetid': 'acd58926-4243-40bb-a2e5-c7464b3ce577',
                'mbid': '25d6b63a-12dc-41c9-858a-2f42ae610a7d',
                'relationtype': u'wikipedia'
            },
            {
                'targettype': 'artist',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="7bd45cc7-6189-4712-35e1-cdf3632cf1a9"><ns0:resource>https://www.allmusic.com/artist/faye-wong-mn0000515659</ns0:resource><ns0:relation-list target-type="artist"><ns0:relation type="allmusic" type-id="6b3e3c85-0002-4f34-aca6-80ace0d7e846"><ns0:direction>backward</ns0:direction><ns0:artist id="acd58926-4243-40bb-a2e5-c7464b3ce577"><ns0:name>Faye Wong</ns0:name><ns0:sort-name>Faye Wong</ns0:sort-name></ns0:artist></ns0:relation></ns0:relation-list></ns0:url>',
                'url': u'https://www.allmusic.com/artist/faye-wong-mn0000515659',
                'targetid': 'acd58926-4243-40bb-a2e5-c7464b3ce577',
                'mbid': '7bd45cc7-6189-4712-35e1-cdf3632cf1a9',
                'relationtype': u'allmusic'
            },
            {
                'url': u'http://microsoft.fr',
                'mbid': '9b3c5c67-572a-4822-82a3-bdd3f35cf153',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="9b3c5c67-572a-4822-82a3-bdd3f35cf153"><ns0:resource>http://microsoft.fr</ns0:resource></ns0:url>'
            },
            {
                'targettype': 'area',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="1a5b6c7d-8e9f-4a0b-9c1d-2e3f4a5b6c16"><ns0:resource>http://sws.geonames.org/6255147/</ns0:resource><ns0:relation-list target-type="area"><ns0:relation type="geonames" type-id="c52f14c0-e9ac-4a8a-8f7a-c47328de168f"><ns0:direction>backward</ns0:direction><ns0:area id="5e9f0a1b-2c3d-4e4f-9a5b-6c7d8e9f0a20"><ns0:name>Test Area</ns0:name></ns0:area></ns0:relation></ns0:relation-list></ns0:url>',
                'url': 'http://sws.geonames.org/6255147/',
                'targetid': '5e9f0a1b-2c3d-4e4f-9a5b-6c7d8e9f0a20',
                'mbid': '1a5b6c7d-8e9f-4a0b-9c1d-2e3f4a5b6c16',
                'relationtype': 'geonames'
            },
            {
                'targettype': 'event',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="4d2e3f5a-7b8c-4d9e-8f1a-3b4c5d6e7f09"><ns0:resource>https://www.setlist.fm/setlist/foo-fighters/2014/house-of-blues-new-orleans-la-13cda5b1.html</ns0:resource><ns0:relation-list target-type="event"><ns0:relation type="setlistfm" type-id="027fce0c-c621-4fd1-b728-1678ae08f280"><ns0:direction>backward</ns0:direction><ns0:event id="8b6c7d9e-1f2a-4b3c-8d5e-7f8a9b0c1d13"><ns0:name>Test Event</ns0:name><ns0:disambiguation>test event comment</ns0:disambiguation></ns0:event></ns0:relation></ns0:relation-list></ns0:url>',
                'url': u'https://www.setlist.fm/setlist/foo-fighters/2014/house-of-blues-new-orleans-la-13cda5b1.html',
                'targetid': '8b6c7d9e-1f2a-4b3c-8d5e-7f8a9b0c1d13',
                'mbid': '4d2e3f5a-7b8c-4d9e-8f1a-3b4c5d6e7f09',
                'relationtype': u'setlistfm'
            },
            {
                'targettype': 'instrument',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="5e3f4a6b-8c9d-4e0f-9a2b-4c5d6e7f8a10"><ns0:resource>https://static.metabrainz.org/irombook/sitar/sitar.png</ns0:resource><ns0:relation-list target-type="instrument"><ns0:relation type="image" type-id="f64eacbd-1ea1-381e-9886-2cfb552b7d90"><ns0:direction>backward</ns0:direction><ns0:instrument id="9c7d8e0f-2a3b-4c4d-9e6f-8a9b0c1d2e14"><ns0:name>Test Instrument</ns0:name><ns0:disambiguation>test instrument comment</ns0:disambiguation></ns0:instrument></ns0:relation></ns0:relation-list></ns0:url>',
                'url': u'https://static.metabrainz.org/irombook/sitar/sitar.png',
                'targetid': '9c7d8e0f-2a3b-4c4d-9e6f-8a9b0c1d2e14',
                'mbid': '5e3f4a6b-8c9d-4e0f-9a2b-4c5d6e7f8a10',
                'relationtype': u'image'
            },
            {
                'targettype': 'label',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="8e3f1c2d-5a6b-4c7d-9e0f-1a2b3c4d5e07"><ns0:resource>https://idiotsikker.bandcamp.com/</ns0:resource><ns0:relation-list target-type="label"><ns0:relation type="bandcamp" type-id="c535de4c-a112-4974-b138-5e0daa56eab5"><ns0:direction>backward</ns0:direction><ns0:label id="4f9e8d7c-6b5a-4c3d-8e2f-1a0b9c8d7e65"><ns0:name>Test Label</ns0:name><ns0:disambiguation>test label comment</ns0:disambiguation></ns0:label></ns0:relation></ns0:relation-list></ns0:url>',
                'url': u'https://idiotsikker.bandcamp.com/',
                'targetid': '4f9e8d7c-6b5a-4c3d-8e2f-1a0b9c8d7e65',
                'mbid': '8e3f1c2d-5a6b-4c7d-9e0f-1a2b3c4d5e07',
                'relationtype': u'bandcamp'
            },
            {
                'targettype': 'place',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="2b6c7d8e-9f0a-4b1c-8d2e-3f4a5b6c7d17"><ns0:resource>https://www.songkick.com/venues/1141041</ns0:resource><ns0:relation-list target-type="place"><ns0:relation type="songkick" type-id="3eb58d3e-6f00-36a8-a115-3dad616b7391"><ns0:direction>backward</ns0:direction><ns0:place id="6f0a1b2c-3d4e-4f5a-8b6c-7d8e9f0a1b21"><ns0:name>Test Place</ns0:name><ns0:disambiguation>test place comment</ns0:disambiguation></ns0:place></ns0:relation></ns0:relation-list></ns0:url>',
                'url': 'https://www.songkick.com/venues/1141041',
                'targetid': '6f0a1b2c-3d4e-4f5a-8b6c-7d8e9f0a1b21',
                'mbid': '2b6c7d8e-9f0a-4b1c-8d2e-3f4a5b6c7d17',
                'relationtype': 'songkick'
            },
            {
                'targettype': 'recording',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="3c7d8e9f-0a1b-4c2d-9e3f-4a5b6c7d8e18"><ns0:resource>http://www.deezer.com/track/3437226</ns0:resource><ns0:relation-list target-type="recording"><ns0:relation type="streaming music" type-id="7e41ef12-a124-4324-afdb-fdbae687a89c"><ns0:direction>backward</ns0:direction><ns0:recording id="7a1b2c3d-4e5f-4a6b-9c7d-8e9f0a1b2c22"><ns0:title>Test Recording</ns0:title><ns0:disambiguation>test recording comment</ns0:disambiguation><ns0:video>true</ns0:video></ns0:recording></ns0:relation></ns0:relation-list></ns0:url>',
                'url': 'http://www.deezer.com/track/3437226',
                'targetid': '7a1b2c3d-4e5f-4a6b-9c7d-8e9f0a1b2c22',
                'mbid': '3c7d8e9f-0a1b-4c2d-9e3f-4a5b6c7d8e18',
                'relationtype': 'streaming music'
            },
            {
                'targettype': 'release',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="4d8e9f0a-1b2c-4d3e-8f4a-5b6c7d8e9f19"><ns0:resource>http://www.naxos.com/catalogue/item.asp?item_code=8.553162</ns0:resource><ns0:relation-list target-type="release"><ns0:relation type="discography entry" type-id="823656dd-0309-4247-b282-b92d287d59c5"><ns0:direction>backward</ns0:direction><ns0:release id="8b2c3d4e-5f6a-4b7c-8d8e-9f0a1b2c3d23"><ns0:title>Test Release</ns0:title><ns0:disambiguation>test release comment</ns0:disambiguation></ns0:release></ns0:relation></ns0:relation-list></ns0:url>',
                'url': 'http://www.naxos.com/catalogue/item.asp?item_code=8.553162',
                'targetid': '8b2c3d4e-5f6a-4b7c-8d8e-9f0a1b2c3d23',
                'mbid': '4d8e9f0a-1b2c-4d3e-8f4a-5b6c7d8e9f19',
                'relationtype': 'discography entry'
            },
            {
                'targettype': 'release-group',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="2b5a4c4e-7f0e-4c6a-9a51-5b8f1e3d2a06"><ns0:resource>https://www.metacritic.com/music/the-record/boygenius</ns0:resource><ns0:relation-list target-type="release_group"><ns0:relation type="review" type-id="c3ac9c3b-f546-4d15-873f-b294d2c1b708"><ns0:direction>backward</ns0:direction><ns0:release-group id="6d4b0f3a-2c1e-4f5b-8a7d-9e0c1b2a3f46"><ns0:title>Test Release Group</ns0:title><ns0:disambiguation>test rg comment</ns0:disambiguation></ns0:release-group></ns0:relation></ns0:relation-list></ns0:url>',
                'url': u'https://www.metacritic.com/music/the-record/boygenius',
                'targetid': '6d4b0f3a-2c1e-4f5b-8a7d-9e0c1b2a3f46',
                'mbid': '2b5a4c4e-7f0e-4c6a-9a51-5b8f1e3d2a06',
                'relationtype': u'review'
            },
            {
                'targettype': 'series',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="3c1d2e4f-6a7b-4c8d-9e0f-2a3b4c5d6e08"><ns0:resource>https://soundcloud.com/glastonburyofficial</ns0:resource><ns0:relation-list target-type="series"><ns0:relation type="soundcloud" type-id="4789521b-57b9-4689-9644-46de63190f66"><ns0:direction>backward</ns0:direction><ns0:series id="7a5b6c8d-0e1f-4a2b-9c4d-6e7f8a9b0c12"><ns0:name>Test Series</ns0:name><ns0:disambiguation>test series comment</ns0:disambiguation></ns0:series></ns0:relation></ns0:relation-list></ns0:url>',
                'url': u'https://soundcloud.com/glastonburyofficial',
                'targetid': '7a5b6c8d-0e1f-4a2b-9c4d-6e7f8a9b0c12',
                'mbid': '3c1d2e4f-6a7b-4c8d-9e0f-2a3b4c5d6e08',
                'relationtype': u'soundcloud'
            },
            {
                'targettype': 'work',
                '_store': '<ns0:url xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="6f4a5b7c-9d0e-4f1a-8b3c-5d6e7f8a9b11"><ns0:resource>https://imslp.org/wiki/Die_Zauberfl%C3%B6te,_K.620_(Mozart,_Wolfgang_Amadeus)</ns0:resource><ns0:relation-list target-type="work"><ns0:relation type="score" type-id="0cc8527e-ea40-40dd-b144-3b7588e759bf"><ns0:direction>forward</ns0:direction><ns0:work id="0d8e9f1a-3b4c-4d5e-8f7a-9b0c1d2e3f15"><ns0:title>Test Work</ns0:title><ns0:disambiguation>test work comment</ns0:disambiguation></ns0:work></ns0:relation></ns0:relation-list></ns0:url>',
                'url': u'https://imslp.org/wiki/Die_Zauberfl%C3%B6te,_K.620_(Mozart,_Wolfgang_Amadeus)',
                'targetid': '0d8e9f1a-3b4c-4d5e-8f7a-9b0c1d2e3f15',
                'mbid': '6f4a5b7c-9d0e-4f1a-8b3c-5d6e7f8a9b11',
                'relationtype': u'score'
            }
        ]
        self._test_index_entity("url", expected)

    def test_index_work(self):
        expected = [
            {
                'comment': u'Work',
                '_store': '<ns0:work xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="105c079d-374e-4436-9448-da92dedef3ce" type="Aria" type-id="ae801f48-7a7f-3af6-91c7-456f82dae8a9"><ns0:title>Test</ns0:title><ns0:disambiguation>Work</ns0:disambiguation></ns0:work>',
                'mbid': '105c079d-374e-4436-9448-da92dedef3ce',
                'work': u'Test',
                'type': u'Aria'
            },
            {
                'comment': u'Work',
                '_store': '<ns0:work xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="755c079d-374e-4436-9448-da92dedef3ce" type="Aria" type-id="ae801f48-7a7f-3af6-91c7-456f82dae8a9"><ns0:title>Test</ns0:title><ns0:iswc-list><ns0:iswc>T-500.000.001-0</ns0:iswc><ns0:iswc>T-500.000.002-0</ns0:iswc></ns0:iswc-list><ns0:disambiguation>Work</ns0:disambiguation></ns0:work>',
                'iswc': [u'T-500.000.002-0', u'T-500.000.001-0'],
                'work': u'Test',
                'mbid': '755c079d-374e-4436-9448-da92dedef3ce',
                'type': u'Aria'
            },
            {
                'comment': u'Work',
                '_store': '<ns0:work xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="745c079d-374e-4436-9448-da92dedef3ce" type="Aria" type-id="ae801f48-7a7f-3af6-91c7-456f82dae8a9"><ns0:title>Dancing Queen</ns0:title><ns0:iswc-list><ns0:iswc>T-000.000.001-0</ns0:iswc></ns0:iswc-list><ns0:disambiguation>Work</ns0:disambiguation></ns0:work>',
                'iswc': u'T-000.000.001-0', 'work': u'Dancing Queen',
                'mbid': '745c079d-374e-4436-9448-da92dedef3ce',
                'type': u'Aria'
            },
            {
                'mbid': '745c079d-374e-4436-9448-da92dedef3cf',
                'work': u'Test',
                '_store': '<ns0:work xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="745c079d-374e-4436-9448-da92dedef3cf"><ns0:title>Test</ns0:title><ns0:iswc-list><ns0:iswc>T-000.000.002-0</ns0:iswc></ns0:iswc-list></ns0:work>',
                'iswc': u'T-000.000.002-0'
            },
            {
                '_store': '<ns0:work xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="640b17f5-4aa3-3fb1-8c6c-4792458e8a56" type="Song" type-id="f061270a-2fd6-32f1-a641-f0f8676d14e6"><ns0:title>Blue Lines</ns0:title><ns0:relation-list target-type="recording"><ns0:relation type="performance" type-id="a3005666-a872-32c3-ad06-98af558e99b0"><ns0:direction>backward</ns0:direction><ns0:recording id="bef81f8f-4bcf-4308-bd66-e57018169a94"><ns0:title>Blue Lines</ns0:title></ns0:recording></ns0:relation><ns0:relation type="performance" type-id="a3005666-a872-32c3-ad06-98af558e99b0"><ns0:direction>backward</ns0:direction><ns0:recording id="a2383c02-2430-4294-9177-ef799a6eca31"><ns0:title>Blue Lines</ns0:title></ns0:recording></ns0:relation></ns0:relation-list></ns0:work>',
                'work': u'Blue Lines',
                'recording_count': 2,
                'recording': u'Blue Lines',
                'mbid': '640b17f5-4aa3-3fb1-8c6c-4792458e8a56',
                'rid': ['bef81f8f-4bcf-4308-bd66-e57018169a94', 'a2383c02-2430-4294-9177-ef799a6eca31'],
                'type': u'Song'
            }
        ]
        self._test_index_entity("work", expected)

    def test_index_cdstub(self):
        expected_timestamp = int(
            datetime(2000, 1, 1, tzinfo=timezone.utc)
            .timestamp()
        )
        expected = [
            {
                'comment': u'this is a comment',
                'added': expected_timestamp,
                '_store': '<ns0:cdstub xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="YfSgiOEayqN77Irs.VNV.UNJ0Zs-"><ns0:title>Test Stub</ns0:title><ns0:artist>Test Artist</ns0:artist><ns0:barcode>837101029192</ns0:barcode><ns0:disambiguation>this is a comment</ns0:disambiguation><ns0:track-list count="2" /></ns0:cdstub>',
                'discid': u'YfSgiOEayqN77Irs.VNV.UNJ0Zs-',
                'artist': u'Test Artist',
                'barcode': u'837101029192',
                'tracks': 2,
                'title': u'Test Stub',
                'id': 1
            }
        ]
        self._test_index_entity("cdstub", expected, key="id")

    def test_index_annotation(self):
        expected = [
            {
                '_store': '<ns0:annotation xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" type="genre"><ns0:entity>1b50083b-1afa-4778-82c8-548b309af783</ns0:entity><ns0:name>dubstep</ns0:name><ns0:text>Genre annotation</ns0:text></ns0:annotation>',
                'name': u'dubstep',
                'text': u'Genre annotation',
                'entity': '1b50083b-1afa-4778-82c8-548b309af783',
                'type': 'genre',
                'id': 5
            },
            {
                '_store': '<ns0:annotation xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" type="artist"><ns0:entity>745c079d-374e-4436-9448-da92dedef3ce</ns0:entity><ns0:name>Test Artist</ns0:name><ns0:text>Test annotation 1</ns0:text></ns0:annotation>',
                'name': u'Test Artist',
                'text': u'Test annotation 1',
                'entity': '745c079d-374e-4436-9448-da92dedef3ce',
                'type': 'artist',
                'id': 1
            },
            {
                '_store': '<ns0:annotation xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" type="artist"><ns0:entity>945c079d-374e-4436-9448-da92dedef3cf</ns0:entity><ns0:name>Minimal Artist</ns0:name><ns0:text>Test annotation 2</ns0:text></ns0:annotation>',
                'name': u'Minimal Artist',
                'text': u'Test annotation 2',
                'entity': '945c079d-374e-4436-9448-da92dedef3cf',
                'type': 'artist',
                'id': 2
            },
            {
                '_store': '<ns0:annotation xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" type="artist"><ns0:entity>dc19b13a-5ca5-44f5-8f0e-0c37a8ab1958</ns0:entity><ns0:name>Annotated Artist A</ns0:name><ns0:text>Duplicate annotation</ns0:text></ns0:annotation>',
                'name': u'Annotated Artist A',
                'text': u'Duplicate annotation',
                'entity': 'dc19b13a-5ca5-44f5-8f0e-0c37a8ab1958',
                'type': 'artist',
                'id': 3
            },
            {
                '_store': '<ns0:annotation xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" type="artist"><ns0:entity>ca4c2228-227c-4904-932a-dff442c091ea</ns0:entity><ns0:name>Annotated Artist B</ns0:name><ns0:text>Duplicate annotation</ns0:text></ns0:annotation>',
                'name': u'Annotated Artist B',
                'text': u'Duplicate annotation',
                'entity': 'ca4c2228-227c-4904-932a-dff442c091ea',
                'type': 'artist',
                'id': 4
            }
        ]
        self._test_index_entity("annotation", expected, key="id")

    def test_index_event(self):
        expected = [
            {
                'comment': u'2022, Prom 60',
                'begin': '2022-09-01',
                'end': '2022-09-01',
                'artist': [u'Kwam\xe9 Ryan', u'BBC Concert Orchestra'],
                'pid': '4352063b-a833-421b-a420-e7fb295dece0',
                'arid': [
                    'f72a5b32-449f-4090-9a2a-ebbdd8d3c2e5',
                    'dfeba5ea-c967-4ad2-9cdd-3cffb4320143'
                ],
                'ended': 'true',
                'mbid': 'ca1d24c1-1999-46fd-8a95-3d4108df5cb2',
                'place': u'Royal Albert Hall',
                '_store': '<ns0:event xmlns:ns0="http://musicbrainz.org/ns/mmd-2.0#" id="ca1d24c1-1999-46fd-8a95-3d4108df5cb2" type="Concert" type-id="ef55e8d7-3d00-394a-8012-f5506a29ff0b"><ns0:name>BBC Open Music Prom</ns0:name><ns0:disambiguation>2022, Prom 60</ns0:disambiguation><ns0:life-span><ns0:begin>2022-09-01</ns0:begin><ns0:end>2022-09-01</ns0:end><ns0:ended>true</ns0:ended></ns0:life-span><ns0:time>19:30:00</ns0:time><ns0:relation-list target-type="artist"><ns0:relation type="conductor" type-id="92873f0d-12a7-4fb3-9eac-ff06c38c6a60"><ns0:direction>backward</ns0:direction><ns0:artist id="f72a5b32-449f-4090-9a2a-ebbdd8d3c2e5"><ns0:name>Kwam&#233; Ryan</ns0:name><ns0:sort-name>Ryan, Kwam&#233;</ns0:sort-name></ns0:artist></ns0:relation><ns0:relation type="orchestra" type-id="9b2d5b96-b4d9-4bce-b056-c369ced25e81"><ns0:direction>backward</ns0:direction><ns0:artist id="dfeba5ea-c967-4ad2-9cdd-3cffb4320143"><ns0:name>BBC Concert Orchestra</ns0:name><ns0:sort-name>BBC Concert Orchestr</ns0:sort-name></ns0:artist></ns0:relation></ns0:relation-list><ns0:relation-list target-type="place"><ns0:relation type="held at" type-id="e2c6f697-07dc-38b1-be0b-83d740165532"><ns0:direction>backward</ns0:direction><ns0:place id="4352063b-a833-421b-a420-e7fb295dece0"><ns0:name>Royal Albert Hall</ns0:name></ns0:place></ns0:relation></ns0:relation-list></ns0:event>',
                'type': u'Concert',
                'event': u'BBC Open Music Prom'
            }
        ]
        self._test_index_entity("event", expected)
