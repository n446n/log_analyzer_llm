import analyzer

def test_no_errors():               #エラー無し
    lines = [
        "2026-11-29 03:15:42 INFO Server started\n",
        "2026-11-29 03:15:50 INFO Health check passed\n",
    ]
    result = analyzer.find_errors(lines)
    assert result == []

def test_has_errors():               #エラー有り(ERROR)
    lines = [
        "2026-11-29 03:15:42 INFO Server started\n",
        "2026-11-29 03:15:50 ERROR Response sent status=500\n",
    ]
    result = analyzer.find_errors(lines)
    assert "ERROR" in result[0]
    assert len(result) == 1

def test_has_warning():               #エラー有り(WARNING)
    lines = [
        "2026-11-29 03:15:42 INFO Server started\n",
        "2026-11-29 03:15:50 WARNING Response sent status=500\n",
    ]
    result = analyzer.find_errors(lines)
    assert "WARNING" in result[0]
    assert len(result) == 1

def test_has_critical():               #エラー有り(CRITICAL)
    lines = [
        "2026-11-29 03:15:42 INFO Server started\n",
        "2026-11-29 03:15:50 CRITICAL Response sent status=500\n",
    ]
    result = analyzer.find_errors(lines)
    assert "CRITICAL" in result[0]
    assert len(result) == 1

def test_build_prompt():
    lines = [
        "ERROR: down",
        "WARNING: slow",
        "CRITICAL: down"
    ]
    result = analyzer.build_prompt(lines)
    assert "原因" in result
    assert "ERROR" in result
    assert "WARNING" in result
    assert "CRITICAL" in result
    assert result.index("原因") < result.index("ERROR")

def test_analyze_folder(tmp_path):
    (tmp_path / "error.log").write_text("2026-11-29 ERROR db down\n", encoding="utf-8")
    (tmp_path / "normal.log").write_text("2026-11-29 INFO start\n", encoding="utf-8")
    result = analyzer.analyze_folder(tmp_path)
    assert "ERROR" in result["error.log"][0]
    assert len(result["error.log"]) == 1
    assert result["normal.log"] == []