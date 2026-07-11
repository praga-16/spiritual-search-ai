from sentence_transformers import SentenceTransformer
import torch

torch.set_num_threads(8)

class EmbeddingService:

    _model = None

    @classmethod
    def get_model(cls):

        if cls._model is None:

            print("Loading BGE-M3...")

            cls._model = SentenceTransformer(
                "BAAI/bge-m3",
                device="cpu"
            )

            print("Model Loaded Successfully")

        return cls._model