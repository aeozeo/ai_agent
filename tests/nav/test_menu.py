"""F-NAV-001 위 메뉴 항목 — 모든 화면에서 같은 메뉴 6개가 같은 순서로 보인다."""
import pytest

from tests.support.cases import Case, cases
from tests.support.observe import links
from tests.support.states import hide_from_menu, unpublish

MENU = [["Breads", "/breads/"], ["Locations", "/locations/"], ["Blog", "/blog/"],
        ["Gallery", "/gallery/"], ["Contact Us", "/contact-us/"], ["About", "/about/"]]

MENU_ON_SCREENS = [
    Case("T-NAV-001-FUNC-001", kind="정상", input="/", expect=MENU,
         why="요청서 문장 그대로 — 메뉴 6개와 순서"),
    Case("T-NAV-001-FUNC-002", kind="정상", input="/breads/bolani/", expect=MENU,
         why="메뉴는 모든 화면 공통 — 상세 화면"),
    Case("T-NAV-001-FUNC-003", kind="정상", input="/search/?q=x", expect=MENU,
         why="메뉴는 모든 화면 공통 — 페이지가 아닌 검색 화면"),
    Case("T-NAV-001-FUNC-004", kind="정상", input="/blog/tags/yeast/", expect=MENU,
         why="메뉴는 모든 화면 공통 — 태그 화면"),
    Case("T-NAV-001-FUNC-005", kind="상태", input="/", expect=MENU[:5],
         setup=lambda: hide_from_menu("/about/"), why="메뉴 표시를 끈 페이지는 빠진다"),
    Case("T-NAV-001-FUNC-006", kind="상태", input="/", expect=MENU[:2] + MENU[3:],
         setup=lambda: unpublish("/blog/"), why="발행분만 나온다"),
    Case("T-NAV-001-FUNC-008", kind="상태", input="/about/", expect=MENU[:5],
         setup=lambda: hide_from_menu("/about/"), why="메뉴에서 빠진 화면도 열리고, 거기서도 메뉴는 5개다"),
]


@pytest.mark.feature("F-NAV-001")
@cases(MENU_ON_SCREENS)
def test_menu_shows_sections_in_order(case, baseline_db, client):
    # Given — 기준 데이터(+ 사례가 바꾼 상태)
    case.arrange()
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == 200
    assert links(response, "#main-navigation ul.nav > li > a") == case.expect


LOGO = [
    Case("T-NAV-001-FUNC-007", kind="정상", input="/breads/", expect=[["The Wagtail Bakery", "/"]],
         why="로고는 홈으로 간다"),
]


@pytest.mark.feature("F-NAV-001")
@cases(LOGO)
def test_logo_links_home(case, baseline_db, client):
    # When
    response = client.get(case.input)
    # Then
    assert links(response, "a.logo") == case.expect

