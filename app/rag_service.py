import math
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import AsyncOpenAI


load_dotenv()


class RAGService:
    def __init__(self) -> None:
        self.client: AsyncOpenAI | None = None
        self.chat_model = os.getenv("OPENAI_CHAT_MODEL", "gpt-4.1-mini")
        self.embedding_model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
        self.docs_dir = os.getenv("DOCS_DIR", "data")
        self.chunks: list[dict[str, Any]] = []
        self.initialized = False

    async def initialize(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required")

        self.client = AsyncOpenAI(api_key=api_key)

        all_chunks = self._load_all_docs(self.docs_dir)
        self.chunks = await self._embed_chunks(all_chunks)
        self.initialized = True

    def _load_all_docs(self, docs_dir: str) -> list[dict[str, str]]:
        """Scan docs_dir and load all .txt / .md files, returning chunks with source metadata."""
        dir_path = Path(docs_dir)
        if not dir_path.exists():
            raise FileNotFoundError(f"Docs directory not found: {docs_dir}")

        all_chunks: list[dict[str, str]] = []
        for file_path in sorted(dir_path.glob("**/*")):
            if file_path.suffix not in {".txt", ".md"}:
                continue
            text = file_path.read_text(encoding="utf-8").strip()
            if not text:
                continue
            source = file_path.name
            for chunk_text in self._split_text(text):
                all_chunks.append({"text": chunk_text, "source": source})

        if not all_chunks:
            raise ValueError(f"No .txt or .md files found in: {docs_dir}")

        return all_chunks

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

    async def _embed_chunks(self, chunks: list[dict[str, str]]) -> list[dict[str, Any]]:
        if self.client is None:
            raise RuntimeError("OpenAI client is not initialized")

        embedded_chunks: list[dict[str, Any]] = []
        for chunk in chunks:
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=chunk["text"],
            )
            embedded_chunks.append(
                {
                    "text": chunk["text"],
                    "source": chunk["source"],
                    "embedding": response.data[0].embedding,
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

    async def retrieve(self, question: str, top_k: int = 3) -> list[dict[str, str]]:
        if not self.initialized:
            raise RuntimeError("RAG service is not initialized")

        query_embedding = await self._embed_query(question)

        scored: list[tuple[float, dict[str, str]]] = []
        for item in self.chunks:
            score = self._cosine_similarity(query_embedding, item["embedding"])
            scored.append((score, {"text": item["text"], "source": item["source"]}))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [chunk for _, chunk in scored[:top_k]]

    async def ask(self, question: str, top_k: int = 3) -> dict[str, Any]:
        if self.client is None:
            raise RuntimeError("OpenAI client is not initialized")

        retrieved = await self.retrieve(question, top_k=top_k)

        context_blocks = [f"[Source: {c['source']}]\n{c['text']}" for c in retrieved]
        context = "\n\n".join(context_blocks)

        prompt = f"""You are the official encyclopedia AI of an imaginary world.
Answer questions based strictly on the provided context.
If the answer cannot be found in the context, say you are not sure.
Always cite which source file the information comes from.

Context:
{context}

Question:
{question}""".strip()

        response = await self.client.responses.create(
            model=self.chat_model,
            input=prompt,
        )

        return {
            "question": question,
            "answer": response.output_text.strip(),
            "retrieved_chunks": [c["text"] for c in retrieved],
            "sources": list(dict.fromkeys(c["source"] for c in retrieved)),
        }


rag_service = RAGService()
