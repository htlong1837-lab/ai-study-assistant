from dataclasses import replace
from datetime import timedelta

import hashlib
import io

import pandas as pd
import streamlit as st

from core import clock
from core.contracts import TaskStatus
from db.repository import Repository
from modules.scheduler import ALGORITHMS, schedule
from modules.scheduler.metrics import evaluate
from modules.scheduler.model import WEEKDAY_VN, ScheduleSettings
from modules.scheduler.reminders import (
    TelegramSender, make_reminders, save_reminders, send_due, to_ics,
)
from modules.scheduler.slots import busy_intervals
from modules.scheduler.source import tasks_from_b
from core.llm_client import get_client
from modules.scheduler.exams import load_exams, remove_exam
from modules.scheduler.timetable import load_timetable_csv
from modules.scheduler.timetable_image import (
    FIELDS as TT_FIELDS, TimetableImageError, gemini_generate, read_timetable_image,
    to_csv as tt_to_csv,
)
from modules.scheduler import manual
from modules.scheduler.progress import ProgressStore, block_key
from views import _account, _attachments, _gemini, _planner, _ui, _weekcal
from views._shared import module_header

module_header("📅 Lập lịch & nhắc nhở", "C")
ws = _account.current()

# ---------------------------------------------------------------- 1. Nhiệm vụ
st.subheader("1. Nhiệm vụ")
b_tasks, b_skipped = tasks_from_b(Repository(ws.db_path))
if b_tasks:
    base_tasks = b_tasks
    st.caption("AI chỉ đề xuất: chỉ nhiệm vụ được tích **Xác nhận** mới được xếp vào lịch. "
               f"Nguồn: {len(b_tasks)} nhiệm vụ từ trang Trích xuất "
               f"({sum(t.status is TaskStatus.CONFIRMED for t in b_tasks)} đã xác nhận).")
else:
    base_tasks = []
    st.info("Lịch của bạn chưa có nhiệm vụ nào. Lấy thư ở trang Hộp thư rồi trích xuất, hoặc dùng "
            "Thêm nhanh ngay dưới đây.", icon="🗂️")
for s in b_skipped:
    st.warning(f"Không xếp được “{s.title}” ({s.task_id}): {s.reason}")
_tt_src = ws.timetable_source()
_tt_courses, _ = load_timetable_csv(_tt_src) if _tt_src else ([], [])
_planner.quick_add(Repository(ws.db_path), sorted({c.course for c in _tt_courses}), key="sched")
tasks = []
if base_tasks:
    edited = st.data_editor(pd.DataFrame([{
        "Xác nhận": t.status is TaskStatus.CONFIRMED, "Nhiệm vụ": t.title, "Môn": t.course,
        "Hạn nộp": t.deadline, "Giờ": t.estimated_hours, "Ưu tiên": t.priority.value,
        "Nguồn": t.source, "Tin cậy": f"{t.confidence:.0%}",
    } for t in base_tasks]), hide_index=True, width="stretch", key="task_editor",
        disabled=["Nhiệm vụ", "Môn", "Hạn nộp", "Giờ", "Ưu tiên", "Nguồn", "Tin cậy"],
        column_config={"Hạn nộp": st.column_config.DatetimeColumn(format="DD/MM HH:mm")})
    tasks = [replace(t, status=TaskStatus.CONFIRMED if ok else TaskStatus.PROPOSED)
             for t, ok in zip(base_tasks, edited["Xác nhận"])]
    if b_tasks:  # tích/bỏ tích Xác nhận được ghi vào CSDL của tài khoản, mở lại vẫn còn
        _repo = Repository(ws.db_path)
        for old, new in zip(base_tasks, tasks):
            if old.status is not new.status:
                _repo.set_task_status(new.id, "confirmed" if new.status is TaskStatus.CONFIRMED else "proposed")
titles = {t.id: t.title for t in tasks}

# ---------------------------------------------------------------- 2. Thời khoá biểu
def _timetable_from_image(upload) -> None:
    """Ảnh/PDF thời khoá biểu → Gemini đọc → bảng để sửa → lưu làm thời khoá biểu của người dùng."""
    data = upload.getvalue()
    sig = hashlib.sha256(data).hexdigest()
    with st.container(border=True):
        c_img, c_act = st.columns([1, 2], gap="medium")
        if upload.name.lower().endswith(".pdf"):
            c_img.markdown(f"📄 **{upload.name}**")
        else:
            try:
                c_img.image(data, width="stretch")
            except Exception:  # noqa: BLE001 — HEIC… trình duyệt không xem trước được
                c_img.markdown(f"🖼️ **{upload.name}**")
        with c_act:
            st.markdown("##### 📷 Chuyển ảnh thành thời khoá biểu")
            api_key = _gemini.key_input("tt_api_key", ws=ws)
            if st.button("Đọc thời khoá biểu bằng Gemini", type="primary", icon=":material/auto_awesome:",
                         disabled=not api_key, key="tt_read_image"):
                with st.spinner("Gemini đang đọc thời khoá biểu…"):
                    try:
                        rows, errs = read_timetable_image(
                            data, upload.name, gemini_generate(api_key, get_client().model))
                        st.session_state["tt_img"] = {"sig": sig, "rows": rows}
                    except TimetableImageError as exc:
                        st.error(str(exc), icon="⚠️")
        res = st.session_state.get("tt_img")
        if not res or res["sig"] != sig:
            return
        if not res["rows"]:
            st.info("Không tìm thấy buổi học nào trong ảnh. Thử ảnh rõ hơn, chụp thẳng cả bảng.", icon="🔍")
            return
        st.caption("Kiểm tra lại từng buổi: sửa trực tiếp trong bảng, thêm hoặc xoá dòng nếu cần. "
                   "Thứ: 2–7 hoặc CN; giờ dạng 07:00.")
        edited = st.data_editor(
            pd.DataFrame(res["rows"], columns=list(TT_FIELDS)), num_rows="dynamic", hide_index=True,
            width="stretch", key=f"tt_edit_{sig[:12]}",
            column_config={"thu": "Thứ", "bat_dau": "Bắt đầu", "ket_thuc": "Kết thúc", "mon": "Môn",
                           "phong": "Phòng"})
        rows = [{k: ("" if pd.isna(v) else str(v)) for k, v in r.items()} for r in edited.to_dict("records")]
        rows = [r for r in rows if any(r.values())]
        csv_text = tt_to_csv(rows)
        ok_sessions, errs = load_timetable_csv(io.StringIO(csv_text))
        for err in errs:
            st.warning(err)
        if st.button(f"💾 Lưu {len(ok_sessions)} buổi làm thời khoá biểu của tôi", key="tt_save_image",
                     disabled=not ok_sessions or bool(errs)):
            ws.save_timetable(csv_text.encode("utf-8"))
            st.session_state.pop("tt_img", None)
            st.toast("Đã lưu thời khoá biểu từ ảnh.", icon="🗓️")
            st.rerun()


st.subheader("2. Thời khoá biểu & lịch thi")
upload = st.file_uploader(
    "Tải thời khoá biểu: ảnh chụp, PDF hoặc CSV",
    type=["png", "jpg", "jpeg", "webp", "heic", "pdf", "csv"],
    help="Ảnh hoặc PDF: Gemini đọc và chuyển thành lịch, bạn xem lại và sửa trước khi lưu. "
         "CSV: các cột thu,bat_dau,ket_thuc,mon,phong.")
if upload is not None and not upload.name.lower().endswith(".csv"):
    _timetable_from_image(upload)
    upload = None  # lịch dùng để xếp là bản đã lưu, sau khi bạn duyệt kết quả đọc ảnh
if upload is not None:
    data = upload.getvalue()
    if data != (ws.timetable_path.read_bytes() if ws.has_own_timetable() else None):
        _check, _errs = load_timetable_csv(upload)
        if _check and not _errs:
            ws.save_timetable(data)  # lưu theo tài khoản: lần sau mở lại vẫn còn
            st.toast("Đã lưu thời khoá biểu của bạn.", icon="🗓️")
        upload.seek(0)
_tt_src = upload if upload else ws.timetable_source()
sessions, tt_errors = load_timetable_csv(_tt_src) if _tt_src else ([], [])
c_tt, c_reset = st.columns([4, 1], vertical_alignment="center")
c_tt.caption(f"Thời khoá biểu của bạn · {len(sessions)} buổi/tuần" if _tt_src
             else "Chưa có thời khoá biểu: tải lên để app xếp giờ học tránh giờ lên lớp.")
if ws.has_own_timetable() and not upload and c_reset.button("Xoá thời khoá biểu", key="tt_reset"):
    ws.reset_timetable()
    st.rerun()
for err in tt_errors:
    st.warning(err)

exams = [e for e in load_exams(ws) if e.end >= clock.now()]
_attachments.schedule_inbox(ws)  # tệp lịch thi / TKB vừa xếp ở Hộp thư: mỗi tệp một dòng gọn
if exams:
    st.markdown("##### 🧪 Lịch thi")
    for e in exams:
        c_e, c_x = st.columns([6, 1], vertical_alignment="center")
        extra = " · ".join(x for x in (e.room and f"phòng {e.room}", e.kind,
                                       e.review_hours and f"ôn {e.review_hours:g} giờ") if x)
        c_e.markdown(f"**{e.course}** · {WEEKDAY_VN[e.start.weekday()]} {e.start:%d/%m %H:%M}–{e.end:%H:%M}"
                     + (f" · {extra}" if extra else ""))
        if c_x.button("Xoá", key=f"exam_del_{e.key}"):
            remove_exam(ws, e.key)
            Repository(ws.db_path).set_task_status(f"exam-{e.key}", "cancelled")
            st.session_state.pop("sched", None)
            st.rerun()
sessions = sessions + exams

# ---------------------------------------------------------------- 3. Lịch của bạn
st.subheader("3. Lịch của bạn")
prefs = ws.read_state("schedule", {}) or {}  # cài đặt lần xếp trước của tài khoản


def _reschedule() -> None:
    """Bấm "Xếp lại tự động": bỏ ô đã sửa (giữ việc riêng) trước khi trang chạy, để nút đổi nhãn ngay."""
    state = ws.read_state(manual.STATE)
    _, keep = manual.load(state)
    ws.write_state(manual.STATE, manual.dump(None, keep, manual.load_classes(state)))  # giữ việc riêng, buổi học đã dời
    st.session_state.pop("sched", None)
    st.session_state["_resched"] = True


_plan_state = ws.read_state(manual.STATE)
plan_blocks, events = manual.load(_plan_state)  # ô lịch người dùng đã sửa
class_changes = manual.load_classes(_plan_state)  # buổi lên lớp đã dời hoặc nghỉ
cancelled = manual.cancelled_classes(sessions, class_changes)
sessions = manual.apply_class_changes(sessions, class_changes)
class_sessions = sessions
sessions = sessions + events  # việc riêng chặn giờ như buổi thi: xếp lại cũng tránh giờ đó

MODES = ["So sánh cả hai", *ALGORITHMS]
BLOCKS = [30, 60, 90, 120]
ALGO_LABEL = {"EDF": "Nhanh", "CP-SAT": "Tối ưu"}
c1, c2, c3, c4 = st.columns([1.1, 2.2, 1.1, 1.3], vertical_alignment="bottom")
max_h = c1.number_input("Giờ tối đa/ngày", 0.5, 12.0, float(prefs.get("max_h", 4.0)), step=0.5)
mode = c2.radio("Cách xếp tự động", MODES, horizontal=True,
                index=MODES.index(prefs["mode"]) if prefs.get("mode") in MODES else 0,
                format_func=lambda a: ALGO_LABEL.get(a, a),
                help="Nhanh: việc có hạn gần nhất làm trước (EDF). "
                     "Tối ưu: cân giờ học giữa các ngày, hạn chế học khuya (CP-SAT).")
min_block = c3.selectbox("Khối học tối thiểu", BLOCKS,
                         index=BLOCKS.index(prefs["min_block"]) if prefs.get("min_block") in BLOCKS else 1,
                         format_func=lambda m: f"{m} phút",
                         help="Không chia nhỏ hơn mức này (trừ việc cần ít giờ hơn).")
edited_plan = plan_blocks is not None
c4.button("Xếp lại tự động" if edited_plan else "Xếp lịch tự động", on_click=_reschedule,
          type="secondary" if edited_plan else "primary", key="run", width="stretch",
          help="Bỏ các ô bạn đã sửa và để app xếp lại từ đầu (việc riêng vẫn giữ)." if edited_plan
          else "App tự chia giờ học trước hạn nộp, tránh giờ lên lớp, thi và việc riêng.")
clicked = st.session_state.pop("_resched", False)

# Không cần chọn ngày bắt đầu, số ngày hay khung giờ: xếp từ bây giờ tới hạn nộp xa nhất,
# trong khung 7:00–22:00; muốn khác thì sửa thẳng ô trên lịch.
today = clock.today()
settings = ScheduleSettings(start=today, days=manual.horizon_days(tasks, today), max_hours_per_day=max_h,
                            min_block_minutes=min_block, not_before=clock.now(),
                            time_limit_s=3.0)  # người dùng đang chờ: 3 giây là đủ tốt (thực nghiệm vẫn dùng 10 giây)

if clicked:
    ws.write_state("schedule", {"max_h": max_h, "mode": mode, "min_block": min_block, "ran": True})

run = st.session_state.get("sched")
if run and type(run["settings"]) is not ScheduleSettings:
    run = None  # code vừa được nạp lại (khi phát triển): bỏ kết quả cũ
if not edited_plan and tasks and (clicked or not run):
    algos = ALGORITHMS if mode == "So sánh cả hai" else (mode,)
    with st.spinner("Đang xếp lịch..."):
        run = st.session_state.sched = {
            "results": {a: schedule(tasks, sessions, settings, a) for a in algos},
            "tasks": tasks, "sessions": sessions, "settings": settings}

task_ids = {t.id for t in tasks}
confirmed = [t for t in tasks if t.status is TaskStatus.CONFIRMED]
if edited_plan:
    blocks = [b for b in plan_blocks if b.task_id in task_ids]
    missing = manual.missing_hours(blocks, tasks)
    st.caption("✏️ Đây là lịch bạn đã sửa. Bấm **Xếp lại tự động** nếu muốn app xếp lại từ đầu.")
elif run:
    results = run["results"]
    if len(results) > 1:
        with st.expander("So sánh hai cách xếp"):
            st.dataframe(pd.DataFrame([evaluate(r, run["tasks"], run["sessions"], run["settings"])
                                       for r in results.values()]).set_index("Thuật toán").T.astype(str)
                         .rename(columns=lambda a: ALGO_LABEL.get(a, a)), width="stretch")
            shown = st.radio("Dùng lịch của", list(results), horizontal=True, key="shown_algo",
                             format_func=lambda a: ALGO_LABEL.get(a, a))
    else:
        shown = next(iter(results))
    blocks = [b for b in results[shown].blocks if b.task_id in task_ids]
    missing = results[shown].missing_hours
else:
    blocks, missing = [], {}
if not confirmed:
    st.info("Chưa có nhiệm vụ nào được xác nhận. Tích **Xác nhận** ở mục 1 để app xếp giờ học, "
            "hoặc bấm vào ô trống trên lịch để thêm việc riêng.", icon="🗂️")

deadline_of = {t.id: t.deadline for t in tasks}
for tid, h in missing.items():
    if tid not in titles:
        continue
    if deadline_of[tid] <= clock.now():
        st.warning(f"**{titles[tid]}** đã quá hạn nộp ({deadline_of[tid]:%H:%M %d/%m}) — "
                   "không còn thời gian để xếp.", icon="⌛")
    else:
        st.warning(f"**{titles[tid]}** còn thiếu {h:g} giờ trước hạn nộp ({deadline_of[tid]:%H:%M %d/%m}).")

task_color = _planner.task_colors(tasks)
progress = ProgressStore(ws.db_path)
done = progress.done()
first_week = manual.week_of(today)
n_weeks = (settings.start + timedelta(days=settings.days - 1) - first_week).days // 7 + 1
span = replace(settings, start=first_week, days=n_weeks * 7, not_before=None)
_iso = lambda t: t.isoformat(timespec="minutes")  # noqa: E731
fixed, classes = [], []  # buổi thi: khoá; buổi lên lớp: kéo được từng buổi
for b0, b1, s in busy_intervals(class_sessions, span):
    if getattr(s, "is_exam", False):
        fixed.append({"start": _iso(b0), "end": _iso(b1), "kind": "exam", "title": f"Thi: {s.course}",
                      "sub": s.room or ""})
    else:
        moved = isinstance(s, manual.MovedClass)
        classes.append({"key": s.key if moved else manual.class_key(s.course, b0), "title": s.course,
                        "sub": s.room or "", "start": _iso(b0), "end": _iso(b1),
                        "orig_start": _iso(s.orig_start if moved else b0),
                        "orig_end": _iso(s.orig_end if moved else b1)})
for key, s, a, b in cancelled:
    if span.start <= a.date() < span.start + timedelta(days=span.days):
        classes.append({"key": key, "title": s.course, "sub": s.room or "", "start": _iso(a), "end": _iso(b),
                        "orig_start": _iso(a), "orig_end": _iso(b), "cancel": True})
value = _weekcal.calendar({
    "week": first_week.isoformat(), "today": today.isoformat(),
    "now": clock.now().isoformat(timespec="minutes"),
    "weeks": [(first_week + timedelta(weeks=i)).isoformat() for i in range(n_weeks)],
    "h0": 6, "h1": 24,
    "tasks": [{"id": t.id, "title": t.title, "color": task_color[t.id]} for t in confirmed],
    "blocks": [{"task_id": b.task_id, "start": b.start.isoformat(timespec="minutes"),
                "end": b.end.isoformat(timespec="minutes"), "done": block_key(b.task_id, b.start) in done}
               for b in blocks],
    "events": manual.dump(None, events, [])["events"],
    "fixed": fixed,
    "classes": classes,
    "deadlines": [{"at": t.deadline.isoformat(timespec="minutes"), "title": t.title} for t in confirmed],
})
if value is not None:
    new_blocks, new_events, new_classes = manual.from_component(value, task_ids)
    ws.write_state(manual.STATE, manual.dump(new_blocks, new_events, new_classes))
    st.session_state.pop("sched", None)  # thời khoá biểu có thể vừa đổi: Hôm nay đọc lại
    st.rerun()

col_today, col_timer = st.columns([3, 2], gap="large")
with col_today:
    day_blocks = sorted((b for b in blocks if b.start.date() == today), key=lambda b: b.start)
    with st.container(border=True):
        st.markdown("##### ✅ Hôm nay đã học")
        if not day_blocks:
            st.caption("Hôm nay không có khối học nào.")
        for b in day_blocks:
            k = block_key(b.task_id, b.start)
            ticked = st.checkbox(f"{b.start:%H:%M}–{b.end:%H:%M} · {titles[b.task_id]}",
                                 value=k in done, key=f"done_{k}")
            if ticked != (k in done):
                done = progress.set_done(k, ticked)
                if ticked and all(block_key(x.task_id, x.start) in done for x in day_blocks):
                    st.session_state["celebrate"] = True
                st.rerun()
        if day_blocks:
            n_done = sum(block_key(b.task_id, b.start) in done for b in day_blocks)
            st.progress(n_done / len(day_blocks), text=f"{n_done}/{len(day_blocks)} khối hôm nay")
with col_timer:
    _ui.focus_timer()
if st.session_state.pop("celebrate", False):
    _ui.confetti()
    st.toast("Xong hết các khối học trong ngày! 🎉", icon="🏆")

if not blocks:
    st.stop()
r_tasks = tasks

# ---------------------------------------------------------------- 4. Nhắc nhở
st.subheader("4. Nhắc nhở")
c1, c2 = st.columns(2)
before_block = c1.number_input("Nhắc trước khối học (phút)", 0, 240, 30, step=5)
before_deadline = c2.number_input("Nhắc trước hạn nộp (giờ)", 0, 168, 24)
reminders = make_reminders(blocks, r_tasks, before_block, before_deadline)

c1, c2 = st.columns(2)
c1.download_button("Tải lịch (.ics)", to_ics(blocks, r_tasks, before_block, before_deadline),
                   file_name="lich-hoc.ics", mime="text/calendar",
                   help="Mở file để nhập vào Google Calendar, Outlook hoặc lịch điện thoại.")
if c2.button("Lưu nhắc nhở cho lệnh gửi định kỳ"):
    save_reminders(reminders, ws.reminders_path)
    c2.success(f"Đã lưu {len(reminders)} nhắc nhở. Nhắc nhở sẽ gửi qua Telegram khi dịch vụ nhắc đang chạy.")

sender = TelegramSender.from_env()
if sender is None:
    st.info("Telegram chưa cấu hình: điền `TELEGRAM_BOT_TOKEN` (tạo bot với @BotFather) và "
            "`TELEGRAM_CHAT_ID` vào `.env`, rồi khởi động lại.", icon="💬")
else:
    c1, c2 = st.columns(2)
    try:
        if c1.button("Gửi tin thử"):
            sender(f"✅ Trợ lý AI học tập: kết nối Telegram thành công ({len(reminders)} nhắc nhở).")
            c1.success("Đã gửi.")
        if c2.button("Gửi nhắc nhở đến hạn"):
            sent = send_due(reminders, clock.now(), sender)
            c2.success(f"Đã gửi {len(sent)} nhắc nhở.")
    except RuntimeError as e:
        st.error(str(e))

with st.expander(f"Danh sách nhắc nhở ({len(reminders)})"):
    for r in reminders:
        st.write(f"- `{r.remind_at:%d/%m %H:%M}` {r.message}")
