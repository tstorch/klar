import unittest


class TestImports(unittest.TestCase):
    def test_imports(self):
        import event_sourcing as es
        # basic objects
        _ = es.Event("Created", "agg-1", {"x": 1})
        _ = es.EventStore("events.log")
        _ = es.SnapshotStore("snapshots")
        _ = es.Upcaster()
        _ = es.EventBus()
        _ = es.Repository(es.EventStore("events.log"), es.SnapshotStore("snapshots"), es.Upcaster())
        _ = es.JsonReadModel("readmodel.json")
        _ = es.CsvReadModel("readmodel.csv", ["id", "name"], "id")
        _ = es.AuthorizationService({"u": ["reader"]})
        _ = es.Saga()
        _ = es.SagaStep(lambda: None, lambda: None)

if __name__ == "__main__":
    unittest.main()
