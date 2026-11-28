import json
import pickle

import pytest

from app.main import app

executed = []


def _mark():
    executed.append(True)
    return "pwned"


class _Gadget:
    def __reduce__(self):
        return (_mark, ())


@pytest.fixture
def client():
    executed.clear()
    return app.test_client()


def test_restore_rejects_pickle_payload_without_executing(client):
    payload = pickle.dumps(_Gadget())
    resp = client.post("/reports/restore", data=payload)
    assert resp.status_code == 400
    assert executed == []
    # Control: the same payload does execute when unpickled directly.
    pickle.loads(payload)
    assert executed == [True]


@pytest.mark.parametrize(
    "state, expected",
    [({"page": 2, "filters": ["q3"]}, "dict"), ([1, 2], "list"), ("draft", "str")],
)
def test_restore_accepts_valid_json_state(client, state, expected):
    resp = client.post("/reports/restore", data=json.dumps(state))
    assert resp.status_code == 200
    assert resp.get_json() == {"restored": expected}


def test_restore_rejects_malformed_input(client):
    assert client.post("/reports/restore", data=b"\x80\x04not json").status_code == 400


@pytest.mark.parametrize(
    "payload",
    [
        f"!!python/object/apply:{__name__}._mark []",
        "!!python/object/apply:os.system ['true']",
        "sections: !!python/name:builtins.eval",
    ],
)
def test_template_rejects_python_yaml_tags_without_executing(client, payload):
    resp = client.post("/reports/template", data=payload)
    assert resp.status_code == 400
    assert executed == []


@pytest.mark.parametrize(
    "body, sections",
    [
        ("title: Q3\nsummary: text\ntotals: [1, 2]\n", 3),
        ("- intro\n- body\n", 2),
        ("", 0),
    ],
)
def test_template_counts_sections_for_valid_yaml(client, body, sections):
    resp = client.post("/reports/template", data=body)
    assert resp.status_code == 200
    assert resp.get_json() == {"sections": sections}


def test_template_rejects_scalar(client):
    assert client.post("/reports/template", data="42").status_code == 400
