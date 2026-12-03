# AI FAQ Assistant 2.0

Python × Groq LLM × Streaming × Structured Output × Tool Calling × Embedding × GitHub Actions × GitHub Pages

## 1. 專案介紹

本專案使用 Python 呼叫 Groq 雲端大型語言模型，建立智慧 FAQ 客服問答系統，整合四種 LLM 核心技術，並透過 GitHub Actions 自動執行程式及部署 GitHub Pages 作品頁。

## 2. 核心技術

| 技術 | 實作方式 |
|---|---|
| Streaming | 使用 stream=True 逐步接收模型生成的文字，記錄串流片段及數量。 |
| Structured Output | 使用 JSON Schema 限制模型輸出格式，並驗證資料欄位及型別。 |
| Tool Calling | 由 LLM 發出工具呼叫，Python 執行 get_faq 函式取得知識庫資料。 |
| Embedding | 使用 BAAI/bge-small-zh-v1.5 模型將文字轉換為向量，透過 Cosine Similarity 搜尋最相似的 FAQ。 |

## 3. 系統流程

使用者問題 → Embedding 語意搜尋 → Tool Calling 知識庫查詢 → Structured Output 結構化輸出 → Streaming 串流回答 → HTML 與 JSON → GitHub Pages。

## 4. 使用工具

- Python 3.12
- uv
- Groq API
- openai/gpt-oss-20b
- FastEmbed
- BAAI/bge-small-zh-v1.5
- NumPy
- python-dotenv
- GitHub Actions
- GitHub Pages

## 5. 專案結構

- main.py：AI 問答、四種核心技術及網頁生成。
- pyproject.toml：Python 套件及專案設定。
- .github/workflows/deploy.yml：自動執行與部署流程。
- README.md：專案功能及執行說明。
- public/index.html：執行後生成的作品頁面。
- public/results.json：執行後生成的完整 JSON 結果。

## 6. 執行方式

1. 安裝 Python 3.12 與 uv。
2. 在本機建立 .env 檔案。
3. 設定 GROQ_API_KEY，填入自己的 API Key。
4. 執行以下指令：

```bash
uv run python main.py
```

5. 程式會生成 public/index.html 與 public/results.json。
6. GitHub Actions 會在 main 分支更新後自動執行及部署。

API Key 不得上傳至 GitHub。自動部署使用 GitHub Actions Secrets 儲存金鑰。

## 7. 執行結果

本專案使用四筆不同措辭的客服問題測試語意搜尋。

| 測試問題 | Cosine Similarity |
|---|---:|
| 忘記密碼 | 0.8201 |
| 更新個人資料 | 0.6941 |
| 訂單取消與退款 | 0.7856 |
| 未收到驗證郵件 | 0.8131 |

四筆測試問題均成功找到對應的 FAQ。

作品頁面提供 Embedding 搜尋結果、Tool Calling 工具回傳資料、Structured Output JSON，以及 Streaming 串流片段紀錄。

## 8. AI 使用說明

本專案使用 ChatGPT 協助規劃系統架構、撰寫 Python 程式、設計網頁及排除程式錯誤。

使用 Groq API 進行工具呼叫、結構化輸出及串流回答，並使用 FastEmbed 進行文字向量化。

個人修改與驗證內容：

- 將原本的一般 LLM 呼叫升級為 Streaming。
- 整合 Structured Output、Tool Calling 與 Embedding。
- 修正 FastEmbed 不支援的模型設定。
- 更換為 BAAI/bge-small-zh-v1.5 中文向量模型。
- 修正 Python 縮排錯誤及重複向量化程式碼。
- 確認 GitHub Actions #24 執行成功。
- 確認 GitHub Pages 2.0 作品頁成功更新。
- 檢查四筆 FAQ 語意搜尋結果。

## 9. 驗證紀錄

- 測試日期：2026 年 12 月 3 日
- GitHub Actions：Build and deploy AI FAQ #24
- Commit：347a4c8
- 部署結果：成功

## 10. 作品連結

GitHub Repo：

https://github.com/lina1006111/faq-ai-github-pages

GitHub Pages：

https://lina1006111.github.io/faq-ai-github-pages/

完整 JSON 執行結果：

https://lina1006111.github.io/faq-ai-github-pages/results.json

本專案為課程展示作品，FAQ 為示範資料，網頁展示部署階段生成的結果，並非即時線上客服系統。
