"""Nhắc nhở: sinh từ lịch và xuất iCalendar (.ics) để nhập vào Google Calendar hoặc lịch điện thoại.

Lịch điện thoại tự báo theo VALARM trong file, nên app không cần chạy nền để gửi nhắc nhở.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from core.contracts import Reminder, ReminderChannel, StudyBlock, Task, schedulable

# --- sinh nhắc nhở ---

def make_reminders(blocks: list[StudyBlock], tasks: list[Task], before_block_min: int = 30,
                   before_deadline_h: int = 24,
                   channel: ReminderChannel = ReminderChannel.ICS) -> list[Reminder]:
    titles = {t.id: t.title for t in tasks}
    out = [Reminder(
        task_id=b.task_id, remind_at=b.start - timedelta(minutes=before_block_min), channel=channel,
        message=f"⏰ {b.start:%H:%M} học: {titles.get(b.task_id, b.task_id)} "
                f"({b.hours:g} giờ, đến {b.end:%H:%M})") for b in blocks]
    for t in schedulable(tasks):
        out.append(Reminder(
            task_id=t.id, remind_at=t.deadline - timedelta(hours=before_deadline_h), channel=channel,
            message=f"📌 Hạn nộp {t.title} ({t.course}): {t.deadline:%H:%M %d/%m}"))
    return sorted(out, key=lambda r: r.remind_at)


# --- iCalendar (RFC 5545) ---

def _escape(text: str) -> str:
    return (text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\n", "\\n"))


def _fold(line: str) -> str:
    """Gập dòng dài hơn 75 byte (UTF-8), không cắt giữa ký tự."""
    parts, cur, limit = [], b"", 75
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > limit:
            parts.append(cur.decode("utf-8"))
            cur, limit = b"", 74  # dòng tiếp theo bắt đầu bằng một dấu cách
        cur += b
    parts.append(cur.decode("utf-8"))
    return "\r\n ".join(parts)


def _dt(d: datetime) -> str:
    return d.strftime("%Y%m%dT%H%M%S")  # giờ "floating" = giờ địa phương của thiết bị


def _event(uid, start, end, summary, description, alarm_minutes, stamp) -> list[str]:
    return [
        "BEGIN:VEVENT", f"UID:{uid}", f"DTSTAMP:{stamp}", f"DTSTART:{_dt(start)}",
        f"DTEND:{_dt(end)}", f"SUMMARY:{_escape(summary)}", f"DESCRIPTION:{_escape(description)}",
        "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{_escape(summary)}",
        f"TRIGGER:-PT{alarm_minutes}M", "END:VALARM", "END:VEVENT",
    ]


def to_ics(blocks: list[StudyBlock], tasks: list[Task], before_block_min: int = 30,
           before_deadline_h: int = 24, now: datetime | None = None) -> str:
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")  # đuôi Z: giờ UTC
    by_id = {t.id: t for t in tasks}
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//ai-study-assistant//vi",
             "CALSCALE:GREGORIAN", "X-WR-CALNAME:Lịch học (Trợ lý AI)"]
    for b in blocks:
        t = by_id.get(b.task_id)
        title = t.title if t else b.task_id
        desc = f"Môn: {t.course}\nHạn nộp: {t.deadline:%H:%M %d/%m/%Y}" if t else ""
        lines += _event(f"{b.task_id}-{_dt(b.start)}@ai-study-assistant", b.start, b.end,
                        f"📚 {title}", desc, before_block_min, stamp)
    for t in schedulable(tasks):
        lines += _event(f"{t.id}-deadline@ai-study-assistant", t.deadline,
                        t.deadline + timedelta(minutes=1), f"📌 Hạn nộp: {t.title}",
                        f"Môn: {t.course}\nNguồn: {t.source}", before_deadline_h * 60, stamp)
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold(line) for line in lines) + "\r\n"
