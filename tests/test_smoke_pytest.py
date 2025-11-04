def test_imports_and_event():
    import event_sourcing as es
    e = es.Event("Created", "agg-1", {"x": 1})
    assert e.aggregate_id == "agg-1"
    s = e.serialize()
    e2 = es.Event.deserialize(s)
    # timestamp should be timezone-aware (has tzinfo)
    assert e2.timestamp.tzinfo is not None
