"""Luồng xử lý email thật cho Module D, với cổng chặn fail-closed."""

from __future__ import annotations

import logging
import os
import re
from datetime import timezone
from email.utils import parseaddr
from pathlib import Path
from urllib.parse import urlparse

from core.contracts import ClassifiedEmail, EmailLabel, SafeAttachment, SafetyStatus

from .attachment_scanner import scan_attachment
from .classifier import BaselineClassifier, LLMZeroShotClassifier
from .config import Settings, get_settings
from .models import AttachmentFinding, ParsedEmail, ProcessedEmail, Reason, UrlFinding
from .parser import _slug_for_dir, parse_eml, save_attachment
from .redact import redact_pii
from .safety import aggregate_safety, can_forward_email, max_status
from .summarizer import summarize_email
from .url_scanner import scan_url, scan_urls
from .urls import defang_url, normalize_url
from .virustotal import VirusTotalClient, verify_attachment_with_vt, verify_url_with_vt

logger = logging.getLogger(__name__)
_CLASSIFIER: BaselineClassifier | None = None


def _get_baseline() -> BaselineClassifier:
    global _CLASSIFIER
    if _CLASSIFIER is None:
        data_path = Path("data/emails_labeled.jsonl")
        model_path = Path("data/models/email_classifier.joblib")
        _CLASSIFIER = BaselineClassifier.load_or_train(model_path, data_path)
    return _CLASSIFIER


# Một client VT dùng chung cho cả tiến trình: chung bộ giới hạn 4 request/phút và một kết nối
# cache SQLite (trước đây mỗi thư tạo client mới → không giới hạn được giữa các thư, rò kết nối).
_VT_MAX_WAIT_SECONDS = 3.0  # quá số giây này thì bỏ lượt tra, không ngủ trong luồng giao diện
_VT_CLIENTS: dict[tuple[int, str], object] = {}


def _get_vt(api_key: str):
    factory = VirusTotalClient
    key = (id(factory), api_key)
    client = _VT_CLIENTS.get(key)
    if client is None:
        client = factory(api_key=api_key)
        try:
            client.max_wait = _VT_MAX_WAIT_SECONDS
        except Exception:  # noqa: BLE001 — client giả trong test có thể không cho gán
            pass
        _VT_CLIENTS[key] = client
    return client


def _classify(
    parsed: ParsedEmail, *, allow_llm: bool, settings: Settings
) -> tuple[EmailLabel, float, str]:
    """Dùng TF-IDF mặc định; chỉ chuyển sang zero-shot khi được cấu hình."""
    text = f"{parsed.subject}\n{parsed.body_text}".strip()
    mode = os.getenv("EMAIL_CLASSIFIER", "tfidf").strip().lower()
    if mode in {"llm", "zero-shot", "zeroshot"} and allow_llm:
        label, confidence = LLMZeroShotClassifier().predict(redact_pii(text))
        if confidence > 0.0 or label is not EmailLabel.OTHER:
            return label, confidence, "llm"
        try:
            label, confidence = _get_baseline().predict(text)
            return label, confidence, "fallback"
        except Exception:
            return EmailLabel.OTHER, 0.0, "fallback"
    try:
        label, confidence = _get_baseline().predict(text)
        return label, confidence, "tfidf"
    except Exception as exc:  # dataset/model lỗi vẫn trả contract hợp lệ
        logger.warning("TF-IDF classifier unavailable; using OTHER: %s", exc)
        return EmailLabel.OTHER, 0.0, "fallback"


# Chữ hiển thị trông như một URL/domain (vd "https://hust.edu.vn/login", "portal.hust.edu.vn")
_LINK_TEXT_URL_RE = re.compile(
    r"^(?:https?://)?(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,}(?::\d+)?(?:[/?#]\S*)?$",
    re.IGNORECASE,
)

# Địa chỉ email nằm trong display-name, vd: "phongdaotao@uni.edu.vn" <x@evil.top>
_EMAIL_IN_TEXT_RE = re.compile(
    r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}",
    re.IGNORECASE,
)


# Chữ hiển thị chỉ là tên tệp (BTL2.pdf, slide.pptx) chứ không phải tên miền → không so với href.
_FILE_EXT_TLDS = frozenset(
    {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "txt", "csv", "zip", "rar", "7z",
     "png", "jpg", "jpeg", "gif", "webp", "mp4", "mp3", "md", "json", "py", "js", "html", "htm"}
)


def _host_of(url: str) -> str:
    raw = url.strip()
    if not re.match(r"^[a-z][a-z0-9+.-]*://", raw, re.IGNORECASE):
        raw = "//" + raw
    try:
        host = (urlparse(raw).hostname or "").lower()
    except ValueError:
        return ""
    return host[4:] if host.startswith("www.") else host


def _apply_link_text_mismatch(
    parsed: ParsedEmail, findings: list[UrlFinding]
) -> list[UrlFinding]:
    """Chữ hiển thị là một URL/domain khác với href thật → SUSPICIOUS (plan A1)."""
    by_url = {f.url: f for f in findings}
    for text, href in parsed.html_links:
        text = (text or "").strip()
        if not text or not _LINK_TEXT_URL_RE.match(text):
            continue
        norm_href = normalize_url(href)
        if not norm_href:
            continue
        shown, real = _host_of(text), _host_of(norm_href)
        if not shown or not real or shown == real:
            continue
        has_scheme_or_www = bool(re.match(r"^(?:https?://|www\.)", text, re.IGNORECASE))
        if shown.rsplit(".", 1)[-1] in _FILE_EXT_TLDS and not has_scheme_or_www:
            continue  # "BTL2.pdf" là tên tệp
        if real.endswith("." + shown) or shown.endswith("." + real):
            continue  # cùng miền (portal.hust.edu.vn ↔ hust.edu.vn)
        reason = Reason(
            "LINK_TEXT_MISMATCH",
            f"Liên kết hiển thị '{shown}' nhưng thực sự dẫn tới '{real}'.",
        )
        finding = by_url.get(norm_href)
        if finding is None:
            finding = UrlFinding(
                url=norm_href,
                defanged=defang_url(norm_href),
                status=SafetyStatus.SUSPICIOUS,
                reasons=[reason],
            )
            findings.append(finding)
            by_url[norm_href] = finding
        elif not any(r.code == "LINK_TEXT_MISMATCH" for r in finding.reasons):
            finding.reasons.append(reason)
            finding.status = max_status(finding.status, SafetyStatus.SUSPICIOUS)
    return findings


def _scan_urls(parsed: ParsedEmail, settings: Settings, vt: VirusTotalClient | None):
    normalized = list(
        dict.fromkeys(u for raw in parsed.urls if (u := normalize_url(raw)))
    )
    # Whitelist người dùng khai báo được GỘP với danh sách cứng (F1), không thay thế.
    findings = scan_urls(normalized, settings.domain_whitelist)
    findings = _apply_link_text_mismatch(parsed, findings)
    if vt:
        vt_lookups = 0
        for finding in findings:
            is_untrusted = finding.status is SafetyStatus.SUSPICIOUS or any(
                r.code == "NOT_WHITELISTED" for r in finding.reasons
            )
            if not is_untrusted or finding.status is SafetyStatus.MALICIOUS:
                continue
            if vt_lookups >= 4:
                break
            vt_lookups += 1
            old_status = finding.status
            verify_url_with_vt(finding, client=vt, force_vt=True)
            rep = finding.reputation
            vt_status = SafetyStatus.SAFE
            if rep and rep.malicious >= settings.vt_malicious_threshold:
                vt_status = SafetyStatus.MALICIOUS
            elif rep and (
                rep.malicious > 0
                or rep.suspicious >= settings.vt_suspicious_threshold
            ):
                vt_status = SafetyStatus.SUSPICIOUS
            finding.status = max_status(old_status, vt_status)

    sender_reasons: list[Reason] = []
    raw_sender = (parsed.sender or "").strip()
    display_name, real_addr = parseaddr(raw_sender)
    if not real_addr and "<" in raw_sender and ">" in raw_sender:
        m = re.match(r"^(.*)<([^<>]+)>", raw_sender)
        if m:
            display_name = m.group(1).strip().strip('"')
            real_addr = m.group(2).strip()
    real_addr = real_addr.strip().lower()
    from_domain = real_addr.rsplit("@", 1)[-1] if "@" in real_addr else ""

    # quét domain người gửi theo cùng luật lookalike/punycode như URL
    if from_domain and "." in from_domain:
        sender_finding = scan_url(f"https://{from_domain}", settings.domain_whitelist)
        if sender_finding.status is not SafetyStatus.SAFE:
            for r in sender_finding.reasons:
                if r.code == "NOT_WHITELISTED":
                    continue
                code = (
                    "SENDER_DOMAIN_SPOOFING"
                    if sender_finding.status is SafetyStatus.MALICIOUS
                    else r.code
                )
                sender_reasons.append(Reason(code, f"Người gửi: {r.message}"))

    # A8: kiểm tra display-name giả mạo địa chỉ email khác
    if display_name and real_addr:
        for fake_addr in _EMAIL_IN_TEXT_RE.findall(display_name):
            if fake_addr.lower() != real_addr:
                sender_reasons.append(
                    Reason(
                        "DISPLAY_NAME_SPOOF",
                        f"Tên hiển thị chứa địa chỉ '{fake_addr}' khác với người gửi thật '{real_addr}'.",
                    )
                )
                break

    if parsed.reply_to and from_domain:
        _, reply_addr = parseaddr(parsed.reply_to)
        reply_domain = (
            reply_addr.strip().lower().rsplit("@", 1)[-1]
            if "@" in reply_addr
            else ""
        )
        if reply_domain and from_domain != reply_domain:
            sender_reasons.append(
                Reason("REPLY_TO_MISMATCH", "Reply-To khác tên miền người gửi.")
            )
    auth = (parsed.auth_results or "").lower()
    if any(signal in auth for signal in ("spf=fail", "dkim=fail", "dmarc=fail")):
        sender_reasons.append(
            Reason(
                "AUTHENTICATION_FAILED", "Email không vượt qua kiểm tra SPF/DKIM/DMARC."
            )
        )
    return findings, sender_reasons


def _scan_attachments(
    parsed: ParsedEmail,
    settings: Settings,
    vt: VirusTotalClient | None,
    *,
    save_files: bool = True,
) -> list[AttachmentFinding]:
    """Quét tệp đính kèm trước khi ghi đĩa (plan D2): tệp MALICIOUS không bao giờ lưu xuống đĩa."""
    results: list[AttachmentFinding] = []
    email_slug = _slug_for_dir(parsed.message_id)

    for item in parsed.raw_attachments:
        filename = str(item.get("filename") or "attachment")
        content = item.get("content") or b""
        if item.get("oversized"):
            results.append(
                AttachmentFinding(
                    filename,
                    "",
                    "",
                    0,
                    SafetyStatus.SUSPICIOUS,
                    [
                        Reason(
                            "SIZE_EXCEEDED",
                            "Tệp vượt giới hạn kích thước nên chưa quét đầy đủ.",
                        )
                    ],
                )
            )
            continue

        result = scan_attachment(
            content,
            filename,
            "",
            parsed.message_id,
            max_bytes=settings.attach_max_bytes,
        )
        finding = result.to_finding()
        finding.size = len(content)

        # A6: tra VT cho mọi tệp chưa MALICIOUS (kể cả SAFE)
        if vt and finding.status is not SafetyStatus.MALICIOUS and finding.sha256:
            old_status = finding.status
            verify_attachment_with_vt(
                finding, client=vt, email_id=parsed.message_id, force_vt=True
            )
            rep = finding.reputation
            vt_status = SafetyStatus.SAFE
            if rep and rep.malicious >= settings.vt_malicious_threshold:
                vt_status = SafetyStatus.MALICIOUS
            elif rep and (
                rep.malicious > 0 or rep.suspicious >= settings.vt_suspicious_threshold
            ):
                vt_status = SafetyStatus.SUSPICIOUS
            finding.status = max_status(old_status, vt_status)

        # D2: chỉ ghi đĩa khi tệp KHÔNG phải MALICIOUS
        if save_files and content and finding.status is not SafetyStatus.MALICIOUS:
            saved_item = save_attachment(
                filename, content, email_slug, settings.attachments_dir
            )
            finding.path = saved_item.path
        else:
            finding.path = ""

        results.append(finding)
    return results


def process_email(
    raw: bytes | Path, *, settings: Settings | None = None
) -> ProcessedEmail:
    """Parse, quét, phân loại và dựng kết quả chỉ chuyển tiếp khi qua cổng."""
    cfg = settings or get_settings()
    try:
        raw_bytes = raw.read_bytes() if isinstance(raw, Path) else raw
    except OSError as exc:
        logger.error("Không đọc được file .eml '%s': %s", raw, exc)
        raw_bytes = b""

    # không lưu tệp đính kèm khi parse; chỉ lưu sau khi quét xong và không MALICIOUS.
    parsed, _ = parse_eml(
        raw_bytes,
        attachments_dir=cfg.attachments_dir,
        max_attach_bytes=cfg.attach_max_bytes,
        save_attachments=False,
    )
    vt = _get_vt(cfg.virustotal_api_key) if cfg.has_virustotal else None
    url_findings, sender_reasons = _scan_urls(parsed, cfg, vt)
    attachment_findings = _scan_attachments(
        parsed, cfg, vt, save_files=bool(raw_bytes)
    )
    pre_statuses = [f.status for f in url_findings] + [
        f.status for f in attachment_findings
    ]
    # Email rỗng/hỏng → fail-closed (A5): ghi lý do và coi là SUSPICIOUS
    sender_reasons.extend(parsed.warnings)
    if any(r.code == "SENDER_DOMAIN_SPOOFING" for r in sender_reasons):
        pre_statuses.append(SafetyStatus.MALICIOUS)
    elif sender_reasons:
        pre_statuses.append(SafetyStatus.SUSPICIOUS)
    safety_pre = aggregate_safety(*pre_statuses)

    label, confidence, method = _classify(
        parsed, allow_llm=safety_pre is not SafetyStatus.MALICIOUS, settings=cfg
    )
    # Nhãn phishing chỉ nâng safety khi đủ tin cậy (B2); dưới ngưỡng vẫn lưu nhãn + confidence.
    phishing_flag = (
        label is EmailLabel.PHISHING
        and confidence >= cfg.phishing_confidence_threshold
    )
    safety = aggregate_safety(*pre_statuses, label_is_phishing=phishing_flag)

    summary = None
    if safety is SafetyStatus.SAFE and label in {
        EmailLabel.ASSIGNMENT,
        EmailLabel.ANNOUNCEMENT,
        EmailLabel.SCHEDULE,
    }:
        summary = summarize_email(
            parsed.subject,
            parsed.body_text,
            label,
            safety,
        )

    received_at = parsed.received_at
    if received_at.tzinfo is None:
        received_at = received_at.replace(tzinfo=timezone.utc)

    # loại đường dẫn tệp không an toàn khỏi ClassifiedEmail.attachments
    safe_attachment_paths = (
        [
            f.path
            for f in attachment_findings
            if f.status is SafetyStatus.SAFE and f.path
        ]
        if safety is not SafetyStatus.MALICIOUS
        else []
    )
    classified = ClassifiedEmail(
        id=parsed.message_id,
        sender=parsed.sender,
        subject=parsed.subject,
        body=parsed.body_text,
        received_at=received_at,
        label=label,
        safety=safety,
        summary=summary,
        attachments=safe_attachment_paths,
        label_confidence=confidence,
    )
    safe_attachments = []
    if safety is not SafetyStatus.MALICIOUS:
        for finding in attachment_findings:
            if finding.status is SafetyStatus.SAFE and finding.path and finding.sha256:
                try:
                    safe_attachments.append(
                        SafeAttachment(finding.path, finding.sha256, parsed.message_id)
                    )
                except ValueError as exc:
                    logger.error(
                        "Không thể tạo SafeAttachment cho %s: %s", finding.filename, exc
                    )
    return ProcessedEmail(
        email=classified,
        safe_attachments=safe_attachments,
        url_findings=url_findings,
        attachment_findings=attachment_findings,
        sender_reasons=sender_reasons,
        classifier_method=method,
        can_forward=can_forward_email(classified),
        user_approved=False,
    )


def approve_suspicious(processed: ProcessedEmail) -> ProcessedEmail:
    """Duyệt email nghi ngờ; MALICIOUS tuyệt đối không thể được duyệt."""
    if processed.email.safety is SafetyStatus.MALICIOUS:
        return processed
    extra = []
    existing = {attachment.path for attachment in processed.safe_attachments}
    for finding in processed.attachment_findings:
        if (
            finding.status is SafetyStatus.SUSPICIOUS
            and finding.path
            and finding.sha256
            and finding.path not in existing
        ):
            extra.append(
                SafeAttachment(finding.path, finding.sha256, processed.email.id)
            )
    return ProcessedEmail(
        email=processed.email,
        safe_attachments=processed.safe_attachments + extra,
        url_findings=processed.url_findings,
        attachment_findings=processed.attachment_findings,
        sender_reasons=processed.sender_reasons,
        classifier_method=processed.classifier_method,
        can_forward=can_forward_email(processed.email, user_approved=True),
        user_approved=True,
    )


def process_many(
    raws: list[bytes | Path], *, settings: Settings | None = None
) -> list[ProcessedEmail]:
    cfg = settings or get_settings()
    results = []
    for raw in raws:
        try:
            results.append(process_email(raw, settings=cfg))
        except Exception as exc:  # noqa: BLE001
            logger.error("Lỗi xử lý email: %s", exc)
    return results