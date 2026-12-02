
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

# 用量防護：每次 Space 被喚醒期間的 token 預算（冷啟動會重置），
# 防止單一路人無限刷對話燒額度；可透過環境變數調整
TOKEN_BUDGET = int(os.getenv("LLM_TOKEN_BUDGET", "100000"))
tokens_used = 0  # 本次執行會話的累計 token 數

def predict(message, history):
    # history 是 OpenAI 格式：[{"role": ..., "content": ...}, ...]
    global tokens_used
    if tokens_used >= TOKEN_BUDGET:
        yield {"role": "assistant", "content":
               "本次上線的免費額度已用完，Space 休眠後再喚醒會重置，請稍後再來 🙂"}
        return
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": message})
    reply = {"role": "assistant", "content": ""}
    for chunk in client.chat.completions.create(
        model=MODEL,
        messages=messages,
        stream=True,          # 開啟串流輸出
        stream_options={"include_usage": True},  # 最後一個 chunk 會帶實際 token 用量
    ):
        if chunk.usage:       # 計入實際用量（這個 chunk 的 choices 是空的）
            tokens_used += chunk.usage.total_tokens
        if not chunk.choices:   # 有些服務最後會回一個 choices 為空的 chunk
            continue
        reply["content"] += chunk.choices[0].delta.content or ""
        yield reply             # 每收到一段就重新整理頁面

demo = gr.ChatInterface(predict, title="串流聊天 Bot")
# 本機執行時開 share 拿临时公網連結；
# 部署到 Hugging Face Spaces 時平台會設 SPACE_ID，屆時不需要（也不該）再打隧道
ON_SPACES = bool(os.getenv("SPACE_ID"))

if ON_SPACES:
    # ZeroCPU 的 zerox runtime 啟動檢查要求至少一個 @spaces.GPU 裝飾的函式。
    # 本專案的運算都在外部 API（DeepSeek），這裡只是掛一個從不被呼叫的
    # 佔位函式通過檢查，讓一般 Gradio 應用的跑法能被 ZeroCPU 接受。
    import spaces

    @spaces.GPU
    def _zerox_pass_check():
        return True

# ZeroCPU 映像檔跑 SSR 的 Node 代理會被健康檢查停掉（RUNTIME_ERROR），
# 在 Spaces 上關掉 SSR，讓 Python 直接監聽 7860；本機維持預設自動
demo.launch(share=not ON_SPACES, ssr_mode=(False if ON_SPACES else None))
