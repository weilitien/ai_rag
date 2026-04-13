# AI RAG Backend Demo

這是一個面試用的最小可行專案：**FastAPI + RAG + OpenAI + Chroma**。

## 功能
- `/health`：檢查服務狀態
- `/ask`：輸入問題，先做向量檢索，再交給 LLM 回答

## 為什麼這個專案適合面試
你可以用它展示：
- FastAPI API 設計
- RAG 流程理解
- in-memory 檢索
- Async 呼叫 LLM
- 錯誤處理與 schema 設計

## 專案結構
```bash
ai_rag_backend_project/
├─ app/
│  ├─ __init__.py
│  ├─ main.py
│  └─ rag_service.py
├─ data/
│  └─ knowledge_base.txt
├─ .env.example
├─ requirements.txt
└─ README.md
```

## 安裝
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

把 `.env` 內的 `OPENAI_API_KEY` 改成你的金鑰。

## 啟動
```bash
uvicorn app.main:app --reload
```

## 測試 API
```bash
curl http://127.0.0.1:8000/health
```

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Why is FastAPI good for AI backend services?", "top_k": 3}'
```

## 面試講法
### 1. RAG 流程
User question → Embedding → Vector DB retrieval → Context injection → LLM answer

### 2. 為什麼用 FastAPI
- 效能好
- 支援 async
- Pydantic 驗證方便
- 很適合做 AI inference gateway

### 3. 你還可以怎麼加強
- 加 `/ask/structured`，用 Pydantic 驗證模型輸出
- 加 Redis / Celery 做非同步任務
- 加 logging / metrics / token cost tracking
- 把 `knowledge_base.txt` 改成 PDF / DB / S3 文件來源

## 常見面試追問
### Q1. 怎麼降低 hallucination？
- 用 RAG
- 控制 prompt
- structured output validation
- fallback / retry

### Q2. 如果 LLM 很慢怎麼辦？
- async endpoints
- background jobs
- streaming response
- cache
- timeout / retry

### Q3. 為什麼不用傳統 DB 搜尋？
傳統 keyword search 對語意理解有限，向量搜尋更適合非結構化知識檢索。


## Notes
- This revised version avoids `chromadb` to reduce installation issues on local environments.
- Retrieval is implemented in memory using OpenAI embeddings + cosine similarity, which is enough for interview demos.
