from sentence_transformers import SentenceTransformer
from config.settings import settings

class EmbeddingGenerator:

    def __init__(self):

        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)

    def generate(self, texts):

        embeddings = self.model.encode(texts)

        return embeddings