"""Bảng lịch tuần sửa được (``views/components/week_cal/index.html``, HTML tự viết, không cần build).

Người dùng kéo khối học sang ô khác, kéo mép dưới để đổi độ dài, bấm ô trống để thêm khối học hoặc
việc riêng, bấm vào khối để đổi nhiệm vụ hay xoá. Buổi lên lớp và buổi thi chỉ để xem (sửa ở mục
Thời khoá biểu & lịch thi). Mỗi lần sửa, thành phần trả về cả lịch: ``{"blocks", "events", "nonce"}``.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

_COMPONENT = components.declare_component(
    "dp_week_cal", path=str(Path(__file__).resolve().parent / "components" / "week_cal"))


def calendar(data: dict, key: str = "week_cal") -> dict | None:
    """Vẽ lịch tuần. Trả lịch vừa sửa (đã lọc lần chạy lại mang giá trị cũ), hoặc ``None``."""
    stamp = hashlib.sha1(json.dumps(data, sort_keys=True, default=str).encode()).hexdigest()[:12]
    value = _COMPONENT(**data, stamp=stamp, key=key, default=None)
    if not isinstance(value, dict) or "blocks" not in value:
        return None
    seen = f"_{key}_nonce"
    if st.session_state.get(seen) == value.get("nonce"):
        return None
    st.session_state[seen] = value.get("nonce")
    return value
