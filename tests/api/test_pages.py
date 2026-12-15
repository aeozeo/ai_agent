"""F-API-001 페이지 목록 · F-API-002 페이지 상세 — 항목 이름과 값이 그대로다.

URL 값(detail_url · html_url)은 호스트를 뗀 경로로 견준다. 호스트는 요청 주소가 아니라 Site 레코드에서
나오고(체크리스트 ⚠9), 그 값으로 잠글지는 D7 결정 대기다.
"""
import pytest

from tests.support.baseline import diff
from tests.support.cases import Case, cases
from tests.support.observe import api_get, without_hosts
from tests.support.states import unpublish

FIRST_20 = [60, 3, 34, 35, 36, 37, 39, 40, 42, 49, 53, 57, 59, 63, 64, 65, 66, 67, 78, 79]
LAST_10 = [61, 62, 68, 72, 73, 74, 77, 70, 69, 76]

LIST_IDS = [
    Case("T-API-001-FUNC-001", kind="정상", input="/api/v2/pages/", expect={"total": 30, "ids": FIRST_20},
         why="요청서 '/api/v2/pages/' — 전체 30건, 기본 20건이 트리순"),
    Case("T-API-001-FUNC-002", kind="경계", input="/api/v2/pages/?offset=20", expect={"total": 30, "ids": LAST_10},
         why="기본 쪽 크기 20의 바로 다음 — 나머지 10건"),
    Case("T-API-001-FUNC-003", kind="상태", input="/api/v2/pages/?offset=20",
         expect={"total": 29, "ids": LAST_10[:1] + LAST_10[2:]}, setup=lambda: unpublish("/blog/wild-yeast/"),
         why="발행분만 나온다 — 미발행한 글(62)이 빠진다"),
]


@pytest.mark.feature("F-API-001")
@cases(LIST_IDS)
def test_page_list_returns_published_pages(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    status, body = api_get(client, case.input)
    # Then
    assert status == 200
    assert {"total": body["meta"]["total_count"], "ids": [item["id"] for item in body["items"]]} == case.expect


FIRST_ITEM = [
    Case("T-API-001-FUNC-004", kind="정상", input="/api/v2/pages/",
         expect={"id": 60, "title": "Welcome to the Wagtail Bakery!",
                 "meta": {"type": "base.HomePage", "detail_url": "/api/v2/pages/60/", "html_url": "/",
                          "slug": "home", "first_published_at": "2019-02-10T16:24:31.388000Z", "locale": "en"}},
         why="값 대조의 표본 — 항목 키 3개와 meta 키 6개"),
]


@pytest.mark.feature("F-API-001")
@cases(FIRST_ITEM)
def test_page_list_item_has_names_and_values(case, baseline_db, client):
    # When
    status, body = api_get(client, case.input)
    # Then
    assert status == 200
    assert body["items"][0] == case.expect


LIST_BASELINE = [
    Case("T-API-001-REG-001", kind="정상", input={"first": "/api/v2/pages/", "rest": "/api/v2/pages/?offset=20"},
         expect="api_pages:list", why="전수 — 목록 응답 전체(30건의 항목 이름과 값)가 기준값과 같다"),
]


@pytest.mark.feature("F-API-001")
@cases(LIST_BASELINE)
def test_page_list_matches_baseline(case, baseline_db, client, baseline_store):
    # Given
    name, key = case.expect.split(":")
    # When
    responses = {part: client.get(url) for part, url in case.input.items()}
    # Then
    assert {part: r["Content-Type"] for part, r in responses.items()} == dict.fromkeys(case.input, "application/json")
    assert diff(baseline_store(name)[key], {part: without_hosts(r.json()) for part, r in responses.items()}) == []


DETAIL_BASELINE = [
    Case("T-API-002-REG-001", kind="정상", input="/api/v2/pages/%s/", expect="api_pages:detail",
         why="전수 — 30개 id 의 상세 응답 전체가 기준값과 같다"),
]


@pytest.mark.feature("F-API-002")
@cases(DETAIL_BASELINE)
def test_page_details_match_baseline(case, baseline_db, client, baseline_store):
    # Given
    name, key = case.expect.split(":")
    expected = baseline_store(name)[key]
    # When
    found = {pk: api_get(client, case.input % pk) for pk in expected}
    # Then
    assert {pk: status for pk, (status, _) in found.items()} == dict.fromkeys(expected, 200)
    assert diff(expected, {pk: body for pk, (_, body) in found.items()}) == []


PARENT = {"id": 61, "title": "Blog",
          "meta": {"type": "blog.BlogIndexPage", "detail_url": "/api/v2/pages/61/", "html_url": "/blog/"}}

DETAIL_PARENT = [
    Case("T-API-002-FUNC-001", kind="경계", input="/api/v2/pages/60/", expect=None, why="부모가 없는 페이지(홈)"),
    Case("T-API-002-FUNC-002", kind="정상", input="/api/v2/pages/62/", expect=PARENT,
         why="상세에는 부모의 id · 제목 · 주소가 딸려 나온다"),
]


@pytest.mark.feature("F-API-002")
@cases(DETAIL_PARENT)
def test_page_detail_names_its_parent(case, baseline_db, client):
    # When
    status, body = api_get(client, case.input)
    # Then
    assert status == 200
    assert body["meta"]["parent"] == case.expect


NOT_FOUND = {"message": "No Page matches the given query."}

DETAIL_ERRORS = [
    Case("T-API-002-FUNC-003", kind="비정상", input="/api/v2/pages/1/", expect=(404, NOT_FOUND),
         why="사이트 밖의 페이지(Root)"),
    Case("T-API-002-FUNC-004", kind="비정상", input="/api/v2/pages/99999/", expect=(404, NOT_FOUND), why="없는 id"),
    Case("T-API-002-FUNC-005", kind="비정상", input="/api/v2/pages/abc/", expect=(404, None),
         why="숫자가 아닌 id — JSON 이 아닌 404"),
]


@pytest.mark.feature("F-API-002")
@cases(DETAIL_ERRORS)
def test_page_detail_rejects_unknown_ids(case, baseline_db, client):
    # When
    found = api_get(client, case.input)
    # Then
    assert found == case.expect


NO_SLASH = [
    Case("T-API-002-FUNC-006", kind="경계", input="/api/v2/pages/60", expect=(301, "/api/v2/pages/60/"),
         why="끝 슬래시가 없으면 붙인 주소로 보낸다"),
]


@pytest.mark.feature("F-API-002")
@cases(NO_SLASH)
def test_page_detail_without_slash_redirects(case, baseline_db, client):
    # When
    response = client.get(case.input)
    # Then
    assert (response.status_code, response["Location"]) == case.expect
