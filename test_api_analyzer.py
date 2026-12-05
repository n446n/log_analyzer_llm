from fastapi.testclient import TestClient
import api_analyzer
import pytest
import storage
import analyzer

@pytest.fixture
def tmp_client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB_FILE", str(tmp_path / "test.db"))
    monkeypatch.setattr(analyzer, "explain_errors", lambda errors: "原因の候補: テスト用")
    storage.create_db()
    return TestClient(api_analyzer.app)

def test_api_no_errors(tmp_client):
    response = tmp_client.post("/analyze", json={"log_text": "2026-11-29 03:15:42 INFO Server started\n2026-11-29 03:15:50 INFO Health check passed"})
    data = response.json()
    assert response.status_code == 200
    assert data["found"] is False
    assert data["error_lines"] == []
    assert data["explanation"] is None

def test_api_has_errors(tmp_client):
    response = tmp_client.post("/analyze", json={"log_text": "2026-11-29 03:15:42 INFO Server started\n2026-11-29 03:15:50 ERROR Response sent status=500\n2026-11-29 03:15:55 WARNING Database response slow\n2026-11-29 03:16:03 CRITICAL Database unreachable service stopped"})
    data = response.json()
    assert response.status_code == 200
    assert data["found"] is True
    assert len(data["error_lines"]) == 3
    assert "ERROR" in data["error_lines"][0]
    assert "WARNING" in data["error_lines"][1]
    assert "CRITICAL" in data["error_lines"][2]
    assert data["explanation"] is not None

def test_text_error(tmp_client):
    response = tmp_client.post("/analyze", json={"log_text": ""})
    data = response.json()
    assert response.status_code == 400
    assert data["detail"] == "log_text is empty"

def test_history_desc(tmp_client):
    tmp_client.post("/analyze", json={"log_text": "2026-11-29 03:15:42 INFO Server started\n2026-11-29 03:15:50 ERROR Response sent status=500\n2026-11-29 03:15:55 WARNING Database response slow\n2026-11-29 03:16:03 CRITICAL Database unreachable service stopped"})
    tmp_client.post("/analyze", json={"log_text": "2026-11-30 10:00:00 INFO Server started\n2026-11-30 10:00:05 INFO Request received path=/health\n2026-11-30 10:00:06 INFO Response sent status=200"})    
    response = tmp_client.get("/history")
    data = response.json()
    assert response.status_code == 200
    assert len(data)  == 2
    assert data[0]["error_count"]  == 0
    assert data[1]["error_count"]  == 3

def test_analyze_folder_api(tmp_client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "error.log").write_text("2026-11-29 ERROR db down\n", encoding="utf-8")
    (tmp_path / "logs" / "normal.log").write_text("2026-11-29 INFO start\n", encoding="utf-8")
    response = tmp_client.post("/analyze-folder")
    data = response.json()
    history = tmp_client.get("/history")
    history_data = history.json()
    assert response.status_code == 200
    assert len(data) == 2
    assert data["normal.log"] == []
    assert len(history_data) == 2
    assert history_data[0]["error_count"] == 0
    assert history_data[1]["error_count"] == 1
    assert history_data[0]["file_name"] == "normal.log"
    assert history_data[1]["file_name"] == "error.log"

def test_no_logs(tmp_client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    response = tmp_client.post("/analyze-folder")
    assert response.status_code == 404




