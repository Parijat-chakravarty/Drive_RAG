from functools import lru_cache
from sentence_transformers import SentenceTransformer

@lru_cache
def model():
    return SentenceTransformer("BAAI/bge-small-en-v1.5")

def embed(texts):
    return model().encode(texts, batch_size=32, normalize_embeddings=True).astype("float32")
