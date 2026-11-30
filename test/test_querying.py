import doctest
from unittest import mock, TestCase

from test import models
from collections import defaultdict
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.orm.properties import RelationshipProperty
from sir.querying import iter_bounds, iterate_path_values
from sir.schema.searchentities import defer_everything_but, merge_paths
from sir.schema import generate_update_map, SCHEMA
from sir.query_generation.paths import second_last_model_in_path


class DeferEverythingButTest(TestCase):

    @mock.patch("sir.schema.searchentities.defer")
    def test_defer_everything_but(self, mock_defer):
        mapper = models.D.__mapper__
        original_load = mock.Mock()
        required_columns = ["key", "key2"]
        defer_everything_but(
            mapper,
            original_load,
            *required_columns
        )
        original_load.options.assert_called()
        mock_defer.assert_called_once_with(
            mapper.get_property("foo"),
            raiseload=True
        )


class IteratePathValuesTest(TestCase):
    @classmethod
    def setUpClass(cls):
        c = models.C(id=1)
        c.bs.append(models.B(id=1))
        c.bs.append(models.B(id=2))
        cls.c = c
        cls.c_path = "bs.id"

        b = models.B(id=1)
        b.c = models.C(id=1)
        cls.b = b
        cls.b_path = "c.id"

    def test_one_to_many(self):
        res = list(iterate_path_values(self.c_path, self.c))
        self.assertEqual(res, [1, 2])

    def test_attribute_without_relationship(self):
        res = list(iterate_path_values("id", self.c))
        self.assertEqual(res, [1])

    def test_many_to_one(self):
        res = list(iterate_path_values(self.b_path, self.b))
        self.assertEqual(res, [1])

    def test_non_sqlalchemy_paths(self):
        res = list(iterate_path_values("__tablename__", self.c))
        self.assertEqual(res, [models.C.__tablename__])


class IterBoundsTest(TestCase):
    def setUp(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        models.C.__table__.create(engine)
        self.session = Session(engine)
        self.addCleanup(self.session.close)
        self.session.add_all(models.C(id=i) for i in (2, 5, 8, 13, 20, 31))
        self.session.flush()

    def bounds(self, batch_size=2, importlimit=0, **kwargs):
        return iter_bounds(self.session, models.C, batch_size, importlimit, **kwargs)

    def test_unbounded(self):
        self.assertEqual(self.bounds(), [(2, 8), (8, 20), (20, None)])

    def test_start_in_gap(self):
        self.assertEqual(self.bounds(start_id=4), [(5, 13), (13, 31), (31, None)])

    def test_end_only(self):
        self.assertEqual(self.bounds(end_id=13), [(2, 8), (8, 13)])

    def test_both_bounds(self):
        self.assertEqual(self.bounds(start_id=5, end_id=20), [(5, 13), (13, 20)])

    def test_empty_range(self):
        self.assertEqual(self.bounds(start_id=9, end_id=13), [])
        self.assertEqual(self.bounds(end_id=0), [])

    def test_importlimit_counts_rows_from_start_id(self):
        self.assertEqual(self.bounds(start_id=5, importlimit=2), [(5, 13)])
        self.assertEqual(self.bounds(start_id=5, end_id=31, importlimit=3),
                         [(5, 13), (13, 20)])
        self.assertEqual(self.bounds(start_id=5, end_id=12, importlimit=3),
                         [(5, 12)])
        self.assertEqual(self.bounds(start_id=20, end_id=50, importlimit=2),
                         [(20, 32)])

    def test_limited_import_excludes_later_appends(self):
        (lower, upper), = self.bounds(start_id=20, importlimit=2)
        self.session.add(models.C(id=32))
        rows = self.session.query(models.C.id).filter(models.C.id >= lower)
        if upper is not None:
            rows = rows.filter(models.C.id < upper)
        self.assertEqual(rows.order_by(models.C.id).all(), [(20,), (31,)])

    def test_single_row_batches(self):
        self.assertEqual(self.bounds(batch_size=1, start_id=8, importlimit=2),
                         [(8, 13), (13, 20)])


class MergePathsTest(TestCase):
    def test_dotless_path(self):
        paths = [["id"], ["name"]]
        expected = {"id": "", "name": ""}
        self.assertEqual(merge_paths(paths), expected)

    def test_dotted_path(self):
        paths = [["rel.id"], ["rel2.rel3.id"]]
        expected = {
            "rel": defaultdict(set, id=""),
            "rel2": defaultdict(set,
                                rel3=defaultdict(set,
                                                 id=""
                                                 )
                                )
        }
        self.assertEqual(dict(merge_paths(paths)), expected)


class DBTest(TestCase):
    def test_non_composite_fk(self):
        paths, _, models, _ = generate_update_map()
        for table_paths in paths.values():
            for core_name, path in table_paths:
                model, _ = second_last_model_in_path(SCHEMA[core_name].model, path)
                if path:
                    prop_name = path.split(".")[-1]
                    try:
                        prop = getattr(model, prop_name).prop
                    except AttributeError:
                        pass
                    else:
                        if isinstance(prop, RelationshipProperty):
                            if prop.direction.name == 'MANYTOONE':
                                self.assertEqual(len(prop.local_columns), 1)


def load_tests(loader, tests, ignore):
    from sir import querying
    tests.addTests(doctest.DocTestSuite(querying))
    return tests
