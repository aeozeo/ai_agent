"""F-BLOG-002 태그 목록 · F-BLOG-003 태그별 글."""
import pytest

from tests.support.cases import Case, cases
from tests.support.observe import links, texts, visible_text
from tests.support.states import unpublish

TAGS = ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"]


def tag_links(names):
    return [[name, "/blog/tags/" + name] for name in names]


TAG_LIST = [
    Case("T-BLOG-002-FUNC-001", kind="정상", input="/blog/", expect=tag_links(TAGS),
         why="발행 글에 달린 태그 8개가 이름순으로 나온다(글 없는 태그 5개는 없다)"),
    Case("T-BLOG-002-FUNC-002", kind="상태", input="/blog/", expect=tag_links(TAGS[:1] + TAGS[2:]),
         setup=lambda: unpublish("/blog/desserts-benefits/"), why="그 글에만 있던 태그(dessert)가 사라진다"),
]


@pytest.mark.feature("F-BLOG-002")
@cases(TAG_LIST)
def test_tag_list_shows_tags_in_use(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get(case.input)
    # Then
    assert links(response, "ul.blog-tags a") == case.expect


TAG_PAGES = [
    Case("T-BLOG-003-FUNC-001", kind="정상", input="yeast",
         expect=["Bread and Circuses", "The Joy of (Baking) Soda", "Tracking Wild Yeast"],
         why="요청서 '태그를 누르면 그 태그의 글만' — 글이 가장 많은 태그"),
    Case("T-BLOG-003-FUNC-002", kind="정상", input="fermentation",
         expect=["The Great Icelandic Baking Show", "Tracking Wild Yeast"], why="글 2건 태그"),
    Case("T-BLOG-003-FUNC-003", kind="정상", input="grain",
         expect=["The Great Icelandic Baking Show", "The Joy of (Baking) Soda"], why="글 2건 태그"),
    Case("T-BLOG-003-FUNC-004", kind="경계", input="dessert", expect=["Desserts with Benefits"], why="글 1건 태그"),
    Case("T-BLOG-003-FUNC-005", kind="경계", input="fire", expect=["Bread and Circuses"], why="글 1건 태그"),
    Case("T-BLOG-003-FUNC-006", kind="경계", input="baking", expect=["The Greatest Thing Since Sliced Bread"],
         why="글 1건 태그"),
    Case("T-BLOG-003-FUNC-007", kind="경계", input="soda", expect=["The Joy of (Baking) Soda"], why="글 1건 태그"),
    Case("T-BLOG-003-FUNC-008", kind="경계", input="sandwich", expect=["The Greatest Thing Since Sliced Bread"],
         why="글 1건 태그"),
    Case("T-BLOG-003-FUNC-009", kind="상태", input="yeast",
         expect=["Bread and Circuses", "The Joy of (Baking) Soda"],
         setup=lambda: unpublish("/blog/wild-yeast/"), why="발행분만 나온다"),
    Case("T-BLOG-003-FUNC-010", kind="상태", input="pie", expect=[], why="글 없는 태그 — 0건이어도 200"),
]


@pytest.mark.feature("F-BLOG-003")
@cases(TAG_PAGES)
def test_tag_page_shows_only_tagged_posts(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get("/blog/tags/%s/" % case.input)
    # Then — 순서는 견주지 않는다(체크리스트 ⚠6 결정 대기). 글의 집합만 본다
    assert response.status_code == 200
    assert texts(response, "span.outline") == [case.input]
    assert sorted(texts(response, ".blog-list-title")) == case.expect


EMPTY_TAG = [
    Case("T-BLOG-003-FUNC-011", kind="상태", input="/blog/tags/pie/",
         expect="Oh, snap. Looks like we were too busy baking to write any blog posts. Sorry.",
         why="글 없는 태그 — 안내 문구가 나온다"),
]


@pytest.mark.feature("F-BLOG-003")
@cases(EMPTY_TAG)
def test_tag_page_without_posts_says_so(case, baseline_db, client):
    # When
    response = client.get(case.input)
    # Then
    assert case.expect in visible_text(response)
