---
title: 串流聊天 Bot
emoji: 🤖
colorFrom: blue
colorTo: purple
sdk: gradio
app_file: chatbot.py
pinned: false
---

# 可分享連結的串流聊天 Bot

Gradio 聊天介面，串流回覆，模型端走任何 OpenAI 相容 API（預設 DeepSeek，可透過環境變數切換）。

## 本地執行

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # 填入自己的金鑰
python chatbot.py
```

## 環境變數（.env 或託管平台的 Variables）

| 變數 | 說明 | 預設 |
|---|---|---|
| `LLM_API_KEY` | API 金鑰 | 無 |
| `LLM_BASE_URL` | OpenAI 相容端點 | `https://api.deepseek.com/v1` |
| `LLM_MODEL` | 模型名稱 | `deepseek-chat` |
| `LLM_TOKEN_BUDGET` | 每次上線會話的 token 用量上限（超出後友善提示，休眠重啟後重置） | `100000` |
