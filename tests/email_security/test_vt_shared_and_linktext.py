"""Test cho: (1) client VT dùng chung + không ngủ quá lâu (C1/A6); (2) LINK_TEXT_MISMATCH không báo nhầm."""

from __future__ import annotations

from email.message import EmailMessage

import pytest

from core.contracts import SafetyStatus
from modules.email_security import pipeline
from modules.email_security.config import Settings
from modules.email_security.pipeline import process_email
from modules.email_security.virustotal import RateLimiter, RateLimitSkipped, VirusTotalClient


def _mail(plain: str, html: str | None = None) -> bytes:
    m = EmailMessage()
    m["From"] = "a@gmail.com"
    m["To"] = "b@gmail.com"
    m["Subject"] = "Tài liệu"
    m["Message-ID"] = "<lt@x>"
    m["Date"] = "Mon, 1 Jan 2024 10:00:00 +0000"
    m.set_content(plain)
    if html:
        m.add_alternative(html, subtype="html")
    return m.as_bytes()


def _cfg(tmp_path) -> Settings:
    return Settings(virustotal_api_key="", llm_provider="fake", attachments_dir=str(tmp_path))


# ---------------- LINK_TEXT_MISMATCH ----------------


@pytest.mark.parametrize(
    "text,href",
    [
        ("BTL2.pdf", "https://drive.google.com/file/d/1/view"),
        ("slide.pptx", "https://drive.google.com/file/d/2/view"),
        ("portal.hust.edu.vn", "https://hust.edu.vn/x"),
    ],
)
def test_legit_link_text_not_flagged(tmp_path, text, href):
    p = process_email(_mail("xem", f'<a href="{href}">{text}</a>'), settings=_cfg(tmp_path))
    assert all(r.code != "LINK_TEXT_MISMATCH" for f in p.url_findings for r in f.reasons)


@pytest.mark.parametrize(
    "text,href",
    [
        ("https://hust.edu.vn/portal", "http://evil.top/x"),
        ("hust.edu.vn", "http://evil.top/x"),
        ("www.hust.edu.vn", "https://click.mailchimp.com/t?u=1"),
    ],
)
def test_real_mismatch_still_flagged(tmp_path, text, href):
    p = process_email(_mail("xem", f'<a href="{href}">{text}</a>'), settings=_cfg(tmp_path))
    assert p.email.safety is not SafetyStatus.SAFE
    assert any(r.code == "LINK_TEXT_MISMATCH" for f in p.url_findings for r in f.reasons)


# ---------------- VT dùng chung, không treo ----------------


def test_rate_limiter_skips_instead_of_sleeping(monkeypatch):
    slept = []
    monkeypatch.setattr("modules.email_security.virustotal.time.sleep", slept.append)
    rl = RateLimiter(max_requests=2, period_seconds=60)
    rl.acquire(max_wait=3)
    rl.acquire(max_wait=3)
    with pytest.raises(RateLimitSkipped):
        rl.acquire(max_wait=3)
    assert slept == []


def test_client_returns_rate_limited_without_network(monkeypatch, tmp_path):
    from modules.email_security.virustotal import VirusTotalCache

    def boom(*a, **k):
        raise AssertionError("không được gọi mạng khi hết hạn mức")

    monkeypatch.setattr("modules.email_security.virustotal.urllib.request.urlopen", boom)
    client = VirusTotalClient(api_key="k", cache=VirusTotalCache(db_path=":memory:"))
    client.max_wait = 0.0
    client.rate_limiter = RateLimiter(max_requests=1, period_seconds=60)
    client.rate_limiter.acquire()  # dùng hết lượt
    rep = client.lookup_file("a" * 64)
    assert rep.error == "rate_limited"


def test_process_email_reuses_one_vt_client(monkeypatch, tmp_path):
    created = []

    class _Fake:
        def __init__(self, api_key=""):
            created.append(self)

    monkeypatch.setattr(pipeline, "VirusTotalClient", _Fake)
    pipeline._VT_CLIENTS.clear()
    cfg = Settings(virustotal_api_key="k", llm_provider="fake", attachments_dir=str(tmp_path))
    monkeypatch.setattr(pipeline, "verify_url_with_vt", lambda *a, **k: None)
    monkeypatch.setattr(pipeline, "verify_attachment_with_vt", lambda *a, **k: None)
    for _ in range(3):
        process_email(_mail("xem https://news.example.org/a"), settings=cfg)
    assert len(created) == 1
    pipeline._VT_CLIENTS.clear()