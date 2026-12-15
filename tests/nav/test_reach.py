"""F-NAV-002 전 화면 도달 — 홈에서 링크만 따라가 모든 화면에 닿는다."""
import pytest

from tests.support.baseline import diff
from tests.support.cases import Case, cases
from tests.support.observe import crawl, texts

REACH = [
    Case("T-NAV-002-REG-001", kind="정상", input="/", expect="screens:reach",
         why="전수 — 페이지 30개와 태그 화면 8개에 닿고, 클릭 수와 상태 코드가 기준값과 같다"),
]


@pytest.mark.feature("F-NAV-002")
@cases(REACH)
def test_every_screen_is_reachable_from_home(case, baseline_db, client, baseline_store):
    # Given
    name, key = case.expect.split(":")
    expected = baseline_store(name)[key]
    # When — 홈에서 내부 링크만 따라간다
    reached = crawl(client, case.input)
    # Then
    assert diff(expected, {url: list(found) for url, found in reached.items()}) == []


HEADINGS = [
    Case("T-NAV-002-FUNC-001", kind="정상", input="/", expect=["Welcome to the Wagtail Bakery!"],
         why="유형 대표 — 홈"),
    Case("T-NAV-002-FUNC-002", kind="정상", input="/breads/", expect=["Breads"], why="유형 대표 — 빵 색인"),
    Case("T-NAV-002-FUNC-003", kind="정상", input="/breads/bolani/", expect=["Bolani"], why="유형 대표 — 빵"),
    Case("T-NAV-002-FUNC-004", kind="정상", input="/locations/",
         expect=["Locations", "Akranes", "Hof", "Höfn", "Reykjavik", "Selfoss", "Vik"],
         why="유형 대표 — 매장 색인(매장 이름도 h1 이다)"),
    Case("T-NAV-002-FUNC-005", kind="정상", input="/locations/reykjavik/", expect=["Reykjavik"],
         why="유형 대표 — 매장"),
    Case("T-NAV-002-FUNC-006", kind="정상", input="/blog/", expect=["Blog"], why="유형 대표 — 블로그 색인"),
    Case("T-NAV-002-FUNC-007", kind="정상", input="/blog/wild-yeast/", expect=["Tracking Wild Yeast"],
         why="유형 대표 — 글"),
    Case("T-NAV-002-FUNC-008", kind="정상", input="/gallery/", expect=["Gallery"], why="유형 대표 — 갤러리"),
    Case("T-NAV-002-FUNC-009", kind="정상", input="/contact-us/", expect=["Contact Us"], why="유형 대표 — 문의"),
    Case("T-NAV-002-FUNC-010", kind="정상", input="/about/", expect=["About"], why="유형 대표 — 일반 페이지"),
]


@pytest.mark.feature("F-NAV-002")
@cases(HEADINGS)
def test_screen_opens_with_its_heading(case, baseline_db, client):
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == 200
    assert texts(response, "h1") == case.expect


MISSING = [
    Case("T-NAV-002-FUNC-011", kind="비정상", input="/home/", expect=404, why="트리의 slug 는 주소가 아니다"),
    Case("T-NAV-002-FUNC-012", kind="비정상", input="/nope/", expect=404, why="없는 경로"),
    Case("T-NAV-002-FUNC-013", kind="비정상", input="/blog/wild-yeast/extra/", expect=404, why="경로가 더 깊다"),
    Case("T-NAV-002-FUNC-014", kind="비정상", input="/Breads/", expect=404, why="주소는 대소문자를 가린다"),
]


@pytest.mark.feature("F-NAV-002")
@cases(MISSING)
def test_unknown_path_is_not_found(case, baseline_db, client):
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == case.expect
