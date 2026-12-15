"""F-LOC-003 영업 상태 문구 — 고정한 요일 · 시각에 영업 중인지 알려 준다.

화 · 목요일 사례는 없다: 레거시는 그 두 요일에 항상 closed 를 낸다(체크리스트 ⚠1).
그것을 "그대로"에 넣을지는 D3 결정 대기다.
"""
import pytest

from tests.support.cases import Case, cases
from tests.support.factories import LocationFactory
from tests.support.observe import texts

OPEN = ["This location is currently open"]
CLOSED = ["Sorry, this location is currently closed"]
REYKJAVIK = "/locations/reykjavik/"

OPEN_STATE = [
    Case("T-LOC-003-FUNC-001", kind="직전", input={"url": REYKJAVIK, "now": ("MON", "08:59:59")}, expect=CLOSED,
         why="여는 시각 1초 전"),
    Case("T-LOC-003-FUNC-002", kind="경계", input={"url": REYKJAVIK, "now": ("MON", "09:00:00")}, expect=OPEN,
         why="여는 시각 정각(포함)"),
    Case("T-LOC-003-FUNC-003", kind="정상", input={"url": REYKJAVIK, "now": ("MON", "12:00:00")}, expect=OPEN,
         why="영업 중"),
    Case("T-LOC-003-FUNC-004", kind="경계", input={"url": REYKJAVIK, "now": ("MON", "18:00:00")}, expect=OPEN,
         why="닫는 시각 정각(포함)"),
    Case("T-LOC-003-FUNC-005", kind="직후", input={"url": REYKJAVIK, "now": ("MON", "18:00:01")}, expect=CLOSED,
         why="닫는 시각 1초 뒤"),
    Case("T-LOC-003-FUNC-006", kind="상태", input={"url": REYKJAVIK, "now": ("SUN", "12:00:00")}, expect=CLOSED,
         why="휴무일"),
    Case("T-LOC-003-FUNC-007", kind="직전", input={"url": REYKJAVIK, "now": ("WED", "05:59:59")}, expect=CLOSED,
         why="요일마다 여는 시각이 다르다 — 수요일 1초 전"),
    Case("T-LOC-003-FUNC-008", kind="경계", input={"url": REYKJAVIK, "now": ("WED", "06:00:00")}, expect=OPEN,
         why="요일마다 여는 시각이 다르다 — 수요일 정각"),
    Case("T-LOC-003-FUNC-009", kind="누락", input={"url": "/locations/t-no-hours/", "now": ("MON", "12:00:00")},
         expect=CLOSED, setup=lambda: LocationFactory(slug="t-no-hours"), why="시간 행이 없으면 closed"),
]


@pytest.mark.feature("F-LOC-003")
@cases(OPEN_STATE)
def test_location_says_open_or_closed(case, baseline_db, client, frozen_now):
    # Given — 사례의 매장과 고정한 요일 · 시각
    case.arrange()
    frozen_now(*case.input["now"])
    # When
    response = client.get(case.input["url"])
    # Then
    assert response.status_code == 200
    assert texts(response, "p.stand-first") == case.expect
