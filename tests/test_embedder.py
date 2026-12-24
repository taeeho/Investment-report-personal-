import subprocess
import sys
from types import SimpleNamespace

import pytest

from rag import embedder
from rag.embedder import EmbeddingError, embed_text


@pytest.fixture(autouse=True)
def fresh_model():
    embedder._get_model.cache_clear()
    yield
    embedder._get_model.cache_clear()


def test_model_library_is_not_imported_up_front():
    code = "import sys, rag.embedder; sys.exit('sentence_transformers' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code], check=False).returncode == 0


def test_load_failure_becomes_embedding_error(monkeypatch):
    def fail(name):
        raise OSError("offline")

    monkeypatch.setitem(sys.modules, "sentence_transformers", SimpleNamespace(SentenceTransformer=fail))
    with pytest.raises(EmbeddingError):
        embed_text("가나전자")
