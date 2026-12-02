
# 安裝一下依賴：pip install -r requirements.txt

import os
import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # 從 .env 讀取設定

# 只要符合 OpenAI API 格式，換三個環境變數就能切換供應商：
#   外部：DeepSeek / OpenRouter / 火山引擎…（填各自的 base_url 與 model）
#   本地：Ollama 等（base_url 填 http://localhost:11434/v1，金鑰随便填）
client = OpenAI(
    api_key=os.getenv("LLM_API_KEY", "not-needed"),
    base_url=os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1"),
)
MODEL = os.getenv("LLM_MODEL", "deepseek-chat")

def predict(message, history):
    # history 是 OpenAI 格式：[{"role": ..., "content": ...}, ...]
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": message})
    reply = {"role": "assistant", "content": ""}
    for chunk in client.chat.completions.create(
        model=MODEL,
        messages=messages,
        stream=True,          # 開啟串流輸出
    ):
        if not chunk.choices:   # 有些服務最後會回一個 choices 為空的 chunk
            continue
        reply["content"] += chunk.choices[0].delta.content or ""
        yield reply             # 每收到一段就重新整理頁面

demo = gr.ChatInterface(predict, title="我的第一個 AI 應用")
# 本機執行時開 share 拿临时公網連結；
# 部署到 Hugging Face Spaces 時平台會設 SPACE_ID，屆時不需要（也不該）再打隧道
ON_SPACES = bool(os.getenv("SPACE_ID"))
demo.launch(share=not ON_SPACES)
