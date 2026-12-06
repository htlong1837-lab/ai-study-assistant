"""Xếp tệp đính kèm vào thư mục (theo plan: D quét và gợi ý, người dùng quyết định ở trang đích).

Ở Hộp thư, tệp an toàn nằm trong cột "Gmail · chưa xếp" kèm gợi ý của DP. Người dùng kéo thả (hoặc tích
rồi chuyển) tệp vào một thư mục:

- ``assignment``: Bài tập → trang Trích xuất bài tập (và Hỏi đáp);
- ``material``: Tài liệu học → trang Hỏi đáp tài liệu;
- ``exam``: Lịch thi / kiểm tra → trang Lập lịch, đọc thành buổi thi để xác nhận;
- ``timetable``: Thời khoá biểu → trang Lập lịch, đọc thành buổi học để xác nhận;
- ``skip``: Bỏ qua.

Việc xếp được lưu trong ``state/attachments.json`` của tài khoản, kèm đường dẫn tệp đã quét an toàn, nên
trang đích (kể cả đang mở ở tab khác) đọc thẳng từ đó. Trang đích mới là nơi người dùng chọn dùng tệp.
"""
from __future__ import annotations

import re
import time
import unicodedata
from collections.abc import Mapping, MutableMapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PURPOSES: dict[str, tuple[str, str]] = {
    "assignment": ("📝", "Bài tập"),
    "material": ("📚", "Tài liệu học"),
    "exam": ("🧪", "Lịch thi"),
    "timetable": ("🗓️", "Thời khoá biểu"),
    "skip": ("🚫", "Bỏ qua"),
}
PAGE_OF = {"assignment": "Trích xuất bài tập", "material": "Hỏi đáp tài liệu", "exam": "Lập lịch",
           "timetable": "Lập lịch", "skip": ""}
STATE_KEY = "attachment_purpose"
USES = {"extraction": {"assignment"}, "qa": {"assignment", "material"}}

_KEYWORDS = (  # thứ tự quan trọng: từ khoá rõ nghĩa hơn đứng trước
    ("exam", ("lich thi", "lichthi", "kiem tra", "kiemtra", "giua ky", "cuoi ky", "thi cuoi", "thi giua",
              "ca thi", "phong thi", "exam", "midterm", "final test", "quiz")),
    ("timetable", ("thoi khoa bieu", "thoikhoabieu", "tkb", "timetable", "lich hoc", "lichhoc", "schedule")),
    ("assignment", ("de bai", "debai", "bai tap", "baitap", "btl", "assignment", "han nop", "deadline",
                    "nop bai", "do an", "project", "bao cao", "lich nop", "yeu cau")),
    ("material", ("slide", "bai giang", "giao trinh", "lecture", "chuong", "tai lieu", "syllabus",
                  "de cuong", "notes")),
)


@dataclass(frozen=True)
class FileRef:
    """Tệp đã xếp vào thư mục: đủ để trang đích mở lại tệp mà không cần phiên của Hộp thư."""
    sha256: str
    path: str
    name: str
    email_id: str
    subject: str
    purpose: str
    placed_at: float = 0.0
    done: bool = False
    email_ids: tuple[str, ...] = ()  # mọi thư chứa tệp này (cùng nội dung thì cùng một tệp)


def _fold(text: str) -> str:
    text = unicodedata.normalize("NFD", (text or "").lower().replace("đ", "d"))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[_\-.]+", " ", text)


def suggest(filename: str, text: str = "") -> str:
    """Thư mục gợi ý: tên tệp quyết định trước, rồi đến 3000 ký tự đầu của nội dung."""
    for source in (_fold(Path(filename).stem), _fold(text[:3000])):
        padded = f" {source} "
        for purpose, words in _KEYWORDS:
            if any(f" {w} " in padded or (len(w) > 4 and w in source) for w in words):
                return purpose
    ext = Path(filename).suffix.lower()
    if ext in {".pptx", ".mp4", ".mov", ".webm", ".mp3", ".m4a", ".wav"}:
        return "material"
    return "assignment" if ext in {".pdf", ".docx", ".xlsx", ".csv"} else "material"


def label(purpose: str) -> str:
    icon, name = PURPOSES.get(purpose, ("📄", purpose))
    return f"{icon} {name}"


def decisions(ws) -> dict[str, dict]:
    """{sha256: bản ghi xếp tệp} đã lưu của tài khoản."""
    d = ws.read_state("attachments", {}) or {}
    return {k: v for k, v in d.items() if isinstance(v, dict) and v.get("purpose") in PURPOSES}


def place(ws, state: MutableMapping[str, Any], sha: str, purpose: str, *, path: str, name: str,
          email_id: str = "", subject: str = "", email_ids: list[str] | tuple[str, ...] = ()) -> None:
    """Đặt tệp vào thư mục ``purpose`` (xếp lại thì thay chỗ cũ, xoá dấu "đã xác nhận")."""
    if purpose not in PURPOSES:
        raise ValueError(f"thư mục không hợp lệ: {purpose}")
    d = decisions(ws)
    ids = list(dict.fromkeys([*(email_ids or ()), *([email_id] if email_id else [])]))
    d[sha] = {"purpose": purpose, "done": False, "path": str(path), "name": name,
              "email_id": email_id or (ids[0] if ids else ""), "email_ids": ids,
              "subject": subject, "placed_at": time.time()}
    ws.write_state("attachments", d)
    sync(ws, state)


def unplace(ws, state: MutableMapping[str, Any], sha: str) -> None:
    """Đưa tệp về cột "Gmail · chưa xếp"."""
    d = decisions(ws)
    if d.pop(sha, None) is not None:
        ws.write_state("attachments", d)
    sync(ws, state)


def mark_done(ws, state: MutableMapping[str, Any], sha: str) -> None:
    """Người dùng đã xác nhận dùng tệp ở trang đích (ví dụ đã lưu lịch thi)."""
    d = decisions(ws)
    if sha in d:
        d[sha]["done"] = True
        ws.write_state("attachments", d)
    sync(ws, state)


def remember(ws, state: MutableMapping[str, Any], sha: str, purpose: str, done: bool = True) -> None:
    """Giữ cho mã cũ: đặt tệp vào thư mục (không có đường dẫn) rồi đánh dấu theo ``done``."""
    d = decisions(ws)
    old = d.get(sha, {})
    d[sha] = {**old, "purpose": purpose, "done": bool(done), "placed_at": old.get("placed_at", time.time())}
    ws.write_state("attachments", d)
    sync(ws, state)


def placed(ws, purposes: set[str] | tuple[str, ...] | None = None) -> list[FileRef]:
    """Tệp đã xếp (còn trên đĩa) trong các thư mục ``purposes``, mới xếp trước."""
    out = []
    for sha, v in decisions(ws).items():
        if purposes is not None and v["purpose"] not in purposes:
            continue
        path = v.get("path") or ""
        if not path or not Path(path).is_file():
            continue
        out.append(FileRef(sha, path, v.get("name") or Path(path).name, v.get("email_id", ""),
                           v.get("subject", ""), v["purpose"], float(v.get("placed_at", 0) or 0),
                           bool(v.get("done")),
                           tuple(v.get("email_ids") or ([v["email_id"]] if v.get("email_id") else []))))
    return sorted(out, key=lambda f: -f.placed_at)


def sync(ws, state: MutableMapping[str, Any]) -> None:
    """Chép thư mục của từng tệp vào phiên để các trang lọc theo."""
    state[STATE_KEY] = {sha: v["purpose"] for sha, v in decisions(ws).items()}


def allows(state: Mapping[str, Any], sha: str, use: str) -> bool:
    """Tệp ``sha`` có được dùng cho ``use`` ("extraction" | "qa") không.

    Phiên chưa từng mở Hộp thư mới (không có ``attachment_purpose``) giữ cách cũ: cho qua tất cả.
    """
    chosen = state.get(STATE_KEY)
    if not isinstance(chosen, Mapping):
        return True
    return chosen.get(sha) in USES[use]
