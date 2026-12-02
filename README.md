# AI FAQ Assistant

使用 **Python + uv + Groq LLM** 依照小型 FAQ 知識庫產生回答，再透過 **GitHub Actions** 自動部署到 **GitHub Pages**。

## 1. 作品功能
- Python 使用 Groq 官方 SDK 呼叫 openai/gpt-oss-20b 模型。
- 向 LLM 提供 FAQ 參考答案，生成 4 題繁體中文回答。
- 輸出 `public/results.json` 及 `public/index.html`。
- 推送 `main` 分支後，GitHub Actions 自動執行 Python 並部署 Pages。
- - 使用 Streaming（串流輸出）技術，透過 `stream=True` 啟用串流模式，即時接收並輸出 LLM 生成的文字片段，再整合成完整 FAQ 回答。
- **注意：GitHub Pages 是靜態結果展示，非即時聊天網站。**

## 2. 本機執行
1. 安裝 Python 3.12 與 [uv](https://docs.astral.sh/uv/getting-started/installation/)。
2. 在 [Groq Console](https://console.groq.com/keys) 取得 API Key。
3. 不要把金鑰提交至 GitHub；設定環境變數後執行：

   Windows PowerShell:
   ```powershell
   $env:GROQ_API_KEY="你的金鑰"
   uv run python main.py
   ```
   macOS / Linux:
   ```bash
   export GROQ_API_KEY="你的金鑰"
   uv run python main.py
   ```
4. 開啟 `public/index.html`，查看 AI 生成的回答。

> 若 API 服務調整支援的模型，請透過 `GROQ_MODEL` 設定目前可用的模型 ID。

## 3. GitHub Actions 與 GitHub Pages
1. 建立公開 repository 並上傳檔案（包含 `.github/workflows/deploy.yml`）。
2. 開啟 Repository → Settings → Secrets and variables → Actions → New repository secret。
3. Secret 名稱設為 `GROQ_API_KEY`，值貼上自己的 Key。
4. Settings → Pages → Build and deployment → Source 選 **GitHub Actions**。
5. 推送到 `main`，或在 Actions → Build and deploy AI FAQ → Run workflow 手動執行。
6. 等 Actions 顯示綠色勾勾後，至 Settings → Pages 取得網站網址。

## 4. 執行結果
- Actions 日誌會顯示四題 AI 回答（不會印出金鑰）。
- Pages 網站包含：**做了什麼、怎麼執行、執行結果、AI 使用說明**。
- 若金鑰未設定、API 失敗或達到限額，workflow 會失敗，不會假裝生成成功。

## 5. AI 使用說明
- **使用工具：**
ChatGPT：協助規劃專案架構、撰寫 Python 程式、建立 GitHub Actions workflow，以及排除執行錯誤。
Groq API：使用 openai/gpt-oss-20b 模型產生繁體中文 FAQ 回答。
6. 使用 `stream=True` 啟用 Groq LLM 的 Streaming 功能。

7. 使用 `for chunk in response` 逐步接收模型生成的文字片段，並透過 `delta.content` 取得回答內容。

8. 使用 `flush=True` 即時輸出串流文字，並將文字片段整合成完整答案。

9. 修正新增串流程式碼時發生的 Python 縮排錯誤，並重新執行 GitHub Actions，確認 workflow #17 成功執行。

- **使用位置：**
main.py：LLM API 呼叫、提示詞設計及 FAQ 回答產生。render()：將 FAQ 問答結果轉換為 HTML 網頁。
.github/workflows/deploy.yml：自動執行 Python 並部署至 GitHub Pages。

- **個人修改與個人驗證：**
1.調整 GitHub Repository 檔案結構，將程式移至正確位置。
2.修正 Python 的縮排錯誤。
3.將原本使用 urllib 呼叫 Groq API 的程式改為官方 Python SDK。
4.將無法使用的模型更換為 openai/gpt-oss-20b。
5.設定 GitHub Actions Secrets，避免 API Key 出現在公開程式碼中。
  
**驗證結果：** 
測試日期：2026 年 10 月 29 日。
確認 Python 成功執行並產生四組 FAQ 回答。
確認 GitHub Actions 顯示綠色勾勾。
確認 GitHub Pages 成功部署，網頁可正常開啟。
確認網站有「做了什麼」、「怎麼執行」、「執行結果」及「AI 使用說明」四個區塊。
**Streaming 補充驗證：2026 年 12 月 2 日**

- 完成 Streaming 核心技術實作。
- 修正 Python IndentationError。
- GitHub Actions #17 執行成功（綠色勾勾）。
- 確認修改後的程式通過自動部署流程。



## 6. 專案檔案
```text
main.py                       # LLM 呼叫、資料產生和網頁產生
pyproject.toml                # uv 專案配置
.env.example                  # 環境變數範本（不是金鑰）
.gitignore                    # 排除 .env、產出檔案及虛擬環境
.github/workflows/deploy.yml  # GitHub Actions 自動部署
README.md                     # 功能、操作、執行與 AI 使用說明

main.py
pyproject.toml
README.md
.github/
    workflows/
        deploy.yml
## 8. W6 核心技術：Streaming（串流輸出）

### 技術目的

透過 Streaming 技術逐步接收大型語言模型生成的文字，而非等待完整回答生成後才一次取得結果。

### 核心程式碼

```python
response = client.chat.completions.create(
    model=MODEL,
    stream=True,
    messages=messages
)
```

串流資料接收方式：

```python
answer = ""

for chunk in response:
    if chunk.choices:
        content = chunk.choices[0].delta.content or ""
        print(content, end="", flush=True)
        answer += content

print()
return answer.strip()
```

### 執行流程

FAQ 問題輸入 → Groq LLM → Streaming 串流輸出 → 累積完整回答 → 產生 JSON 與 HTML → GitHub Actions 自動部署。

本專案在 Python 執行階段使用 Streaming 技術，GitHub Pages 則負責靜態展示生成完成的結果，符合課程 W6 核心技術要求。
```

## LLM 核心技術：Streaming（串流輸出）

本專案使用 Groq Python SDK，透過 `stream=True` 啟用 LLM 串流輸出功能。

### 技術實作方式

- 使用 `stream=True` 啟用串流模式。
- 使用 `for chunk in response` 逐步接收模型生成的文字片段。
- 使用 `chunk.choices[0].delta.content` 取得串流文字。
- 使用 `print(content, end="", flush=True)` 即時輸出生成內容。
- 將文字片段累積成完整回答，產生 FAQ 網頁。

### AI 使用與驗證說明

使用 ChatGPT 協助修改 Streaming 程式碼及排除 Python 縮排錯誤，並透過 GitHub Actions 重新執行程式與自動部署，確認 workflow 成功執行。

本專案使用 Streaming 技術，符合課程 W6 核心技術要求。
