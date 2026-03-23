import faiss
import numpy as np
from config.settings import settings

class VectorStore:

    def __init__(self):

        self.index = faiss.IndexFlatL2(settings.VECTOR_DIM)

        self.logs = []

    def add(self, embeddings, logs):

        self.index.add(np.array(embeddings).astype("float32"))

        self.logs.extend(logs)

    def search(self, query_embedding, k=5):

        D, I = self.index.search(query_embedding, k)

        results = []

        for idx in I[0]:
            results.append(self.logs[idx])

        return results