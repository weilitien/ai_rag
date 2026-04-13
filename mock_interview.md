# Mock Interview: AI Backend Engineer

## 1. 什麼是 RAG？
**你可以答：**
RAG 是 Retrieval-Augmented Generation。它會先從知識庫檢索相關內容，再把內容連同問題一起送給 LLM，讓回答更貼近私有資料，也能降低 hallucination。

## 2. 為什麼 FastAPI 適合這種服務？
**你可以答：**
FastAPI 效能好，支援 async，也有 Pydantic 做 request/response validation，很適合做 AI backend gateway。

## 3. 如果 LLM 回應要 10 秒，你怎麼設計？
**你可以答：**
我會優先考慮 async endpoint，避免阻塞整個服務；如果任務更長，我會拆成 background job。若產品需要更好的體驗，我會加 streaming response、cache、timeout 和 retry。

## 4. 怎麼降低 hallucination？
**你可以答：**
第一層是 RAG，把回答限制在可信 context。第二層是 prompt 約束，例如告訴模型找不到就明講。第三層是 structured output validation，避免模型輸出不符合格式。

## 5. 你怎麼評估 RAG 品質？
**你可以答：**
我會分成 retrieval 跟 generation 兩段。Retrieval 看是否找回對的 chunk，Generation 看答案是否忠於 context、是否完整，以及 latency 和 cost。

## 6. Vector DB 在這裡扮演什麼角色？
**你可以答：**
它負責儲存文件的向量表示，讓系統可以用語意相似度而不是單純關鍵字來找內容。

## 7. 你的 QA 背景怎麼幫助 AI backend？
**你可以答：**
我的 QA 背景讓我更重視可靠性、驗證和監控。AI 系統不是只有能跑，還要能觀測、能檢查輸出品質，這些其實跟測試思維很接近。

## 8. 如果 retrieval 找錯 chunk，怎麼改善？
**你可以答：**
我會先檢查 chunk size、chunk overlap、embedding model 和 top-k 設定，必要時加入 reranking 或 metadata filtering。

## 9. 如果模型輸出 JSON 常常壞掉怎麼辦？
**你可以答：**
我會要求 structured output，並用 Pydantic 驗證。如果驗證失敗，就觸發 retry 或 fallback 邏輯，不直接把錯誤資料送進後端流程。

## 10. 如果要上 production，你還會補哪些東西？
**你可以答：**
我會補 observability、rate limiting、auth、cost monitoring、circuit breaker、cache、background jobs，還有 evaluation pipeline。
