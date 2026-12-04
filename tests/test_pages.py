from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
VIEWS = sorted(p for p in (ROOT / "views").glob("*.py") if not p.name.startswith("_"))


@pytest.fixture(autouse=True)
def no_api_key(monkeypatch, tmp_path):
    """Chạy như máy lạ: không khóa API, cache riêng."""
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setattr("core.config.CACHE_DIR", tmp_path)


def test_all_five_pages_exist():
    assert {p.stem for p in VIEWS} == {"home", "qa", "extraction", "scheduler", "email_security"}


@pytest.mark.parametrize("page", VIEWS, ids=lambda p: p.stem)
def test_page_runs_without_api_key(page):
    at = AppTest.from_file(str(page), default_timeout=30).run()
    assert not at.exception, at.exception


def test_app_entry_runs():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not at.exception, at.exception
    bodies = [e.proto.body for e in at.get("html")]
    assert any("nh-hero" in b for b in bodies)  # trang chủ dựng bảng "Hôm nay"
    assert any("nh-brand" in b for b in bodies)  # thương hiệu ở thanh bên


def test_home_runs_without_ai():
    at = AppTest.from_file(str(ROOT / "views" / "home.py"), default_timeout=30).run()
    assert not at.exception, at.exception


def test_scheduler_runs_both_algorithms(monkeypatch, tmp_path):
    """App không còn dữ liệu mẫu: test tự đưa vào hai nhiệm vụ đã xác nhận, hạn trong tuần tới."""
    from datetime import timedelta

    from core import clock
    from core.contracts import Priority, Task, TaskStatus

    now = clock.now().replace(minute=0, second=0, microsecond=0)
    tasks = [Task(id=f"t{i}", title=f"Bài {i}", course="CSDL", deadline=now + timedelta(days=3 + i),
                  estimated_hours=2.0, priority=Priority.MEDIUM, status=TaskStatus.CONFIRMED,
                  source="test", confidence=1.0) for i in (1, 2)]
    monkeypatch.setattr("modules.scheduler.source.tasks_from_b", lambda repo: (tasks, []))
    monkeypatch.setattr("core.workspace.GUESTS_DIR", tmp_path / "guests")
    at = AppTest.from_file(str(ROOT / "views" / "scheduler.py"), default_timeout=60).run()
    assert not at.exception
    at.button(key="run").click().run()
    assert not at.exception, at.exception
    metrics = at.dataframe[1].value  # [0] là bảng xác nhận nhiệm vụ
    assert list(metrics.columns) == ["Nhanh", "Tối ưu"]
    assert set(metrics.loc["Xung đột"]) == {"0"}
