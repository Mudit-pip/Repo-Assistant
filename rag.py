import uuid
import git
import os
import re
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
from groq import Groq

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

index = None
bm25 = None
all_chunks = []
client = None


def tokenize(text):
    return re.findall(r"\w+", text.lower())


def chunk_text(text, chunk_size=800, overlap=150):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunks.append(text[start:end])

        start += chunk_size - overlap

    return chunks


def load_repository(
    repo_url,
    groq_api_key,
    chunk_size=800,
    overlap=150
):

    global index
    global bm25
    global all_chunks
    global client

    client = Groq(
        api_key=groq_api_key
    )

    # UNIQUE TEMP FOLDER EVERY TIME
    local_path = f"temp_repo_{uuid.uuid4().hex[:8]}"

    print("Cloning:", repo_url)

    git.Repo.clone_from(
        repo_url,
        local_path
    )

    ALLOWED_EXTENSIONS = {
        ".py", ".java", ".kt", ".cpp", ".c", ".h",
        ".js", ".ts", ".html", ".css", ".xml",
        ".json", ".md", ".txt", ".gradle"
    }

    documents = []

    for root, dirs, files in os.walk(local_path):

        dirs[:] = [
            d for d in dirs
            if d not in {
                ".git",
                ".idea",
                "__pycache__",
                "build",
                "dist",
                ".gradle",
                "node_modules"
            }
        ]

        for file in files:

            ext = os.path.splitext(file)[1]

            if ext not in ALLOWED_EXTENSIONS:
                continue

            filepath = os.path.join(
                root,
                file
            )

            try:

                with open(
                    filepath,
                    "r",
                    encoding="utf-8"
                ) as f:

                    content = f.read()

                documents.append({
                    "path": filepath,
                    "content": content
                })

            except Exception:
                pass

    print("Files:", len(documents))

    all_chunks = []

    for doc in documents:

        chunks = chunk_text(
            doc["content"],
            chunk_size,
            overlap
        )

        for i, chunk in enumerate(chunks):

            all_chunks.append({
                "path": doc["path"],
                "chunk_id": i,
                "text": chunk
            })

    print("Chunks:", len(all_chunks))

    texts = [
        chunk["text"]
        for chunk in all_chunks
    ]

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True
    )

    index = faiss.IndexFlatL2(
        embeddings.shape[1]
    )

    index.add(
        embeddings.astype("float32")
    )

    tokenized_chunks = [
        tokenize(chunk["text"])
        for chunk in all_chunks
    ]

    bm25 = BM25Okapi(
        tokenized_chunks
    )

    return {
        "files": len(documents),
        "chunks": len(all_chunks)
    }

def hybrid_search(
    query,
    k_faiss=20,
    k_bm25=20
):

    q_embedding = model.encode(
        [query],
        convert_to_numpy=True
    ).astype("float32")

    D, I = index.search(
        q_embedding,
        k=k_faiss
    )

    faiss_indices = I[0]

    bm25_scores = bm25.get_scores(
        tokenize(query)
    )

    bm25_indices = np.argsort(
        bm25_scores
    )[::-1][:k_bm25]

    combined = []

    seen = set()

    for idx in faiss_indices:
        if idx not in seen:
            combined.append(idx)
            seen.add(idx)

    for idx in bm25_indices:
        if idx not in seen:
            combined.append(idx)
            seen.add(idx)

    return combined


def answer_question(
    question,
    temperature=0,
    top_k_faiss=20,
    top_k_bm25=20,
    max_chunks=10,
    model_name="llama-3.1-8b-instant"
):

    results = hybrid_search(
        question,
        top_k_faiss,
        top_k_bm25
    )

    context = ""

    for idx in results[:max_chunks]:

        chunk = all_chunks[idx]

        context += f"""
FILE: {chunk['path']}

{chunk['text']}

==================================================
"""

    response = client.chat.completions.create(
        model=model_name,
        temperature=temperature,
        messages=[
            {
                "role": "system",
                "content": """
You are a repository assistant.

Answer ONLY from the repository context.

Mention file names whenever possible.
"""
            },
            {
                "role": "user",
                "content": f"""
Repository Context:

{context}

Question:

{question}
"""
            }
        ]
    )

    return response.choices[0].message.content