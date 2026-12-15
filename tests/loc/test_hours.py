"""F-LOC-002 영업시간 표 — 요일별 시간이 보인다."""
import pytest

from tests.support.cases import Case, cases
from tests.support.factories import LocationFactory
from tests.support.observe import texts

HEADING = ["Opening hours"]
COMMON = ["MON: 9 a.m. - 6 p.m.", "TUES: 9 a.m. - 8 p.m.", "WED: 6 a.m. - 6 p.m.", "THUR: 9 a.m. - 10 p.m.",
          "FRI: 9 a.m. - 6 p.m.", "SAT: 9 a.m. - 1 p.m.", "SUN: Closed"]

HOURS = [
    Case("T-LOC-002-FUNC-001", kind="정상", input="/locations/akranes/", expect={"heading": HEADING, "lines": COMMON},
         why="Akranes — 세 매장이 같은 시간표를 쓴다"),
    Case("T-LOC-002-FUNC-002", kind="정상", input="/locations/hofn/", expect={"heading": HEADING, "lines": COMMON},
         why="Höfn — 같은 시간표"),
    Case("T-LOC-002-FUNC-003", kind="정상", input="/locations/reykjavik/",
         expect={"heading": HEADING, "lines": COMMON}, why="Reykjavik — 같은 시간표"),
    Case("T-LOC-002-FUNC-004", kind="정상", input="/locations/new-york/",
         expect={"heading": HEADING,
                 "lines": ["MON: 8 a.m. - 6 p.m.", "TUES: 8 a.m. - 8 p.m.", "WED: 8 a.m. - 8 p.m.",
                           "THUR: 8 a.m. - 5 p.m.", "FRI: 8 a.m. - 5 p.m.", "SAT: Closed", "SUN: Closed"]},
         why="Hof — 휴무 이틀"),
    Case("T-LOC-002-FUNC-005", kind="정상", input="/locations/wellington/",
         expect={"heading": HEADING,
                 "lines": ["MON: 8 a.m. - 6 p.m.", "TUES: Closed", "WED: 9 a.m. - 6 p.m.", "THUR: 9 a.m. - 6 p.m.",
                           "FRI: 9 a.m. - 6 p.m.", "SAT: 7 a.m. - 1 p.m.", "SUN: Closed"]},
         why="Selfoss — 주중 휴무"),
    Case("T-LOC-002-FUNC-006", kind="경계", input="/locations/london/",
         expect={"heading": HEADING,
                 "lines": ["MON: 6 a.m. - 8 p.m.", "TUES: 5 a.m. - 9 p.m.", "WED: 8 a.m. - 6 p.m.",
                           "THUR: 7 a.m. - 7 p.m.", "FRI: Closed", "SAT: 7 a.m. - 7 p.m.", "SUN: 9 a.m. - noon"]},
         why="Vik — 12시는 'noon' 으로 나온다"),
    Case("T-LOC-002-FUNC-007", kind="누락", input="/locations/t-no-hours/", expect={"heading": [], "lines": []},
         setup=lambda: LocationFactory(slug="t-no-hours"), why="시간 행이 없으면 영업시간 구역이 없다"),
]


@pytest.mark.feature("F-LOC-002")
@cases(HOURS)
def test_location_shows_opening_hours(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == 200
    assert {"heading": texts(response, ".location-opening h3"),
            "lines": texts(response, "time.location-time")} == case.expect
