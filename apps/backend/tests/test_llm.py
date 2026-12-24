from app.core.config import Settings
from app.services import llm


def test_llm_tanya_mengalir_lalu_cara_biasa_bila_kosong(monkeypatch):
    st = Settings(_env_file=None, ai_base_url="https://ai.example", ai_api_key="uji", ai_model="model-uji")
    monkeypatch.setattr(llm, "tanya_stream", lambda *a, **k: iter(["satu ", "dua"]))
    assert llm.tanya(st, "s", "p") == "satu dua"

    class Jawab:
        def raise_for_status(self): ...

        def json(self):
            return {"choices": [{"message": {"content": "utuh"}}]}

    monkeypatch.setattr(llm, "tanya_stream", lambda *a, **k: iter([]))
    monkeypatch.setattr(llm.httpx, "post", lambda *a, **k: Jawab())
    assert llm.tanya(st, "s", "p") == "utuh"
