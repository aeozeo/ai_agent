"""F-BREAD-001 빵 목록 — 빵이 원산지 · 종류와 함께 최신 발행순으로 나온다."""
import pytest

from tests.support.cases import Case, cases
from tests.support.factories import BreadFactory
from tests.support.observe import bread_items
from tests.support.states import delete_rows, unpublish

ORDER = ["Bolani", "Black bread", "Bhakri", "Bazin", "Bammy", "Baguette", "Bagel", "Arepa", "Appam", "Anpan",
         "Anadama"]

LIST_ORDER = [
    Case("T-BREAD-001-FUNC-001", kind="정상", input="/breads/", expect=ORDER,
         why="기준 데이터 11건 — 첫 발행 시각 내림차순"),
    Case("T-BREAD-001-FUNC-002", kind="상태", input="/breads/", expect=ORDER[1:],
         setup=lambda: unpublish("/breads/bolani/"), why="발행분만 나온다"),
]


@pytest.mark.feature("F-BREAD-001")
@cases(LIST_ORDER)
def test_bread_list_is_newest_first(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == 200
    assert [item["title"] for item in bread_items(response)] == case.expect


ITEM_META = [
    Case("T-BREAD-001-FUNC-003", kind="정상", input="Bolani", expect=["Origin Afghanistan", "Type Flatbread"],
         why="요청서 '원산지와 종류가 보인다'"),
    Case("T-BREAD-001-FUNC-004", kind="정상", input="Appam",
         expect=["Origin India (Kerala) Sri Lanka", "Type Varies widely"], why="값에 줄바꿈이 든 원산지"),
    Case("T-BREAD-001-FUNC-005", kind="누락", input="T Plain", expect=[],
         setup=lambda: BreadFactory(title="T Plain"), why="원산지 · 종류가 없으면 그 줄이 없다"),
    Case("T-BREAD-001-FUNC-006", kind="상태", input="Bolani", expect=["Type Flatbread"],
         setup=lambda: delete_rows("breads.Country", title="Afghanistan"),
         why="쓰이는 원산지를 지우면 빵은 남고 Origin 줄만 사라진다"),
]


@pytest.mark.feature("F-BREAD-001")
@cases(ITEM_META)
def test_bread_item_shows_origin_and_type(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get("/breads/")
    # Then
    meta = {item["title"]: item["meta"] for item in bread_items(response)}
    assert meta[case.input] == case.expect


ITEMS_BASELINE = [
    Case("T-BREAD-001-REG-001", kind="정상", input="/breads/", expect="screens:bread_items",
         why="전수 — 11건의 이름 · 원산지 · 종류가 기준값과 같다"),
]


@pytest.mark.feature("F-BREAD-001")
@cases(ITEMS_BASELINE)
def test_bread_items_match_baseline(case, baseline_db, client, baseline_store):
    # Given
    name, key = case.expect.split(":")
    # When
    response = client.get(case.input)
    # Then
    assert bread_items(response) == baseline_store(name)[key]
