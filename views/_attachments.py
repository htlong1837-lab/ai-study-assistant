"""Tệp đính kèm: bảng kéo thả ở Hộp thư và phần nhận tệp ở các trang đích.

Theo plan: Hộp thư (Module D) quét an toàn và gợi ý thư mục cho từng tệp; người dùng kéo thả hoặc tích rồi
chuyển tệp vào thư mục. Trang đích mới là nơi người dùng quyết định dùng tệp: Trích xuất tích tệp để trích,
Hỏi đáp chọn tệp để hỏi, Lập lịch đọc lịch thi / thời khoá biểu thành bảng để sửa rồi xác nhận.
"""
from __future__ import annotations

import io
import re
import time
from collections.abc import Callable
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from core import clock
from core.contracts import SafeAttachment, SafetyStatus
from db.repository import Repository
from modules.email_security import purpose
from modules.qa.file_readers import IMAGE_MIME, MEDIA_MIME
from modules.scheduler import exams as exam_mod
from modules.scheduler.timetable import load_timetable_csv
from modules.scheduler.timetable_image import (
    FIELDS as TT_FIELDS, MIME as TT_MIME, TimetableImageError, gemini_generate, read_timetable_data,
    to_csv as tt_to_csv,
)
from views import _board, _gemini, _ui

FOLDERS = [{"id": pid, "icon": icon, "name": name,
            "hint": f"→ {purpose.PAGE_OF[pid]}" if purpose.PAGE_OF[pid] else "Không dùng"}
           for pid, (icon, name) in purpose.PURPOSES.items()]
EXAM_COLS = {"mon": "Môn", "ngay": "Ngày (dd/mm/yyyy)", "bat_dau": "Bắt đầu", "ket_thuc": "Kết thúc",
             "phong": "Phòng", "hinh_thuc": "Hình thức", "gio_on": "Giờ ôn"}
TT_COLS = {"thu": "Thứ", "bat_dau": "Bắt đầu", "ket_thuc": "Kết thúc", "mon": "Môn", "phong": "Phòng"}


def display_name(path: str) -> str:
    """Tên tệp cho người dùng (bỏ tiền tố mã băm D thêm khi lưu)."""
    return re.sub(r"^[0-9a-f]{16}_", "", Path(path).name)


def _files(items) -> list[tuple]:
    """(tệp, các email đã xử lý chứa nó) của mọi thư không độc, mỗi tệp một lần.

    Hai thư gửi cùng một tệp (cùng nội dung, kể cả khác tên) là cùng một tệp: giữ đủ cả hai thư,
    để khi xếp tệp thì cả hai thư cùng được chuyển tiếp và trang Trích xuất nối tệp với từng thư.
    """
    by_sha: dict[str, tuple] = {}
    for p in items:
        if p.email.safety is SafetyStatus.MALICIOUS:
            continue
        for a in p.safe_attachments:
            if a.sha256 in by_sha:
                if p not in by_sha[a.sha256][1]:
                    by_sha[a.sha256][1].append(p)
            else:
                by_sha[a.sha256] = (a, [p])
    return list(by_sha.values())


def _text(a) -> str:
    """Chữ trong tệp (để gợi ý và đọc lịch thi bằng luật). Ảnh/video không đọc ở đây (cần AI)."""
    cache = st.session_state.setdefault("_att_text", {})
    if a.sha256 in cache:
        return cache[a.sha256]
    doc = (st.session_state.get("verified_documents") or {}).get(a.sha256)
    text = ""
    if doc is not None:
        text = "\n".join(pg.text for pg in doc.pages)
    else:
        path = Path(a.path)
        if path.suffix.lower() not in IMAGE_MIME and path.suffix.lower() not in MEDIA_MIME:
            try:
                from modules.qa.loader import load_document_bytes

                text = "\n".join(pg.text for pg in load_document_bytes(path.name, path.read_bytes()).pages)
            except Exception:  # noqa: BLE001 — tệp hỏng: vẫn cho người dùng xếp
                text = ""
    cache[a.sha256] = text
    return text


def _forwardable(p) -> bool:
    return p.email.safety is SafetyStatus.SAFE or bool(p.user_approved)


# --------------------------------------------------------------------------- Hộp thư: bảng kéo thả
def board_files(ws, items) -> tuple[list[dict], dict]:
    """Dữ liệu cho bảng: mỗi tệp một thẻ, ở cột Gmail nếu chưa xếp. Trả (thẻ, sha → (tệp, email))."""
    saved = purpose.decisions(ws)
    cards, index = [], {}
    for a, ps in _files(items):
        name = display_name(a.path)
        icon = _ui.file_label(name).split(" ", 1)[0]
        rec = saved.get(a.sha256)
        folder = rec["purpose"] if rec else "inbox"
        subject = " · ".join(dict.fromkeys(p.email.subject or "" for p in ps))
        cards.append({"sha": a.sha256, "name": name, "icon": icon, "subject": subject,
                      "suggest": purpose.suggest(name, _text(a)), "folder": folder,
                      "locked": folder == "inbox" and not any(_forwardable(p) for p in ps),
                      "done": bool(rec and rec.get("done"))})
        index[a.sha256] = (a, ps)
    return cards, index


def apply_moves(ws, state, index: dict, moves: list[dict], forward: Callable) -> set[str]:
    """Lưu các lần chuyển tệp. Trả các thư mục vừa nhận tệp (để báo trang đích)."""
    touched = set()
    for m in moves:
        sha, folder = m.get("sha"), m.get("folder")
        if sha not in index:
            continue
        a, ps = index[sha]
        ok = [p for p in ps if _forwardable(p)]
        if folder == "inbox":
            purpose.unplace(ws, state, sha)
        elif folder in purpose.PURPOSES and ok:
            if folder != "skip":
                for p in ok:
                    forward(p)  # mọi thư chứa tệp đi qua cổng chuyển tiếp của D như cũ
            purpose.place(ws, state, sha, folder, path=a.path, name=display_name(a.path),
                          email_id=ok[0].email.id, email_ids=[p.email.id for p in ok],
                          subject=" · ".join(dict.fromkeys(p.email.subject or "" for p in ok)))
            touched.add(folder)
    return touched


def inbox_board(ws, items, forward: Callable) -> None:
    cards, index = board_files(ws, items)
    if not cards:
        return
    purpose.sync(ws, st.session_state)
    waiting = sum(c["folder"] == "inbox" for c in cards)
    st.subheader("📎 Tệp đính kèm")
    st.caption(f"{waiting} tệp chưa xếp. Kéo thả tệp vào thư mục, hoặc tích chọn rồi chuyển; "
               "trang đích sẽ nhận tệp để bạn quyết định dùng." if waiting else
               "Đã xếp hết tệp. Mở trang đích để dùng tệp, hoặc kéo tệp về Gmail để xếp lại.")
    moves = _board.board(cards, FOLDERS, st.session_state.get("_board_broadcast"))
    if moves:
        touched = apply_moves(ws, st.session_state, index, moves, forward)
        st.session_state["_board_broadcast"] = {"purposes": sorted(touched), "nonce": time.time()}
        st.session_state.pop("sched", None)
        if touched:
            st.toast("Đã chuyển tệp: " + ", ".join(purpose.label(t) for t in sorted(touched)), icon="📎")
        st.rerun()


# --------------------------------------------------------------------------- trang đích
def arrivals(refs, page: str) -> set[str]:
    """Tệp trang ``page`` chưa thấy trong phiên này (hiện nhãn "mới", con trỏ mang từ Hộp thư vào)."""
    seen = st.session_state.setdefault(f"_seen_{page}", set())
    new = {r.sha256 for r in refs} - seen
    seen |= new
    return new


def arrive_box(sha: str, new: bool):
    """Khung bọc một tệp; tệp vừa tới có lớp ``st-key-arrive_…`` để con trỏ "Hộp thư" mang vào."""
    return st.container(key=f"{'arrive' if new else 'file'}_{sha[:12]}")


def file_chip(ref, new: bool) -> str:
    badge = '<span class="nh-chip" style="background:#FFE8D6;color:#9A3412">🆕 mới tới</span>' if new else ""
    return (f'<div class="nh-chips"><span class="nh-chip" title="{escape(ref.subject)}">'
            f'{escape(_ui.file_label(ref.name))}</span>{badge}</div>')


def parsed(ref):
    """``ParsedDocument`` của tệp đã xếp (đọc một lần mỗi phiên). Lỗi thì ``None``."""
    cache = st.session_state.setdefault("_att_parsed", {})
    if ref.sha256 not in cache:
        try:
            from modules.qa.loader import load_document_bytes

            cache[ref.sha256] = load_document_bytes(ref.name, Path(ref.path).read_bytes())
        except Exception:  # noqa: BLE001
            cache[ref.sha256] = None
    return cache[ref.sha256]


def qa_pairs(ws) -> list[tuple]:
    """(SafeAttachment, ParsedDocument, tệp) cho Hỏi đáp: thư mục Bài tập và Tài liệu học."""
    out = []
    for ref in purpose.placed(ws, ("assignment", "material")):
        doc = parsed(ref)
        if doc is not None:
            out.append((SafeAttachment(ref.path, ref.sha256, ref.email_id or "hop-thu"), doc, ref))
    return out


UPLOAD_EMAIL_ID = "tai-len"  # "thư" giả cho tệp kéo từ máy vào (không có email gốc)


def add_upload(ws, state, filename: str, data: bytes, folder: str = "material") -> tuple[str, str]:
    """Tệp kéo từ máy vào Hỏi đáp: đi qua đúng bộ quét tệp đính kèm của Module D (nguyên tắc II).

    Chỉ tệp AN TOÀN mới được lưu vào thư mục riêng của tài khoản và xếp vào ``folder``.
    Trả (``"ok"`` | ``"blocked"`` | ``"unsupported"``, câu báo cho người dùng).
    """
    import hashlib

    from modules.email_security.attachment_scanner import scan_attachment
    from modules.qa.file_readers import READABLE_EXT

    name = Path(filename or "tep").name.strip() or "tep"
    if Path(name).suffix.lower() not in READABLE_EXT:
        return "unsupported", f"{name}: chưa đọc được loại tệp này."
    sha = hashlib.sha256(data).hexdigest()
    dest = ws.attachments_dir / "tai-len" / f"{sha[:16]}_{name}"
    result = scan_attachment(data, name, str(dest), UPLOAD_EMAIL_ID)
    if result.status is not SafetyStatus.SAFE:
        why = "; ".join(result.reasons[:2]) or "không qua được kiểm tra an toàn"
        return "blocked", f"{name}: bị chặn ({why})."
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        dest.write_bytes(data)
    purpose.place(ws, state, sha, folder, path=str(dest), name=name, email_id=UPLOAD_EMAIL_ID,
                  subject="Tải lên từ máy")
    return "ok", sha


def extraction_files(ws) -> list[tuple]:
    """Trang Trích xuất: tệp trong thư mục Bài tập, mỗi tệp một ô tích. Trả (tệp, tài liệu) được tích."""
    every = purpose.placed(ws, ("assignment",))
    refs = [r for r in every if not r.done]  # tệp đã trích xuất xong thì rời ô đầu vào
    if len(every) > len(refs):
        st.caption(f"{len(every) - len(refs)} tệp đã trích xuất xong được ẩn.")
    if not refs:
        return []
    new = arrivals(refs, "extraction")
    chosen = []
    for ref in refs:
        with arrive_box(ref.sha256, ref.sha256 in new):
            c_tick, c_file = st.columns([1, 9], vertical_alignment="center")
            use = c_tick.checkbox("Dùng", value=True, key=f"use_{ref.sha256[:12]}", label_visibility="collapsed")
            c_file.html(file_chip(ref, ref.sha256 in new))
            c_file.caption(f"từ thư: {ref.subject}")
        doc = parsed(ref)
        if use and doc is not None:
            chosen.append((ref, doc))
    return chosen


def schedule_inbox(ws) -> None:
    """Trang Lập lịch: lịch thi / thời khoá biểu vừa xếp ở Hộp thư, chờ đọc và xác nhận."""
    _board.listen(["exam", "timetable"], key="listen_schedule")
    refs = [r for r in purpose.placed(ws, ("exam", "timetable")) if not r.done]
    if not refs:
        return
    new = arrivals(refs, "schedule")
    for ref in refs:
        with arrive_box(ref.sha256, ref.sha256 in new):
            title = (f"{'🆕 ' if ref.sha256 in new else ''}{purpose.PURPOSES[ref.purpose][0]} {ref.name}"
                     " · chờ bạn xác nhận")
            with st.expander(title):
                st.caption(f"Từ thư: {ref.subject}")
                if ref.purpose == "exam":
                    _exam(ws, ref)
                else:
                    _timetable(ws, ref)


# --------------------------------------------------------------------------- đọc lịch thi / TKB
def _gemini_rows(ws, a, k: str, read: Callable) -> None:
    """Nút đọc bằng Gemini (cần khóa). ``read(generate)`` trả các dòng."""
    key = _gemini.key_input(f"att_key_{k}", ws=ws)
    if st.button("Đọc bằng Gemini", key=f"gem_{k}", icon=":material/auto_awesome:", disabled=not key):
        from core.llm_client import get_client

        with st.spinner("Gemini đang đọc tệp…"):
            try:
                st.session_state[f"rows_{k}"] = read(gemini_generate(key, get_client().model))
            except (exam_mod.ExamReadError, TimetableImageError) as exc:
                st.error(str(exc), icon="⚠️")
                return
        st.rerun()


def _data_for_gemini(a) -> tuple[bytes, str]:
    path = Path(a.path)
    mime = TT_MIME.get(path.suffix.lower())
    if mime:
        return path.read_bytes(), mime
    return _text(a).encode("utf-8"), "text/plain"


def _exam(ws, a) -> None:
    k = a.sha256[:12]
    rows_key = f"rows_{k}"
    if rows_key not in st.session_state:  # bảng chữ: đọc ngay bằng luật, không cần AI
        st.session_state[rows_key] = exam_mod.parse_exam_text(_text(a), clock.today())
    rows = st.session_state[rows_key]
    if not rows:
        st.info("Chưa tự đọc được buổi thi nào trong tệp này (ảnh chụp hoặc bảng phức tạp). "
                "Dùng Gemini để đọc, hoặc tự điền vào bảng.", icon="🔍")
    if not rows or st.toggle("Đọc lại bằng Gemini", key=f"gem_on_{k}"):
        _gemini_rows(ws, a, k, lambda gen: exam_mod.read_exam_file(*_data_for_gemini(a), gen, clock.today()))
    st.caption("Kiểm tra từng buổi thi, sửa trực tiếp trong bảng. **Giờ ôn**: số giờ DP xếp để ôn trước buổi thi "
               "(0 = không xếp).")
    edited = st.data_editor(
        pd.DataFrame(rows or [{}], columns=list(exam_mod.FIELDS)), num_rows="dynamic", hide_index=True,
        width="stretch", key=f"exam_edit_{k}",
        column_config={c: (st.column_config.NumberColumn(n, min_value=0.0, max_value=60.0, step=0.5)
                           if c == "gio_on" else n) for c, n in EXAM_COLS.items()})
    data = [{c: ("" if pd.isna(v) else v) for c, v in r.items()} for r in edited.to_dict("records")]
    data = [r for r in data if any(str(v).strip() for c, v in r.items() if c != "gio_on")]
    found, errors = exam_mod.rows_to_exams(data, source=a.sha256[:16])
    for err in errors:
        st.warning(err)
    if st.button(f"💾 Xác nhận {len(found)} buổi thi vào lịch", key=f"save_exam_{k}", type="primary",
                 disabled=not found or bool(errors)):
        exam_mod.save_exams(ws, found)
        exam_mod.add_review_tasks(Repository(ws.db_path), found)
        purpose.mark_done(ws, st.session_state, a.sha256)
        st.session_state.pop("sched", None)
        st.session_state.pop(rows_key, None)
        st.toast(f"Đã thêm {len(found)} buổi thi vào lịch.", icon="🧪")
        st.rerun()


def _timetable(ws, a) -> None:
    k = a.sha256[:12]
    path = Path(a.path)
    if path.suffix.lower() == ".csv":
        data = path.read_bytes()
        sessions, errs = load_timetable_csv(io.BytesIO(data))
        for err in errs:
            st.warning(err)
        if st.button(f"💾 Xác nhận {len(sessions)} buổi làm thời khoá biểu của tôi", key=f"save_tt_{k}",
                     type="primary", disabled=not sessions or bool(errs)):
            ws.save_timetable(data)
            purpose.mark_done(ws, st.session_state, a.sha256)
            st.session_state.pop("sched", None)
            st.toast("Đã lưu thời khoá biểu.", icon="🗓️")
            st.rerun()
        return
    rows_key = f"rows_{k}"
    rows = st.session_state.get(rows_key)
    if rows is None:
        st.caption("Thời khoá biểu trong ảnh, PDF hay bảng Excel/Word được Gemini đọc thành bảng để bạn sửa.")
        _gemini_rows(ws, a, k, lambda gen: read_timetable_data(*_data_for_gemini(a), gen)[0])
        return
    if not rows:
        st.info("Không tìm thấy buổi học nào trong tệp này.", icon="🔍")
    edited = st.data_editor(pd.DataFrame(rows or [{}], columns=list(TT_FIELDS)), num_rows="dynamic",
                            hide_index=True, width="stretch", key=f"tt_edit_{k}", column_config=TT_COLS)
    data = [{c: ("" if pd.isna(v) else str(v)) for c, v in r.items()} for r in edited.to_dict("records")]
    csv_text = tt_to_csv([r for r in data if any(r.values())])
    sessions, errs = load_timetable_csv(io.StringIO(csv_text))
    for err in errs:
        st.warning(err)
    if st.button(f"💾 Xác nhận {len(sessions)} buổi làm thời khoá biểu của tôi", key=f"save_tt_{k}",
                 type="primary", disabled=not sessions or bool(errs)):
        ws.save_timetable(csv_text.encode("utf-8"))
        purpose.mark_done(ws, st.session_state, a.sha256)
        st.session_state.pop("sched", None)
        st.session_state.pop(rows_key, None)
        st.toast("Đã lưu thời khoá biểu.", icon="🗓️")
        st.rerun()
