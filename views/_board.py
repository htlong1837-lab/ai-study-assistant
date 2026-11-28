"""Bảng kéo thả tệp đính kèm (Hộp thư) và bộ nghe tín hiệu ở trang đích.

Thành phần HTML tự viết (``views/components/file_board/index.html``), không cần build:
- chế độ ``board``: cột "Gmail · chưa xếp" và các thư mục; kéo thả hoặc tích rồi chuyển. Trả về
  ``{"moves": [{"sha", "folder"}], "nonce"}`` sau mỗi lần chuyển.
- chế độ ``listen``: khung ẩn ở trang đích, nghe ``BroadcastChannel("dp-files")``. Khi Hộp thư (kể cả ở
  tab khác) vừa xếp tệp vào thư mục của trang, nó làm trang chạy lại để tệp mới hiện ra (con trỏ mang vào).
"""
from __future__ import annotations

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

_COMPONENT = components.declare_component(
    "dp_file_board", path=str(Path(__file__).resolve().parent / "components" / "file_board"))


def board(files: list[dict], folders: list[dict], broadcast: dict | None, key: str = "file_board"):
    """Vẽ bảng. Trả lần chuyển mới nhất (đã lọc lần lặp lại), hoặc ``None``."""
    value = _COMPONENT(mode="board", files=files, folders=folders, broadcast=broadcast, key=key, default=None)
    if not isinstance(value, dict) or not value.get("moves"):
        return None
    seen_key = f"_{key}_nonce"
    if st.session_state.get(seen_key) == value.get("nonce"):
        return None
    st.session_state[seen_key] = value.get("nonce")
    return value["moves"]


def listen(purposes: list[str] | tuple[str, ...], key: str) -> None:
    """Khung ẩn: trang chạy lại khi có tệp mới được xếp vào một trong ``purposes``."""
    _COMPONENT(mode="listen", listen=list(purposes), key=key, default=None)
