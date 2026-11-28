"""Luồng xử lý email thật cho Module D, với cổng chặn fail-closed."""

from __future__ import annotations

import hashlib
import logging
import os
import re
from datetime import timezone
from pathlib import Path
from urllib.parse import urlparse

from core.contracts import ClassifiedEmail, EmailLabel, SafeAttachment, SafetyStatus

from .attachment_scanner import scan_attachment
from .classifier import BaselineClassifier, LLMZeroShotClassifier
from .config import Settings, get_settings
from .models import AttachmentFinding, ParsedEmail, ProcessedEmail, Reason, UrlFinding
from .parser import SavedAttachment, parse_eml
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
        for finding in findings:
            if finding.status is SafetyStatus.SUSPICIOUS:
                old_status = finding.status
                verify_url_with_vt(finding, client=vt)
                # Ngưỡng cấu hình VT, đồng thời không để verdict sạch xóa heuristic.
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
    sender = scan_url(parsed.sender) if "://" in parsed.sender else None
    if sender:
        sender_reasons.extend(sender.reasons)
    if parsed.reply_to and parsed.sender:
        from_domain = parsed.sender.rsplit("@", 1)[-1].lower().strip(" >")
        reply_domain = parsed.reply_to.rsplit("@", 1)[-1].lower().strip(" >")
        if from_domain and reply_domain and from_domain != reply_domain:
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
    saved: list[SavedAttachment],
    settings: Settings,
    vt: VirusTotalClient | None,
) -> list[AttachmentFinding]:
    # Ghép tệp đã lưu với từng đính kèm theo SHA-256 (plan B4), KHÔNG theo tên file:
    # tên có thể trùng, hoặc bị làm sạch/cắt khi lưu nên không còn khớp tên gốc.
    pool = list(saved)
    results: list[AttachmentFinding] = []
    for item in parsed.raw_attachments:
        filename = str(item.get("filename") or "attachment")
        content = item.get("content") or b""
        saved_item = None
        if content:
            sha = hashlib.sha256(content).hexdigest()
            for idx, candidate in enumerate(pool):
                if candidate.sha256 == sha:
                    saved_item = pool.pop(idx)
                    break
        path = saved_item.path if saved_item else ""
        if item.get("oversized"):
            results.append(
                AttachmentFinding(
                    filename,
                    path,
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
            path,
            parsed.message_id,
            max_bytes=settings.attach_max_bytes,
        )
        finding = result.to_finding()
        finding.size = len(content)
        if vt and finding.status is SafetyStatus.SUSPICIOUS:
            old_status = finding.status
            verify_attachment_with_vt(finding, client=vt, email_id=parsed.message_id)
            rep = finding.reputation
            vt_status = SafetyStatus.SAFE
            if rep and rep.malicious >= settings.vt_malicious_threshold:
                vt_status = SafetyStatus.MALICIOUS
            elif rep and (
                rep.malicious > 0 or rep.suspicious >= settings.vt_suspicious_threshold
            ):
                vt_status = SafetyStatus.SUSPICIOUS
            finding.status = max_status(old_status, vt_status)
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

    parsed, saved = parse_eml(
        raw_bytes,
        attachments_dir=cfg.attachments_dir,
        max_attach_bytes=cfg.attach_max_bytes,
        save_attachments=bool(raw_bytes),
    )
    vt = (
        VirusTotalClient(api_key=cfg.virustotal_api_key) if cfg.has_virustotal else None
    )
    url_findings, sender_reasons = _scan_urls(parsed, cfg, vt)
    attachment_findings = _scan_attachments(parsed, saved, cfg, vt)
    pre_statuses = [f.status for f in url_findings] + [
        f.status for f in attachment_findings
    ]
    # Email rỗng/hỏng → fail-closed (A5): ghi lý do và coi là SUSPICIOUS
    sender_reasons.extend(parsed.warnings)
    if sender_reasons:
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
    classified = ClassifiedEmail(
        id=parsed.message_id,
        sender=parsed.sender,
        subject=parsed.subject,
        body=parsed.body_text,
        received_at=received_at,
        label=label,
        safety=safety,
        summary=summary,
        attachments=[a.path for a in saved if a.path],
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
