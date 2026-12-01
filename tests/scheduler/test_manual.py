"""Lịch người dùng tự sửa: lưu/đọc, đọc từ bảng lịch tuần, số ngày tự tính, giờ còn thiếu."""
from datetime import date, datetime, time

from core.contracts import Priority, StudyBlock, Task, TaskStatus
from modules.scheduler import manual
from modules.scheduler.model import ClassSession, ScheduleSettings
from modules.scheduler.slots import busy_intervals, free_slots


def _task(tid, deadline, hours=2.0, status=TaskStatus.CONFIRMED):
    return Task(id=tid, title=f"Bài {tid}", course="CSDL", deadline=deadline, estimated_hours=hours,
                priority=Priority.MEDIUM, status=status, source="test", confidence=1.0)


def test_round_trip_keeps_blocks_and_events():
    blocks = [StudyBlock("t1", datetime(2026, 12, 1, 8), datetime(2026, 12, 1, 9, 30))]
    events = [manual.PersonalEvent("Đi làm thêm", datetime(2026, 12, 2, 18), datetime(2026, 12, 2, 21))]
    got_blocks, got_events = manual.load(manual.dump(blocks, events, []))
    assert got_blocks == blocks
    assert got_events == events


def test_no_edits_means_none_and_bad_rows_are_dropped():
    assert manual.load(None) == (None, [])
    assert manual.load({"events": []})[0] is None
    blocks, events = manual.load({"blocks": [{"task_id": "t1", "start": "2026-12-01T09:00", "end": "2026-12-01T08:00"},
                                             {"task_id": "", "start": "2026-12-01T08:00", "end": "2026-12-01T09:00"},
                                             {"task_id": "t1", "start": "rác", "end": "2026-12-01T09:00"}],
                                  "events": [{"title": "x", "start": "2026-12-01T10:00", "end": "2026-12-01T10:00"}]})
    assert blocks == [] and events == []


def test_from_component_drops_unknown_tasks_and_sorts():
    value = {"blocks": [{"task_id": "t2", "start": "2026-12-02T08:00", "end": "2026-12-02T09:00"},
                        {"task_id": "t1", "start": "2026-12-01T08:00", "end": "2026-12-01T09:00"},
                        {"task_id": "gone", "start": "2026-12-01T10:00", "end": "2026-12-01T11:00"}],
             "events": [{"title": "", "start": "2026-12-03T18:00", "end": "2026-12-03T19:00"}]}
    blocks, events, classes = manual.from_component(value, {"t1", "t2"})
    assert classes == []
    assert [b.task_id for b in blocks] == ["t1", "t2"]
    assert events[0].title == "Việc riêng"


def test_horizon_follows_latest_deadline_within_bounds():
    today = date(2026, 12, 1)
    assert manual.horizon_days([], today) == 7
    assert manual.horizon_days([_task("a", datetime(2026, 12, 3, 23))], today) == 7
    assert manual.horizon_days([_task("a", datetime(2026, 12, 20, 23))], today) == 20
    assert manual.horizon_days([_task("a", datetime(2027, 3, 1))], today) == 35
    assert manual.horizon_days([_task("a", datetime(2026, 12, 20), status=TaskStatus.PROPOSED)], today) == 7


def test_missing_hours_counts_only_blocks_before_deadline():
    t = _task("a", datetime(2026, 12, 5, 12), hours=3)
    blocks = [StudyBlock("a", datetime(2026, 12, 4, 8), datetime(2026, 12, 4, 10)),
              StudyBlock("a", datetime(2026, 12, 6, 8), datetime(2026, 12, 6, 10))]  # sau hạn: không tính
    assert manual.missing_hours(blocks, [t]) == {"a": 1.0}
    assert manual.missing_hours(blocks + [StudyBlock("a", datetime(2026, 12, 5, 8), datetime(2026, 12, 5, 9))], [t]) == {}


def test_personal_event_blocks_free_slots():
    ev = manual.PersonalEvent("Họp nhóm", datetime(2026, 12, 1, 9), datetime(2026, 12, 1, 10))
    settings = ScheduleSettings(start=date(2026, 12, 1), days=1)
    starts = {s.start for s in free_slots([ev], settings)}
    assert datetime(2026, 12, 1, 9) not in starts and datetime(2026, 12, 1, 9, 30) not in starts
    assert datetime(2026, 12, 1, 10) in starts
    assert ev.course == "Họp nhóm"


def _week(sessions, start=date(2026, 11, 30)):  # thứ Hai
    return [(a, b, s.course) for a, b, s in busy_intervals(sessions, ScheduleSettings(start=start, days=14))]


def test_moving_one_class_changes_only_that_week():
    csdl = ClassSession(weekday=1, start=time(7), end=time(9, 30), course="CSDL", room="B1")  # thứ Ba
    key = manual.class_key("CSDL", datetime(2026, 12, 1, 7))
    moved = manual.ClassChange(key, datetime(2026, 12, 3, 13), datetime(2026, 12, 3, 15, 30))
    got = _week(manual.apply_class_changes([csdl], [moved]))
    assert (datetime(2026, 12, 1, 7), datetime(2026, 12, 1, 9, 30), "CSDL") not in got  # tuần này: đã dời
    assert (datetime(2026, 12, 3, 13), datetime(2026, 12, 3, 15, 30), "CSDL") in got
    assert (datetime(2026, 12, 8, 7), datetime(2026, 12, 8, 9, 30), "CSDL") in got  # tuần sau: như cũ


def test_cancelled_class_frees_time_and_is_listed():
    csdl = ClassSession(weekday=1, start=time(7), end=time(9, 30), course="CSDL")
    off = manual.ClassChange(manual.class_key("CSDL", datetime(2026, 12, 1, 7)))
    sessions = manual.apply_class_changes([csdl], [off])
    assert len(_week(sessions)) == 1
    (key, s, a, b), = manual.cancelled_classes([csdl], [off])
    assert s is csdl and a == datetime(2026, 12, 1, 7) and b == datetime(2026, 12, 1, 9, 30)
    starts = {x.start for x in free_slots(sessions, ScheduleSettings(start=date(2026, 12, 1), days=1))}
    assert datetime(2026, 12, 1, 7) in starts


def test_class_changes_round_trip_and_stale_ones_are_ignored():
    changes = [manual.ClassChange(manual.class_key("CSDL", datetime(2026, 12, 1, 7))),
               manual.ClassChange(manual.class_key("Mạng|máy", datetime(2026, 12, 2, 9)),
                                  datetime(2026, 12, 2, 13), datetime(2026, 12, 2, 15))]
    assert manual.load_classes(manual.dump(None, [], changes)) == changes
    assert manual.load_classes({"classes": [{"key": "rác"}, {"key": "CSDL|2026-12-01T07:00", "start": "x"}]}) == []
    other = ClassSession(weekday=4, start=time(7), end=time(9), course="CSDL")  # TKB đã đổi: không khớp nữa
    assert manual.apply_class_changes([other], changes) == [other]
