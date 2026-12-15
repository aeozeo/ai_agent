"""F-SEARCH-002 검색 결과 · F-SEARCH-003 검색 범위.

결과는 "반드시 들어 있어야 하는 항목"으로만 견준다. 레거시 결과에는 오탐이 섞여 있고(체크리스트 ⚠2),
전체 일치로 잠글지는 D4 결정 대기다.
"""
import pytest

from tests.support.cases import Case, cases
from tests.support.observe import search_results, texts, visible_text
from tests.support.states import unpublish

ICELAND = [["Blog post", "The Great Icelandic Baking Show"], ["Location", "Akranes"], ["Location", "Hof"],
           ["Location", "Höfn"], ["Location", "Reykjavik"], ["Location", "Selfoss"], ["Location", "Vik"]]

FOUND = [
    Case("T-SEARCH-002-FUNC-001", kind="정상", input="sourdough",
         expect=[["Blog post", "The Greatest Thing Since Sliced Bread"]], why="글 — 본문에서 찾는다"),
    Case("T-SEARCH-002-FUNC-002", kind="정상", input="Anadama", expect=[["Bread", "Anadama"]],
         why="빵 — 제목에서 찾는다"),
    Case("T-SEARCH-002-FUNC-003", kind="정상", input="Reykjavik", expect=[["Location", "Reykjavik"]],
         why="매장 — 제목에서 찾는다"),
    Case("T-SEARCH-002-FUNC-004", kind="정상", input="Laugavegur", expect=[["Location", "Reykjavik"]],
         why="매장 — 주소에서 찾는다"),
    Case("T-SEARCH-002-FUNC-005", kind="정상", input="Iceland", expect=ICELAND, why="유형이 섞인 결과 — 매장 6 + 글 1"),
    Case("T-SEARCH-002-FUNC-006", kind="정상", input="BREAD", expect=[["Bread", "Black bread"]],
         why="대소문자를 가리지 않고, 문구에는 입력 그대로 나온다"),
    Case("T-SEARCH-002-FUNC-007", kind="정상", input="Höfn", expect=[["Location", "Höfn"]], why="발음 부호가 든 검색어"),
    Case("T-SEARCH-002-FUNC-008", kind="정상", input="hofn", expect=[["Location", "Höfn"]],
         why="발음 부호 없이 쳐도 찾는다"),
    Case("T-SEARCH-002-FUNC-009", kind="정상", input="Skagabraut", expect=[["Location", "Akranes"]],
         also=["F-SEARCH-003"], why="검색 범위 — 매장은 주소도 색인된다"),
]


@pytest.mark.feature("F-SEARCH-002")
@cases(FOUND)
def test_search_finds_matching_pages(case, baseline_db, client):
    # When
    response = client.get("/search/", {"q": case.input})
    # Then — 유형 표지와 제목이 결과에 들어 있다
    assert response.status_code == 200
    assert texts(response, "h1") == ["Search results"]
    assert "You searched for “%s”" % case.input in visible_text(response)
    results = search_results(response)
    assert [row for row in case.expect if row not in results] == []


UNPUBLISHED = [
    Case("T-SEARCH-002-FUNC-010", kind="상태", input="Tracking Wild Yeast",
         expect=["Blog post", "Tracking Wild Yeast"], setup=lambda: unpublish("/blog/wild-yeast/"),
         why="발행분만 나온다 — 미발행 뒤에는 제목으로 찾아도 없다"),
]


@pytest.mark.feature("F-SEARCH-002")
@cases(UNPUBLISHED)
def test_unpublished_page_is_not_in_results(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get("/search/", {"q": case.input})
    # Then
    assert response.status_code == 200
    assert case.expect not in search_results(response)


NOT_INDEXED = [
    Case("T-SEARCH-003-FUNC-001", kind="비정상", input="Japan", expect=[], why="범위 밖 — 원산지는 색인되지 않는다"),
    Case("T-SEARCH-003-FUNC-002", kind="비정상", input="Flatbread", expect=[], why="범위 밖 — 종류는 색인되지 않는다"),
    Case("T-SEARCH-003-FUNC-003", kind="비정상", input="Johnson", expect=[], why="범위 밖 — 저자 이름은 색인되지 않는다"),
    Case("T-SEARCH-003-FUNC-004", kind="경계", input="brea", expect=[], why="부분 단어로는 찾지 못한다"),
    Case("T-SEARCH-003-FUNC-005", kind="경계", input="circus", expect=[], why="어간 일치가 없다(circuses 를 찾지 못한다)"),
]


@pytest.mark.feature("F-SEARCH-003")
@cases(NOT_INDEXED)
def test_terms_outside_the_index_find_nothing(case, baseline_db, client):
    # When
    response = client.get("/search/", {"q": case.input})
    # Then
    assert response.status_code == 200
    assert search_results(response) == case.expect
    assert "No results found" in visible_text(response)


OTHER_TYPES = [
    Case("T-SEARCH-003-FUNC-006", kind="비정상", input="about", expect="About",
         why="범위 밖 — 일반 페이지는 검색 대상 유형이 아니다"),
    Case("T-SEARCH-003-FUNC-007", kind="비정상", input="gallery", expect="Gallery",
         why="범위 밖 — 갤러리는 검색 대상 유형이 아니다"),
]


@pytest.mark.feature("F-SEARCH-003")
@cases(OTHER_TYPES)
def test_other_page_types_are_not_searched(case, baseline_db, client):
    # When
    response = client.get("/search/", {"q": case.input})
    # Then
    assert response.status_code == 200
    assert case.expect not in [title for _, title in search_results(response)]
