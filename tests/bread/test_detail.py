"""F-BREAD-002 빵 상세 — 이름 · 원산지 · 종류 · 재료."""
import pytest

from tests.support.cases import Case, cases
from tests.support.factories import BreadFactory
from tests.support.observe import texts
from tests.support.states import unpublish


def bread(name, origin, kind):
    return {"h1": [name], "meta": ["Origin " + origin, "Type " + kind]}


DETAILS = [
    Case("T-BREAD-002-FUNC-001", kind="정상", input="/breads/bolani/",
         expect=bread("Bolani", "Afghanistan", "Flatbread"), why="전수 11건 가운데 1"),
    Case("T-BREAD-002-FUNC-002", kind="정상", input="/breads/black-bread/",
         expect=bread("Black bread", "Scandinavia", "Rye bread"), why="전수 11건 가운데 2"),
    Case("T-BREAD-002-FUNC-003", kind="정상", input="/breads/bhakri/",
         expect=bread("Bhakri", "India Pakistan", "Unleavened Flatbread"), why="전수 11건 가운데 3 — 줄바꿈이 든 원산지"),
    Case("T-BREAD-002-FUNC-004", kind="정상", input="/breads/bazin/",
         expect=bread("Bazin", "Libya", "Unleavened bread"), why="전수 11건 가운데 4"),
    Case("T-BREAD-002-FUNC-005", kind="정상", input="/breads/bammy/",
         expect=bread("Bammy", "Jamaica", "Flatbread"), why="전수 11건 가운데 5"),
    Case("T-BREAD-002-FUNC-006", kind="정상", input="/breads/baguette-french-stick-french-bread/",
         expect=bread("Baguette", "France", "Yeast bread"), why="전수 11건 가운데 6 — 이름과 slug 가 다르다"),
    Case("T-BREAD-002-FUNC-007", kind="정상", input="/breads/bagel/",
         expect=bread("Bagel", "Polish/Ashkenazi Jewish", "Yeast bread"), why="전수 11건 가운데 7"),
    Case("T-BREAD-002-FUNC-008", kind="정상", input="/breads/arepa/",
         expect=bread("Arepa", "South America (Northern)", "Cornbread"), why="전수 11건 가운데 8"),
    Case("T-BREAD-002-FUNC-009", kind="정상", input="/breads/appam-hoppers/",
         expect=bread("Appam", "India (Kerala) Sri Lanka", "Varies widely"), why="전수 11건 가운데 9"),
    Case("T-BREAD-002-FUNC-010", kind="정상", input="/breads/anpan/",
         expect=bread("Anpan", "Japan", "Sweet bun"), why="전수 11건 가운데 10"),
    Case("T-BREAD-002-FUNC-011", kind="정상", input="/breads/anadama-bread/",
         expect=bread("Anadama", "United States (New England)", "Yeast bread"), why="전수 11건 가운데 11"),
    Case("T-BREAD-002-FUNC-012", kind="누락", input="/breads/t-plain/", expect={"h1": ["T Plain"], "meta": []},
         setup=lambda: BreadFactory(title="T Plain", slug="t-plain"),
         why="원산지 · 종류가 없으면 그 항목이 숨는다"),
]


@pytest.mark.feature("F-BREAD-002")
@cases(DETAILS)
def test_bread_detail_shows_origin_and_type(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == 200
    assert {"h1": texts(response, "h1"), "meta": texts(response, ".bread-meta > li")} == case.expect


INGREDIENTS = [
    Case("T-BREAD-002-FUNC-013", kind="상태", input="/breads/t-seeded/",
         expect={"headings": ["Ingredients"], "names": ["T Flour", "T Salt"]},
         setup=lambda: BreadFactory(slug="t-seeded", ingredients=("T Flour", "T Salt")),
         why="재료를 연결한 빵 — 기준 데이터에 없는 상태"),
]


@pytest.mark.feature("F-BREAD-002")
@cases(INGREDIENTS)
def test_bread_detail_lists_ingredients(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get(case.input)
    # Then — 재료 사이의 순서는 규칙이 없어 집합으로 견준다
    assert texts(response, ".bread-meta h4") == case.expect["headings"]
    assert sorted(texts(response, ".bread-meta > li > ul > li")) == case.expect["names"]


UNPUBLISHED = [
    Case("T-BREAD-002-FUNC-014", kind="상태", input="/breads/bolani/", expect=404,
         setup=lambda: unpublish("/breads/bolani/"), why="발행분만 열린다"),
]


@pytest.mark.feature("F-BREAD-002")
@cases(UNPUBLISHED)
def test_unpublished_bread_is_not_served(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == case.expect
