# Log Analyzer API

ログのテキストを送ると、ERROR / WARNING / CRITICAL の行を抜き出すAPIです。ログにエラーがあるときだけLLMで分析します。  
エラーが無い場合はLLMまでいかないので料金が発生しません。
結果はSQliteの履歴テーブルに保存します。

## 作った理由

いろいろなツールを実務へ向け、学習も兼ねて作成しています。

今回は、AI化が進む現代に合わせ人よりもAIが向いている部分は任せ、効率化したいと考え、一般的な業務をベースにLLMを利用したツールを作成しようと考え設計しました。

## 工夫した点

- 必要な時にだけLLMを呼び出す仕組みにしました

- エラー行のみをLLMに渡します

## 使っている技術

- Python 3
- FastAPI
- SQLite（標準ライブラリの `sqlite3`）
- Pydantic（リクエストの形の定義）
- pytest（テスト）

## エンドポイント一覧

| メソッド | URL | 内容 |
|---|---|---|
| POST | `/analyze` | エラー分析 |
| POST | `/analyze-folder` | .log をまとめて分析し、履歴へ保存 |
| GET | `/history` | 履歴確認 |

## 動かし方

### 1. インストール

```bash
python -m pip install -r requirements.txt
```

### 2. 起動

```bash
python -m uvicorn api_analyzer:app --reload
```
logs フォルダに、分析したい .log ファイルを置く

/analyze-folder を実行すると、その中の .log をまとめて分析する

ブラウザで http://127.0.0.1:8000/docs を開くと、すべての機能を画面から試せます。  
初回起動時に analysis.db が自動で作られます。

### 3. テスト

```bash
python -m pytest
```

## 制限事項

- ERROR / WARNING / CRITICAL（大文字）以外の文字を拾えない

- INFO の行の中に隠れたエラーは拾えない


## 今後やりたいこと

- 本物のLLM連携(現在は仮の関数)

- INFOにエラー文がはいっているものや設定したエラー文にしか対応できないので拾える範囲を広げたい