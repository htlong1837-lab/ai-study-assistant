"""Lịch người dùng tự sửa: khối học đã kéo, đổi, thêm, xoá và việc riêng (chặn giờ một lần).

Bộ xếp lịch chỉ đề xuất. Khi người dùng sửa một ô trên lịch tuần, cả danh sách khối học được lưu lại
và từ đó trang dùng bản này thay cho kết quả tự xếp, cho tới khi người dùng bấm "Xếp lại tự động".
Việc riêng (đi làm thêm, họp nhóm...) chặn giờ như buổi thi, nên lần xếp lại sau cũng tránh giờ đó.
Buổi lên lớp cũng sửa được từng buổi (dời giờ, đổi ngày, nghỉ): chỉ buổi đó đổi, các tuần khác vẫn theo
thời khoá biểu. Mỗi buổi được nhận ra bằng khoá ``<môn>|<giờ bắt đầu gốc>``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from core.contracts import StudyBlock, Task, TaskStatus
from modules.scheduler.model import ClassSession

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


@dataclass(frozen=True)
class ClassChange:
    """Một buổi lên lớp đã sửa: dời sang ``start``–``end``, hoặc nghỉ nếu ``start`` là ``None``."""
    key: str
    start: datetime | None = None
    end: datetime | None = None


@dataclass(frozen=True)
class MovedClass:
    """Buổi lên lớp đã dời: chỉ diễn ra đúng một lần ở giờ mới."""
    course: str
    room: str
    start: datetime
    end: datetime
    key: str
    orig_start: datetime
    orig_end: datetime

    def on(self, day: date) -> tuple[datetime, datetime] | None:
        return (self.start, self.end) if self.start.date() == day else None


@dataclass(frozen=True)
class WeeklyClass:
    """Buổi lên lớp hằng tuần, trừ những buổi đã dời hoặc nghỉ (``skip``: giờ bắt đầu gốc)."""
    base: ClassSession
    skip: frozenset

    @property
    def course(self) -> str:
        return self.base.course

    @property
    def room(self) -> str:
        return self.base.room

    @property
    def weekday(self) -> int:
        return self.base.weekday

    def on(self, day: date) -> tuple[datetime, datetime] | None:
        iv = self.base.on(day)
        return None if iv and iv[0] in self.skip else iv


def class_key(course: str, start: datetime) -> str:
    return f"{course}|{start.isoformat(timespec='minutes')}"


def _split_key(key: str) -> tuple[str, datetime | None]:
    course, _, at = str(key).rpartition("|")
    return course, _dt(at)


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


def load_classes(state: dict | None) -> list[ClassChange]:
    """Các buổi lên lớp người dùng đã dời hoặc cho nghỉ."""
    out = []
    for c in (state.get("classes") if isinstance(state, dict) else None) or []:
        course, at = _split_key(c.get("key", ""))
        if not course or at is None:
            continue
        if c.get("cancel"):
            out.append(ClassChange(class_key(course, at)))
            continue
        s, e = _dt(c.get("start")), _dt(c.get("end"))
        if s and e and e > s:
            out.append(ClassChange(class_key(course, at), s, e))
    return out


def dump(blocks: list[StudyBlock] | None, events: list[PersonalEvent], classes: list[ClassChange]) -> dict:
    out: dict = {"events": [{"title": e.title, "start": e.start.isoformat(timespec="minutes"),
                             "end": e.end.isoformat(timespec="minutes")} for e in events]}
    if classes:
        out["classes"] = [{"key": c.key, "cancel": True} if c.start is None else
                          {"key": c.key, "start": c.start.isoformat(timespec="minutes"),
                           "end": c.end.isoformat(timespec="minutes")} for c in classes]
    if blocks is not None:
        out["blocks"] = [{"task_id": b.task_id, "start": b.start.isoformat(timespec="minutes"),
                          "end": b.end.isoformat(timespec="minutes")} for b in blocks]
    return out


def from_component(value: dict, task_ids: set[str]
                   ) -> tuple[list[StudyBlock], list[PersonalEvent], list[ClassChange]]:
    """Đọc lịch trả về từ bảng lịch tuần; bỏ khối của nhiệm vụ không còn và ô sai giờ."""
    blocks = [b for b in load({"blocks": value.get("blocks") or []})[0] or [] if b.task_id in task_ids]
    _, events = load({"events": value.get("events") or []})
    classes = load_classes({"classes": value.get("classes") or []})
    return sorted(blocks, key=lambda b: b.start), sorted(events, key=lambda e: e.start), classes


def _matches(sessions: list, changes: list[ClassChange]):
    """(buổi học hằng tuần, giờ gốc, giờ kết thúc gốc, thay đổi) cho mỗi thay đổi khớp thời khoá biểu."""
    for c in changes:
        course, at = _split_key(c.key)
        for s in sessions:
            iv = s.on(at.date()) if isinstance(s, ClassSession) and s.course == course else None
            if iv and iv[0] == at:
                yield s, iv[0], iv[1], c
                break


def apply_class_changes(sessions: list, changes: list[ClassChange]) -> list:
    """Thời khoá biểu sau khi dời/nghỉ từng buổi; buổi thi, việc riêng giữ nguyên.

    Thay đổi không còn khớp buổi nào (thời khoá biểu đã đổi) thì bỏ qua.
    """
    skip: dict[int, set] = {}
    moved = []
    for s, a, b, c in _matches(sessions, changes):
        skip.setdefault(id(s), set()).add(a)
        if c.start is not None:
            moved.append(MovedClass(s.course, s.room, c.start, c.end, c.key, a, b))
    out = [WeeklyClass(s, frozenset(skip[id(s)])) if id(s) in skip else s for s in sessions]
    return out + moved


def cancelled_classes(sessions: list, changes: list[ClassChange]) -> list[tuple[str, ClassSession, datetime, datetime]]:
    """(khoá, buổi học, giờ gốc, giờ kết thúc gốc) của các buổi đã cho nghỉ."""
    return [(c.key, s, a, b) for s, a, b, c in _matches(sessions, changes) if c.start is None]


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
