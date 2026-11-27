from app.main import app, conn


def test_list_statements_returns_rows():
    conn.execute("INSERT INTO statements VALUES (1, 'acc-1', '2026-10')")
    client = app.test_client()
    assert client.get("/statements?account_id=acc-1").get_json() == [{"id": 1, "period": "2026-10"}]


def test_unknown_account_is_empty():
    assert app.test_client().get("/statements?account_id=nobody").get_json() == []
