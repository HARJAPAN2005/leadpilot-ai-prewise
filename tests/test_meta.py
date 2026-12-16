import json
import hmac
import hashlib
from fastapi.testclient import TestClient
from main import app


def test_meta(tmp_path, monkeypatch):
    path = "/meta/instagram"
    client = TestClient(app)
    monkeypatch.delenv("META_APP_SECRET", raising=False)
    assert client.get(path).status_code == 404
    for k, v in dict(
        META_APP_SECRET="fixture",
        META_VERIFY_TOKEN="abc",
        INSTAGRAM_ACCOUNT_ID="42",
        DB=str(tmp_path / "meta.db"),
        RECOVERY=str(tmp_path / "errors"),
    ).items():
        monkeypatch.setenv(k, v)
    assert client.get(path).status_code == 403
    assert (
        client.get(
            path + "?hub.mode=subscribe&hub.challenge=hello&hub.verify_token=abc"
        ).text
        == "hello"
    )
    assert client.post(path, json={}).status_code == 403

    def send(entry):
        raw = json.dumps({"object": "instagram", "entry": [entry]}).encode()
        sig = hmac.new(b"fixture", raw, hashlib.sha256).hexdigest()
        return client.post(
            path, content=raw, headers={"X-Hub-Signature-256": "sha256=" + sig}
        )

    assert send({"id": "10"}).status_code == 422
    entry = {
        "id": "42",
        "messaging": [
            {"message": {"mid": "m", "text": "Need CRM"}, "sender": {"id": "7"}},
            {"message": {"is_echo": True}},
        ],
        "changes": [
            {
                "field": "comments",
                "value": {"id": "c", "from": {"id": "7"}, "text": "STOP"},
            }
        ],
    }
    assert send(entry).json()["accepted"] == 2
    assert send(entry).status_code == 200
    leads = client.get("/state").json()["leads"]
    assert (
        len(leads) == 1
        and len(leads[0]["messages"]) == 3
        and leads[0]["status"] == "Opted out"
    )
