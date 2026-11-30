"""Lịch người dùng tự sửa: khối học đã kéo, đổi, thêm, xoá và việc riêng (chặn giờ một lần).

Bộ xếp lịch chỉ đề xuất. Khi người dùng sửa một ô trên lịch tuần, cả danh sách khối học được lưu lại
và từ đó trang dùng bản này thay cho kết quả tự xếp, cho tới khi người dùng bấm "Xếp lại tự động".
Việc riêng (đi làm thêm, họp nhóm...) chặn giờ như buổi thi, nên lần xếp lại sau cũng tránh giờ đó.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from core.contracts import StudyBlock, Task, TaskStatus

STATE = "plan"
MIN_DAYS, MAX_DAYS = 7, 35


@dataclass(frozen=True)
class PersonalEvent:
    """Một việc riêng vào đúng một ngày: chặn giờ trên lịch như buổi thi."""
    title: str
    start: datetime
    end: datetime
    is_event = True
    room = ""

    @property
    def course(self) -> str:  # để chỗ nào đọc ``.course`` như buổi học (vd báo trùng giờ) vẫn chạy
        return self.title

    def on(self, day: date) -> tuple[datetime, datetime] | None:
        return (self.start, self.end) if self.start.date() == day else None


def _dt(value) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def load(state: dict | None) -> tuple[list[StudyBlock] | None, list[PersonalEvent]]:
    """(khối học đã sửa hoặc ``None`` nếu chưa sửa, việc riêng) từ trạng thái đã lưu."""
    state = state if isinstance(state, dict) else {}
    blocks = None
    if isinstance(state.get("blocks"), list):
        blocks = []
        for b in state["blocks"]:
            s, e = _dt(b.get("start")), _dt(b.get("end"))
            if b.get("task_id") and s and e and e > s:
                blocks.append(StudyBlock(str(b["task_id"]), s, e))
    events = []
    for ev in state.get("events") or []:
        s, e = _dt(ev.get("start")), _dt(ev.get("end"))
        if s and e and e > s:
            events.append(PersonalEvent(str(ev.get("title") or "Việc riêng")[:80], s, e))
    return blocks, events


def dump(blocks: list[StudyBlock] | None, events: list[PersonalEvent]) -> dict:
    out: dict = {"events": [{"title": e.title, "start": e.start.isoformat(timespec="minutes"),
                             "end": e.end.isoformat(timespec="minutes")} for e in events]}
    if blocks is not None:
        out["blocks"] = [{"task_id": b.task_id, "start": b.start.isoformat(timespec="minutes"),
                          "end": b.end.isoformat(timespec="minutes")} for b in blocks]
    return out


def from_component(value: dict, task_ids: set[str]) -> tuple[list[StudyBlock], list[PersonalEvent]]:
    """Đọc lịch trả về từ bảng lịch tuần; bỏ khối của nhiệm vụ không còn và ô sai giờ."""
    blocks = [b for b in load({"blocks": value.get("blocks") or []})[0] or [] if b.task_id in task_ids]
    _, events = load({"events": value.get("events") or []})
    return sorted(blocks, key=lambda b: b.start), sorted(events, key=lambda e: e.start)


def horizon_days(tasks: list[Task], today: date) -> int:
    """Số ngày cần xếp: từ hôm nay tới hạn nộp xa nhất còn tới, trong khoảng 7–35 ngày."""
    ends = [t.deadline.date() for t in tasks if t.status is TaskStatus.CONFIRMED and t.deadline.date() >= today]
    need = (max(ends) - today).days + 1 if ends else MIN_DAYS
    return max(MIN_DAYS, min(MAX_DAYS, need))


def missing_hours(blocks: list[StudyBlock], tasks: list[Task]) -> dict[str, float]:
    """Số giờ còn thiếu của từng nhiệm vụ đã xác nhận, chỉ tính khối học nằm trước hạn nộp."""
    out = {}
    for t in tasks:
        if t.status is not TaskStatus.CONFIRMED:
            continue
        have = sum(b.hours for b in blocks if b.task_id == t.id and b.end <= t.deadline)
        short = t.estimated_hours - have
        if short > 1e-6:
            out[t.id] = math.ceil(short * 2) / 2
    return out


def week_of(day: date) -> date:
    return day - timedelta(days=day.weekday())
