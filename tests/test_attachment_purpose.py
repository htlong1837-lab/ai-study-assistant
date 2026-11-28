from types import SimpleNamespace

import pytest

from core import workspace
from core.contracts import SafetyStatus
from modules.email_security import purpose
from modules.email_security.handoff import verified_document_batches
from modules.extraction.intake import intake_from_d


@pytest.mark.parametrize("name,text,expect", [
    ("Lich_thi_HK1.xlsx", "", "exam"),
    ("TKB_K66.png", "", "timetable"),
    ("de_bai_BTL2.pdf", "", "assignment"),
    ("slide_chuong3.pptx", "", "material"),
    ("thong_bao.pdf", "Thông báo lịch thi cuối kỳ", "exam"),
    ("anh.jpg", "", "material"),
])
def test_suggest(name, text, expect):
    assert purpose.suggest(name, text) == expect


def _file(tmp_path, name):
    path = tmp_path / name
    path.write_bytes(b"x")
    return str(path)


def test_place_move_back_and_done(tmp_path):
    ws = workspace.for_user("sv@gmail.com", base=tmp_path)
    state = {}
    a, b, c = "a" * 64, "b" * 64, "c" * 64
    purpose.place(ws, state, a, "assignment", path=_file(tmp_path, "de.pdf"), name="de.pdf", subject="[AI] BTL")
    purpose.place(ws, state, b, "material", path=_file(tmp_path, "slide.pptx"), name="slide.pptx")
    purpose.place(ws, state, c, "exam", path=_file(tmp_path, "thi.xlsx"), name="thi.xlsx")
    assert [r.name for r in purpose.placed(ws, ("assignment", "material"))] == ["slide.pptx", "de.pdf"]
    assert purpose.allows(state, a, "extraction") and purpose.allows(state, a, "qa")
    assert not purpose.allows(state, b, "extraction") and purpose.allows(state, b, "qa")
    assert not purpose.allows(state, c, "qa")
    purpose.mark_done(ws, state, c)
    assert purpose.placed(ws, ("exam",))[0].done
    purpose.place(ws, state, c, "timetable", path=_file(tmp_path, "thi.xlsx"), name="thi.xlsx")  # xếp lại
    assert not purpose.placed(ws, ("timetable",))[0].done and not purpose.placed(ws, ("exam",))
    purpose.unplace(ws, state, a)  # kéo về Gmail
    assert not purpose.allows(state, a, "qa")
    fresh = {}
    purpose.sync(ws, fresh)  # phiên mới (hoặc tab khác) đọc lại từ tài khoản
    assert fresh == state
    assert purpose.allows({}, "d" * 64, "qa")  # phiên chưa mở Hộp thư: giữ cách cũ


def test_board_moves_forward_safe_mail_only(tmp_path, monkeypatch):
    import streamlit as st

    from views import _attachments

    monkeypatch.setattr(st, "session_state", {}, raising=False)
    ws = workspace.for_user("sv@gmail.com", base=tmp_path)
    state = {}

    def item(sha, safety, approved=False):
        att = SimpleNamespace(sha256=sha, path=_file(tmp_path, f"{sha[:16]}_tep.pdf"))
        email = SimpleNamespace(id=f"e-{sha[0]}", subject="[CSDL] Đồ án", safety=safety)
        return att, SimpleNamespace(email=email, user_approved=approved, safe_attachments=[att])

    safe, sus = item("a" * 64, SafetyStatus.SAFE), item("b" * 64, SafetyStatus.SUSPICIOUS)
    index = {safe[0].sha256: safe, sus[0].sha256: sus}
    forwarded = []
    touched = _attachments.apply_moves(ws, state, index, [
        {"sha": "a" * 64, "folder": "assignment"}, {"sha": "b" * 64, "folder": "material"},
        {"sha": "z" * 64, "folder": "material"}], forwarded.append)
    assert touched == {"assignment"} and forwarded == [safe[1]]  # thư đáng ngờ chưa xác nhận: không xếp
    ref = purpose.placed(ws)[0]
    assert ref.name == "tep.pdf" and ref.email_id == "e-a" and ref.subject == "[CSDL] Đồ án"
    _attachments.apply_moves(ws, state, index, [{"sha": "a" * 64, "folder": "inbox"}], forwarded.append)
    assert purpose.placed(ws) == []


class _Att:
    def __init__(self, sha):
        self.sha256, self.email_id = sha, "e1"


class _Doc:
    def __init__(self, i):
        self.doc_id = i


def test_only_sorted_files_reach_extraction_and_qa():
    a, b = "a" * 64, "b" * 64
    state = {"safe_attachments": {a: _Att(a), b: _Att(b)}, "verified_documents": {a: _Doc("da"), b: _Doc("db")},
             purpose.STATE_KEY: {a: "assignment", b: "material"}}
    intake = intake_from_d(state, list, list)
    assert [d.doc_id for d in intake.documents] == ["da"]
    assert [d.doc_id for _, d in verified_document_batches(state)] == ["da", "db"]


def test_dropped_file_goes_through_d_scanner(tmp_path):
    from views import _attachments

    ws = workspace.for_user("sv@gmail.com", base=tmp_path)
    state = {}
    status, sha = _attachments.add_upload(ws, state, "slide.txt", "Chương 1: giới thiệu".encode())
    assert status == "ok"
    ref = purpose.placed(ws, ("material",))[0]
    assert ref.sha256 == sha and ref.name == "slide.txt" and purpose.allows(state, sha, "qa")
    status, msg = _attachments.add_upload(ws, state, "baitap.pdf.exe", b"MZ\x90\x00")
    assert status in {"blocked", "unsupported"} and "baitap.pdf.exe" in msg
    status, msg = _attachments.add_upload(ws, state, "de.pdf", b"MZ\x90\x00 not a pdf")  # giả dạng PDF
    assert status == "blocked"
    assert len(purpose.placed(ws)) == 1  # tệp bị chặn không được lưu
