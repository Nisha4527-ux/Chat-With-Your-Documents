from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from google import genai
import os

model = SentenceTransformer("all-MiniLM-L6-v2")

def create_vector_store(chunks):
    embeddings = model.encode(chunks)
    embeddings = np.array(embeddings).astype("float32")

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    return index, chunks

def ask_question(question, index, chunks):
    query_embedding = model.encode([question])
    query_embedding = np.array(query_embedding).astype("float32")

    distances, indices = index.search(query_embedding, k=3)

    context = "\n".join([chunks[i] for i in indices[0] if i < len(chunks)])

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Answer using only this document context:\n{context}\n\nQuestion: {question}"
    )

    return response.text