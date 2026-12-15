"""F-NAV-003 좁은 화면 ☰ 단추 — 서버가 내보내는 마크업까지만 검증한다.

누르면 펼쳐지는 동작은 브라우저가 있어야 관측된다(체크리스트 D8 — 결정 대기).
"""
import pytest

from tests.support.cases import Case, cases
from tests.support.observe import attributes, links

TOGGLE = [
    Case("T-NAV-003-FUNC-001", kind="정상", input="/",
         expect={"button": [{"data-toggle": "collapse", "data-target": "#main-navigation",
                             "aria-label": "Mobile menu"}], "menu_links": 6},
         why="서버 쪽에서 가능한 최소 검증 — 단추가 있고 메뉴를 가리킨다"),
]


@pytest.mark.feature("F-NAV-003")
@cases(TOGGLE)
def test_toggle_button_points_at_menu(case, baseline_db, client):
    # When
    response = client.get(case.input)
    # Then — 단추의 대상(data-target)이 메뉴 6개를 담은 요소다
    button = attributes(response, "button.navbar-toggle", ["data-toggle", "data-target", "aria-label"])
    assert button == case.expect["button"]
    assert len(links(response, button[0]["data-target"] + " ul.nav > li > a")) == case.expect["menu_links"]
