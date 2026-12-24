from functools import lru_cache

from utils.config import get_embedding_model


class EmbeddingError(Exception):
    pass


@lru_cache(maxsize=1)
def _get_model():
    # import 만 몇 초가 걸려 첫 화면이 늦어지므로 분석할 때 불러온다.
    from sentence_transformers import SentenceTransformer

    name = get_embedding_model()
    try:
        return SentenceTransformer(name)
    except OSError as error:
        raise EmbeddingError(f"임베딩 모델({name})을 불러오지 못했습니다.") from error


def embed_text(texts):
    model = _get_model()
    if isinstance(texts, str):
        return model.encode([texts])[0].tolist()
    return model.encode(texts).tolist()
