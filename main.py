
import os
import json
import html
import numpy as np

from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv
from groq import Groq
from fastembed import TextEmbedding

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "public"

load_dotenv(ROOT / ".env")

MODEL = "openai/gpt-oss-20b"
EMBED_MODEL = "BAAI/bge-small-zh-v1.5"

FAQ = [
    {
        "question": "忘記密碼怎麼辦？",
        "answer": "請點選登入頁面的忘記密碼功能，依照郵件指示重設密碼。"
    },
    {
        "question": "如何修改會員資料？",
        "answer": "登入後前往會員中心，修改個人資料後按儲存。"
    },
    {
        "question": "訂單取消後多久退款？",
        "answer": "退款時間依付款方式及商家政策而異，請查看訂單紀錄或聯繫客服。"
    },
    {
        "question": "沒有收到驗證信怎麼辦？",
        "answer": "請檢查垃圾郵件及信箱地址，必要時重新寄送驗證信。"
    }
]

QUESTIONS = [
    "我忘了登入密碼，如何重新設定？",
    "我要在哪裡更新個人資料？",
    "取消購買後何時可以收到退款？",
    "我的電子信箱沒有收到驗證郵件。"
]


# 1. Embedding 語意搜尋

def search_faq(question, embedder, vectors):
    query_vector = np.array(
        list(embedder.query_embed(question))[0]
    )

    scores = (
        vectors @ query_vector
        / (
            np.linalg.norm(vectors, axis=1)
            * np.linalg.norm(query_vector)
        )
    )

    index = int(np.argmax(scores))

    return {
        "faq_id": index,
        "question": FAQ[index]["question"],
        "answer": FAQ[index]["answer"],
        "similarity": round(float(scores[index]), 4)
    }


# 2. Tool Calling 工具呼叫

def get_faq(faq_id):
    if not isinstance(faq_id, int):
        raise ValueError("Invalid FAQ ID")

    if not 0 <= faq_id < len(FAQ):
        raise ValueError("Invalid FAQ ID")

    return FAQ[faq_id]


def call_tool(client, question, match):
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_faq",
                "description": "根據 FAQ ID 查詢客服知識庫",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "faq_id": {
                            "type": "integer"
                        }
                    },
                    "required": ["faq_id"],
                    "additionalProperties": False
                }
            }
        }
    ]

    messages = [
        {
            "role": "system",
            "content": (
                "你是客服助理。"
                "請呼叫 get_faq 工具查詢指定 FAQ ID。"
            )
        },
        {
            "role": "user",
            "content": (
                f"問題：{question}\n"
                f"請查詢 FAQ ID：{match['faq_id']}"
            )
        }
    ]

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
        tool_choice="required"
    )

    message = response.choices[0].message

    if not message.tool_calls:
        raise RuntimeError("No tool call returned")

    call = message.tool_calls[0]

    if call.function.name != "get_faq":
        raise RuntimeError("Unexpected tool")

    arguments = json.loads(call.function.arguments)

    if arguments["faq_id"] != match["faq_id"]:
        raise ValueError("FAQ ID mismatch")

    result = get_faq(**arguments)

    print("Tool Calling:", call.function.name)
    print("Arguments:", arguments)
    print("Tool result:", result)

    return {
        "name": call.function.name,
        "arguments": arguments,
        "result": result
    }


# 3. Structured Output 結構化輸出

def structured_output(client, question, tool_result):
    schema = {
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "enum": [
                    "帳號管理",
                    "會員資料",
                    "訂單退款",
                    "電子郵件"
                ]
            },
            "answer": {"type": "string"},
            "steps": {
                "type": "array",
                "items": {"type": "string"}
            }
        },
        "required": ["category", "answer", "steps"],
        "additionalProperties": False
    }

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "你是繁體中文客服助理。"
                    "根據提供的 FAQ 資料回答。"
                    "不得編造資料。"
                )
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "question": question,
                        "reference": tool_result
                    },
                    ensure_ascii=False
                )
            }
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "faq_response",
                "strict": True,
                "schema": schema
            }
        }
    )

    result = json.loads(
        response.choices[0].message.content
    )

    if set(result) != {"category", "answer", "steps"}:
        raise ValueError("Invalid structured output")

    if result["category"] not in schema["properties"]["category"]["enum"]:
        raise ValueError("Invalid category")

    if not isinstance(result["answer"], str):
        raise ValueError("Invalid answer")

    if not isinstance(result["steps"], list) or not all(
        isinstance(step, str) for step in result["steps"]
    ):
        raise ValueError("Invalid steps")

    print("Structured Output:", result)

    return result


# 4. Streaming 串流輸出

def streaming_answer(client, question, data):
    response = client.chat.completions.create(
        model=MODEL,
        stream=True,
        messages=[
            {
                "role": "system",
                "content": (
                    "請根據提供的資料，"
                    "以繁體中文生成簡潔的客服回答。"
                    "不可以增加未提供的資訊。"
                )
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "question": question,
                        "data": data
                    },
                    ensure_ascii=False
                )
            }
        ]
    )

    chunks = []

    for chunk in response:
        if chunk.choices:
            content = (
                chunk.choices[0].delta.content or ""
            )

            if content:
                print(content, end="", flush=True)
                chunks.append(content)

    print()

    answer = "".join(chunks).strip()

    if not answer:
        raise RuntimeError("Empty streaming answer")

    return {
        "answer": answer,
        "chunk_count": len(chunks),
        "chunks": chunks
    }


# 5. 產生 GitHub Pages

def render(results):
    cards = []

    for item in results:
        question = html.escape(item["question"])

        answer = html.escape(
            item["streaming"]["answer"]
        )

        match = html.escape(
            item["embedding"]["question"]
        )

        score = item["embedding"]["similarity"]

        tool = html.escape(
            item["tool"]["name"]
        )

        tool_data = html.escape(
            json.dumps(
                item["tool"]["result"],
                ensure_ascii=False,
                indent=2
            )
        )

        structured = html.escape(
            json.dumps(
                item["structured"],
                ensure_ascii=False,
                indent=2
            )
        )

        count = item["streaming"]["chunk_count"]

        chunks = html.escape(
            json.dumps(
                item["streaming"]["chunks"],
                ensure_ascii=False,
                indent=2
            )
        )

        cards.append(f"""
        <article>
            <h3>{question}</h3>
            <p>{answer}</p>

            <details open>
                <summary>Embedding 語意搜尋</summary>
                <p>最相似 FAQ：{match}</p>
                <p>Cosine similarity：{score}</p>
            </details>

            <details>
                <summary>Tool Calling 工具呼叫</summary>
                <p>呼叫函式：{tool}</p>
                <pre>{tool_data}</pre>
            </details>

            <details>
                <summary>Structured Output 結構化輸出</summary>
                <pre>{structured}</pre>
            </details>

            <details>
                <summary>Streaming 串流輸出</summary>
                <p>實際接收片段：{count} 個</p>
                <pre>{chunks}</pre>
            </details>
        </article>
        """)

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y-%m-%d %H:%M UTC")

    page = """
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport"
      content="width=device-width, initial-scale=1">
<title>AI FAQ Assistant 2.0</title>

<style>
* {box-sizing:border-box}

body {
    font-family:system-ui,sans-serif;
    background:#f1f5f9;
    color:#1e293b;
    max-width:980px;
    margin:auto;
    padding:24px;
    line-height:1.8;
}

header {
    background:linear-gradient(135deg,#17365d,#2563a6);
    color:white;
    padding:35px;
    border-radius:18px;
}

h1 {margin:0}

h2 {margin-top:32px}

.badges {
    display:flex;
    flex-wrap:wrap;
    gap:8px;
    margin-top:16px;
}

.badges span {
    background:#ffffff22;
    padding:5px 12px;
    border-radius:8px;
}

article {
    background:white;
    padding:24px;
    margin:18px 0;
    border:1px solid #dbe3ee;
    border-radius:12px;
}

h3 {color:#1d4e89}

details {
    background:#f8fafc;
    padding:12px;
    margin:8px 0;
    border-radius:6px;
}

summary {
    cursor:pointer;
    font-weight:bold;
}

pre {
    white-space:pre-wrap;
    overflow-wrap:anywhere;
    background:#e8eef5;
    padding:12px;
    border-radius:6px;
}

footer {color:#64748b}
</style>
</head>

<body>

<header>
<h1>AI FAQ Assistant 2.0</h1>
<p>Python × Groq LLM × GitHub Actions</p>

<div class="badges">
<span>Streaming</span>
<span>Structured Output</span>
<span>Tool Calling</span>
<span>Embedding</span>
</div>
</header>

<section>
<h2>1. 做了什麼</h2>

<p>使用 Python 建立 AI 客服問答系統，
整合四種 LLM 核心技術。</p>

<p>Embedding 語意搜尋 → Tool Calling 知識庫查詢
→ Structured Output → Streaming 回答。</p>
</section>

<section>
<h2>2. 怎麼執行</h2>

<p>設定 GROQ_API_KEY 環境變數或本機 .env 檔案。</p>

<pre>uv run python main.py</pre>

<p>透過 GitHub Actions 自動執行，
產生 HTML 與 JSON 並部署至 GitHub Pages。</p>
</section>

<section>
<h2>3. 執行結果</h2>

__CARDS__

<p>生成時間：__TIME__</p>
<p>LLM：openai/gpt-oss-20b</p>
<p>Embedding：BAAI/bge-small-zh-v1.5</p>

<p>
<a href="results.json">查看完整 JSON 執行結果</a>
</p>
</section>

<section>
<h2>4. AI 使用說明</h2>

<p>使用 ChatGPT 協助規劃架構、撰寫程式、
設計網頁及除錯；使用 Groq API 生成客服回答，
使用 FastEmbed 執行文字向量化。</p>

<p>實際修改與驗證紀錄請參考 GitHub README。</p>
</section>

<footer>
本網站為課程展示作品，FAQ 為示範資料。
網頁展示部署階段生成的結果，不是即時線上客服。
</footer>

</body>
</html>
"""

    page = page.replace("__CARDS__", "".join(cards))
    page = page.replace("__TIME__", timestamp)

    OUT.mkdir(parents=True, exist_ok=True)

    (OUT / "index.html").write_text(
        page, encoding="utf-8"
    )

    (OUT / "results.json").write_text(
        json.dumps(
            results,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


# 6. 主程式

def main():
    key = os.environ.get("GROQ_API_KEY")

    if not key:
        raise RuntimeError("Missing GROQ_API_KEY")

    client = Groq(api_key=key)

    embedder = TextEmbedding(
        model_name=EMBED_MODEL
    )

       documents = [
        item["question"] + " " + item["answer"]
        for item in FAQ
    ]

    vectors = np.array(
        list(embedder.passage_embed(documents))
    )

    vectors = np.array(
        list(embedder.embed(documents))
    )

    results = []

    for question in QUESTIONS:
        print("\nQuestion:", question)

        match = search_faq(
            question, embedder, vectors
        )

        print("Embedding:", match)

        tool_result = call_tool(
            client, question, match
        )

        structured = structured_output(
            client,
            question,
            tool_result["result"]
        )

        streamed = streaming_answer(
            client, question, structured
        )

        results.append({
            "question": question,
            "embedding": match,
            "tool": tool_result,
            "structured": structured,
            "streaming": streamed
        })

    render(results)

    print("Generated public/index.html")
    print("Generated public/results.json")


if __name__ == "__main__":
    main()
