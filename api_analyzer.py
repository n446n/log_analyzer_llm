from fastapi import FastAPI, HTTPException
import analyzer
import storage
import os
from pydantic import BaseModel
from pathlib import Path
from fastapi.staticfiles import StaticFiles

app = FastAPI()

storage.create_db()

class LogRequest(BaseModel):
    log_text: str

@app.post("/analyze")
def analyze(request: LogRequest):
    if request.log_text.strip() == "":
        raise HTTPException(status_code=400, detail="log_text is empty")
    lines = request.log_text.splitlines()
    error_lines = analyzer.find_errors(lines)
    ai_error = None
    if len(error_lines) > 0:
        try:
            explanation = analyzer.explain_errors(error_lines)
        except Exception:
            explanation = None
            if os.environ.get("ANTHROPIC_API_KEY"):
                ai_error = "AI の分析は取得できませんでした"
            else:
                ai_error = "APIキーが設定されていないため、AI の分析は無効です"
    else:
        explanation = None
    storage.save_result(error_lines, explanation)
    return{"found": len(error_lines) > 0, "error_lines": error_lines, "explanation": explanation, "ai_error": ai_error}

@app.post("/analyze-folder")
def check_folder():
    if not Path("logs").exists():
        raise HTTPException(status_code=404, detail="logs フォルダがありません")
    result = analyzer.analyze_folder("logs")
    for file_name, error_lines in result.items():
        if len(error_lines) > 0:
            try:
                explanation = analyzer.explain_errors(error_lines)
                storage.save_result(error_lines, explanation, file_name)
            except Exception:
                explanation = None
                storage.save_result(error_lines, explanation, file_name)                
        else:
            explanation = None
            storage.save_result(error_lines, explanation, file_name)
    return result

@app.get("/history")
def check_history():
    return storage.get_history()

app.mount("/", StaticFiles(directory="static", html=True), name="")
    