"""F-DATA-001 페이지 보존 · F-DATA-002 이미지 보존 — 판을 올린 뒤에도 그대로다.

견주는 것: 페이지 31행의 공통 값 · 유형 고유 값(본문은 파싱한 값) · 트리 / 이미지 37행의 값 · 컬렉션별 수 ·
원본 파일의 해시. 렌디션처럼 화면을 열면 늘어나는 것은 견주지 않는다. 대조 범위의 나머지는 D6 결정 대기다.
"""
import collections

import pytest

from tests.support.baseline import diff, places
from tests.support.cases import Case, cases
from tests.support.observe import crawl
from tests.support.states import delete_page, overwrite_page_row

MATCHES_BASELINE = [
    Case("T-DATA-001-REG-001", kind="정상", input="pages", expect=[],
         why="요청서 '페이지가 그대로' — 31행의 값이 기준값과 같다(수만 같고 내용이 다른 경우를 잡는다)"),
    Case("T-DATA-001-REG-002", kind="상태", input="pages", expect=[], setup=crawl,
         why="모든 화면을 한 번씩 연 뒤에도 페이지 값은 같다 — 방문만으로 바뀌는 표가 대조를 흔들지 않는다"),
    Case("T-DATA-002-REG-001", kind="정상", input="images", expect=[],
         why="요청서 '이미지가 그대로' — 37행의 값과 원본 파일의 해시가 기준값과 같다"),
    Case("T-DATA-002-REG-002", kind="상태", input="images", expect=[], setup=crawl,
         why="모든 화면을 연 뒤에도 이미지 행과 원본 파일은 같다 — 늘어나는 것은 렌디션뿐이다"),
]


@pytest.mark.feature("F-DATA-001", "F-DATA-002")
@cases(MATCHES_BASELINE)
def test_stored_data_matches_baseline(case, baseline_db, client, baseline_store, db_snapshot):
    # Given
    case.arrange(client)
    # When
    now = db_snapshot[case.input]()
    # Then
    assert diff(baseline_store(case.input), now) == case.expect


PAGE_COUNTS = [
    Case("T-DATA-001-FUNC-001", kind="정상", input="pages",
         expect={"count": 31, "live": 31, "locales": ["en"],
                 "types": {"wagtailcore.page": 1, "base.homepage": 1, "breads.breadsindexpage": 1,
                           "breads.breadpage": 11, "locations.locationsindexpage": 1,
                           "locations.locationpage": 6, "blog.blogindexpage": 1, "blog.blogpage": 6,
                           "base.gallerypage": 1, "base.formpage": 1, "base.standardpage": 1}},
         why="페이지 31행(Root 1 + 사이트 30), 전부 발행, 로케일 en, 유형 11종의 수"),
]


@pytest.mark.feature("F-DATA-001")
@cases(PAGE_COUNTS)
def test_page_counts_by_type(case, baseline_db, db_snapshot):
    # When
    rows = db_snapshot[case.input]()["rows"].values()
    # Then
    assert {"count": len(rows),
            "live": sum(row["live"] for row in rows),
            "locales": sorted({row["locale"] for row in rows}),
            "types": dict(collections.Counter(row["type"] for row in rows))} == case.expect


TREE = [
    Case("T-DATA-001-FUNC-002", kind="정상", input="pages", expect=[],
         why="트리 무결성 — 기록된 자식 수와 실제 자식 수가 모든 행에서 같다"),
]


@pytest.mark.feature("F-DATA-001")
@cases(TREE)
def test_page_tree_is_consistent(case, baseline_db, db_snapshot):
    # When
    rows = db_snapshot[case.input]()["rows"]
    # Then
    assert [pk for pk, row in rows.items() if row["numchild"] != row["children"]] == case.expect


IMAGE_COUNTS = [
    Case("T-DATA-002-FUNC-001", kind="정상", input="images",
         expect={"count": 37, "collections": {"Root": 6, "Bakeries": 11, "BreadPage Images": 13, "Other": 7}},
         why="이미지 37행, 컬렉션 4개의 수"),
]


@pytest.mark.feature("F-DATA-002")
@cases(IMAGE_COUNTS)
def test_image_counts_by_collection(case, baseline_db, db_snapshot):
    # When
    now = db_snapshot[case.input]()
    # Then
    assert {"count": now["count"], "collections": now["collections"]} == case.expect


TAMPERED = [
    Case("T-DATA-001-FUNC-003", kind="비정상", input="pages", expect=["rows.62.title"],
         setup=lambda hide: overwrite_page_row("/blog/wild-yeast/", title="T Changed"),
         why="한 행의 제목만 바꾸면 그 행이 불일치로 보고된다 — 대조가 차이를 실제로 잡는다"),
    Case("T-DATA-001-FUNC-004", kind="누락", input="pages",
         expect=["count", "rows.61.children", "rows.61.numchild", "rows.62"],
         setup=lambda hide: delete_page("/blog/wild-yeast/"),
         why="페이지 1개를 지우면 수와 빠진 id, 부모의 자식 수가 보고된다"),
    Case("T-DATA-002-FUNC-002", kind="누락", input="images", expect=["rows.39.sha256"],
         setup=lambda hide: hide("original_images/Sourdough_rye_with_walnuts.jpg"),
         why="행은 있는데 원본 파일이 없으면 그 이미지가 보고된다"),
]


@pytest.mark.feature("F-DATA-001", "F-DATA-002")
@cases(TAMPERED)
def test_differences_from_baseline_are_reported(case, baseline_db, baseline_store, db_snapshot, hide_media_file):
    # Given — 복사본을 일부러 바꾼다(행을 고치거나 지우거나, 원본 파일을 치운다)
    case.arrange(hide_media_file)
    # When
    differences = diff(baseline_store(case.input), db_snapshot[case.input]())
    # Then
    assert places(differences) == case.expect
