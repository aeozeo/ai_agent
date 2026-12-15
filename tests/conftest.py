"""모든 도메인이 쓰는 Fixture — 환경 준비 · 초기화 · 정리 · 격리.

기준: specs/TEST_STANDARDS.md 4절. 업무 데이터는 여기서 만들지 않는다(Factory 의 일이다).
"""
import os

import pytest
from django.core.cache import cache
from django.db import connections
from freezegun import freeze_time

from tests.support import baseline, copies
from tests.support.factories import reset_sequences

# 요일을 고정할 때 쓰는 주(2026-12-14 가 월요일이다).
WEEK = {"MON": "2026-12-14", "TUE": "2026-12-15", "WED": "2026-12-16", "THU": "2026-12-17",
        "FRI": "2026-12-18", "SAT": "2026-12-19", "SUN": "2026-12-20"}


# ---------- 실행 순서 의존 검사 ----------
def pytest_addoption(parser):
    parser.addoption("--reverse", action="store_true", default=False,
                     help="수집한 순서를 뒤집어 돌린다 — 정순과 결과가 같아야 한다")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--reverse"):
        items.reverse()


# ---------- 세션: 복사본 준비와 원본 보호 ----------
def pytest_sessionstart(session):
    session.config._original_before = copies.original_fingerprint()


def pytest_sessionfinish(session, exitstatus):
    connections.close_all()
    copies.remove_copies()
    after = copies.original_fingerprint()
    session.config._original_changed = after != session.config._original_before
    if session.config._original_changed and session.exitstatus == 0:
        session.exitstatus = 1


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if getattr(config, "_original_changed", False):
        terminalreporter.write_line(
            "실패: 테스트가 도는 동안 원본 bakerydemodb 또는 bakerydemo/media 가 바뀌었다 "
            "(테스트가 원본을 건드렸거나, 원본을 쓰는 서버가 함께 떠 있다).", red=True)


@pytest.fixture(scope="session")
def django_db_setup(django_db_blocker):
    """pytest-django 의 DB 준비를 대체한다: 새 DB 를 만들지 않고 원본의 복사본을 쓴다."""
    with django_db_blocker.unblock():
        copies.make_copies()
    yield
    connections.close_all()


@pytest.fixture(scope="session")
def baseline_store():
    """tests/baseline/ 의 기준값을 이름으로 읽는 함수."""
    loaded = {}

    def read(name):
        if name not in loaded:
            loaded[name] = baseline.load(name)
        return loaded[name]

    return read


# ---------- 테스트마다: 격리 ----------
@pytest.fixture(autouse=True)
def isolation():
    """되돌려도 남는 것(캐시 · Factory 일련번호)을 테스트 앞뒤로 비운다."""
    cache.clear()
    reset_sequences()
    yield
    cache.clear()


@pytest.fixture
def baseline_db(db):
    """기준 데이터가 든 DB. 테스트의 변경은 끝나면 되돌아간다. DB 를 쓰는 모든 테스트의 출발점."""


@pytest.fixture
def frozen_now():
    """(요일, "HH:MM:SS")을 받아 시계를 고정하는 함수. 테스트가 끝나면 시계를 푼다."""
    started = []

    def freeze(day, clock):
        frozen = freeze_time("%s %s" % (WEEK[day], clock))
        frozen.start()
        started.append(frozen)

    yield freeze
    for frozen in started:
        frozen.stop()


@pytest.fixture
def db_snapshot(baseline_db):
    """보존 대상(페이지 · 이미지)의 지금 값을 뽑는 함수 묶음. 읽기만 한다."""
    return {"pages": baseline.collect_pages, "images": baseline.collect_images}


@pytest.fixture
def hide_media_file(settings):
    """복사본 미디어의 파일 하나를 잠시 치우는 함수. 테스트가 끝나면 제자리에 돌려놓는다."""
    hidden = []

    def hide(name):
        path = os.path.join(settings.MEDIA_ROOT, name)
        os.replace(path, path + ".hidden")
        hidden.append(path)

    yield hide
    for path in hidden:
        os.replace(path + ".hidden", path)
