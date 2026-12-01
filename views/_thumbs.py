"""Ảnh thu nhỏ cho trang Hỏi đáp (kiểu Google Drive): trang PDF, ảnh; tệp khác dùng đoạn chữ đầu trang."""
from __future__ import annotations

import base64
import io
from pathlib import Path

import streamlit as st

MAX_PAGES = 40
WIDTH = 120  # px, đủ nét cho cột ảnh trang
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}


def _uri(data: bytes, mime: str = "image/png") -> str:
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


def _pdf(data: bytes) -> list[str]:
    try:
        import fitz  # PyMuPDF
    except ImportError:
        return []
    out = []
    with fitz.open(stream=data, filetype="pdf") as doc:
        for i, page in enumerate(doc):
            if i >= MAX_PAGES:
                break
            zoom = WIDTH * 2 / max(page.rect.width, 1)  # gấp đôi cho màn hình nét
            out.append(_uri(page.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).tobytes("png")))
    return out


def _image(data: bytes) -> list[str]:
    try:
        from PIL import Image

        img = Image.open(io.BytesIO(data))
        img.thumbnail((WIDTH * 3, WIDTH * 4))
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=80)
        return [_uri(buf.getvalue(), "image/jpeg")]
    except Exception:  # noqa: BLE001 — HEIC… không xem trước được
        return []


def page_images(path: str, sha: str) -> list[str]:
    """Ảnh từng trang (PDF) hoặc chính ảnh đó, dạng data URI; tệp khác trả rỗng. Lưu đệm theo phiên."""
    cache = st.session_state.setdefault("_thumbs", {})
    if sha not in cache:
        p = Path(path)
        try:
            data = p.read_bytes()
        except OSError:
            data = b""
        ext = p.suffix.lower()
        cache[sha] = _pdf(data) if ext == ".pdf" and data else _image(data) if ext in IMAGE_EXT and data else []
    return cache[sha]


def page_tiles(path: str, sha: str, document) -> list[dict]:
    """Ô cho cột trang bên trái: ảnh trang nếu có, không thì đoạn chữ đầu của trang."""
    images = page_images(path, sha)
    tiles = []
    for i, page in enumerate(document.pages[:MAX_PAGES]):
        text = " ".join((page.text or "").split())[:140]
        tiles.append({"n": page.number, "thumb": images[i] if i < len(images) else "", "text": text})
    if not tiles and images:
        tiles = [{"n": 1, "thumb": images[0], "text": ""}]
    return tiles
