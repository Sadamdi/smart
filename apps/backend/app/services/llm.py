"""Klien layanan AI (endpoint OpenAI-compatible). Dipakai hanya untuk membaca dokumen dan menjawab chatbot.

Tidak pernah dipakai untuk menentukan peringkat rekomendasi. Bila konfigurasi kosong atau layanan gagal, melempar
UpstreamUnavailable dengan pesan jelas agar pemanggil turun ke jalur manual.
"""

import json
import time
from collections.abc import Iterator

import httpx

from app.core.config import Settings
from app.core.errors import UpstreamUnavailable


def tersedia(settings: Settings) -> bool:
    return bool(settings.ai_base_url and settings.ai_api_key and settings.ai_model)


def tanya(settings: Settings, sistem: str, pesan: str, timeout: float = 30.0, gambar_url: str | None = None) -> str:
    if not tersedia(settings):
        raise UpstreamUnavailable("Layanan AI belum dikonfigurasi")
    if not gambar_url and (jawab := _tanya_mengalir(settings, sistem, pesan, timeout)):
        return jawab
    model = settings.ai_model
    isi: str | list = pesan
    if gambar_url:
        model = settings.ai_model_gambar or settings.ai_model
        isi = [{"type": "text", "text": pesan}, {"type": "image_url", "image_url": {"url": gambar_url}}]
    try:
        r = httpx.post(
            settings.ai_base_url.rstrip("/") + "/chat/completions",
            headers={"Authorization": f"Bearer {settings.ai_api_key}"},
            json={
                "model": model,
                "messages": [{"role": "system", "content": sistem}, {"role": "user", "content": isi}],
                "temperature": 0.2,
                "stream": False,  # sebagian gerbang mengalirkan jawaban bila tidak diminta sebaliknya
            },
            timeout=timeout,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
        raise UpstreamUnavailable("Layanan AI sedang tidak tersedia, coba lagi nanti") from exc


def _tanya_mengalir(settings: Settings, sistem: str, pesan: str, timeout: float) -> str:
    """Jawaban utuh lewat aliran. Sebagian gerbang menahan jawaban panjang sampai habis waktu bila tidak dialirkan. Kosong bila
    gerbangnya tidak mendukung aliran, sehingga pemanggil memakai cara biasa."""
    habis, potongan = time.monotonic() + timeout, []
    for teks in tanya_stream(settings, sistem, pesan, timeout=min(timeout, 60)):
        potongan.append(teks)
        if time.monotonic() > habis:
            raise UpstreamUnavailable("Layanan AI sedang tidak tersedia, coba lagi nanti")
    return "".join(potongan).strip()


def tanya_stream(settings: Settings, sistem: str, pesan: str, timeout: float = 120.0) -> Iterator[str]:
    """Jawaban AI per potongan teks (SSE endpoint OpenAI-compatible). Menutup koneksi bila pemanggil berhenti membaca."""
    if not tersedia(settings):
        raise UpstreamUnavailable("Layanan AI belum dikonfigurasi")
    try:
        with httpx.stream(
            "POST",
            settings.ai_base_url.rstrip("/") + "/chat/completions",
            headers={"Authorization": f"Bearer {settings.ai_api_key}"},
            json={
                "model": settings.ai_model,
                "messages": [{"role": "system", "content": sistem}, {"role": "user", "content": pesan}],
                "temperature": 0.2,
                "stream": True,
            },
            timeout=timeout,
        ) as r:
            r.raise_for_status()
            for baris in r.iter_lines():
                if not baris.startswith("data:"):
                    continue
                isi = baris[5:].strip()
                if isi == "[DONE]":
                    return
                try:
                    teks = json.loads(isi)["choices"][0]["delta"].get("content")
                except (KeyError, IndexError, ValueError):
                    continue
                if teks:
                    yield teks
    except httpx.HTTPError as exc:
        raise UpstreamUnavailable("Layanan AI sedang tidak tersedia, coba lagi nanti") from exc
