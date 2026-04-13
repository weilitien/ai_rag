import math
import os
from typing import Any

from dotenv import load_dotenv
from openai import AsyncOpenAI


load_dotenv()


class RAGService:
    def __init__(self) -> None:
        self.client: AsyncOpenAI | None = None
        self.chat_model = os.getenv("OPENAI_CHAT_MODEL", "gpt-4.1-mini")
        self.embedding_model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
        self.docs_path = os.getenv("DOCS_PATH", "data/knowledge_base.txt")
        self.chunks: list[dict[str, Any]] = []
        self.initialized = False

    async def initialize(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required")

        self.client = AsyncOpenAI(api_key=api_key)

        raw_text = self._load_docs(self.docs_path)
        chunks = self._split_text(raw_text, chunk_size=400, overlap=80)
        self.chunks = await self._embed_chunks(chunks)
        self.initialized = True

    def _load_docs(self, path: str) -> str:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Knowledge base file not found: {path}")

        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()

    def _split_text(self, text: str, chunk_size: int = 400, overlap: int = 80) -> list[str]:
        if not text:
            return []

        chunks: list[str] = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = min(start + chunk_size, text_length)
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            if end == text_length:
                break

            start = max(end - overlap, 0)

        return chunks

    async def _embed_chunks(self, chunks: list[str]) -> list[dict[str, Any]]:
        if self.client is None:
            raise RuntimeError("OpenAI client is not initialized")

        embedded_chunks: list[dict[str, Any]] = []

        for chunk in chunks:
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=chunk,
            )
            embedding = response.data[0].embedding
            embedded_chunks.append(
                {
                    "text": chunk,
                    "embedding": embedding,
                }
            )

        return embedded_chunks

    async def _embed_query(self, query: str) -> list[float]:
        if self.client is None:
            raise RuntimeError("OpenAI client is not initialized")

        response = await self.client.embeddings.create(
            model=self.embedding_model,
            input=query,
        )
        return response.data[0].embedding

    def _cosine_similarity(self, a: list[float], b: list[float]) -> float:
        dot_product = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(y * y for y in b))

        if norm_a == 0 or norm_b == 0:
            return 0.0

        return dot_product / (norm_a * norm_b)

    async def retrieve(self, question: str, top_k: int = 3) -> list[str]:
        if not self.initialized:
            raise RuntimeError("RAG service is not initialized")

        query_embedding = await self._embed_query(question)

        scored_chunks: list[tuple[float, str]] = []
        for item in self.chunks:
            score = self._cosine_similarity(query_embedding, item["embedding"])
            scored_chunks.append((score, item["text"]))

        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        return [text for _, text in scored_chunks[:top_k]]

    async def ask(self, question: str, top_k: int = 3) -> dict[str, Any]:
        if self.client is None:
            raise RuntimeError("OpenAI client is not initialized")

        retrieved_chunks = await self.retrieve(question, top_k=top_k)
        context = "\n\n".join(retrieved_chunks)

        prompt = f"""
You are a helpful AI assistant.
Answer the user's question only based on the provided context.
If the answer cannot be found in the context, say you are not sure.

Context:
{context}

Question:
{question}
""".strip()

        response = await self.client.responses.create(
            model=self.chat_model,
            input=prompt,
        )

        answer = response.output_text.strip()

        return {
            "question": question,
            "answer": answer,
            "retrieved_chunks": retrieved_chunks,
        }


rag_service = RAGService()