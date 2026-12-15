"""F-BLOG-001 글 목록과 순서 — 발행된 글이 최신순으로 나온다."""
import datetime

import pytest

from tests.support.cases import Case, cases
from tests.support.factories import BlogPostFactory
from tests.support.observe import blog_cards, texts, visible_text
from tests.support.states import unpublish, unpublish_children

ORDER = ["The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses",
         "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Tracking Wild Yeast"]
SAME_DAY = datetime.date(2019, 2, 20)

LIST_ORDER = [
    Case("T-BLOG-001-FUNC-001", kind="정상", input="/blog/", expect=ORDER,
         why="요청서 '순서가 그대로' — 발행일 내림차순 6건"),
    Case("T-BLOG-001-FUNC-002", kind="비정상", input="/blog/?page=2", expect=ORDER,
         why="페이지 나눔이 없다 — page 값은 무시된다"),
    Case("T-BLOG-001-FUNC-003", kind="상태", input="/blog/", expect=ORDER[:1] + ORDER[2:],
         setup=lambda: unpublish("/blog/desserts-benefits/"), why="발행분만 나오고 나머지 순서는 유지된다"),
    Case("T-BLOG-001-FUNC-004", kind="누락", input="/blog/", expect=ORDER + ["T Undated"],
         setup=lambda: BlogPostFactory(title="T Undated", date_published=None),
         why="발행일이 없는 글은 맨 끝에 온다(SQLite 의 null 정렬)"),
]


@pytest.mark.feature("F-BLOG-001")
@cases(LIST_ORDER)
def test_blog_list_is_newest_first(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == 200
    assert texts(response, ".blog-list-title") == case.expect


CARD_FOOTERS = [
    Case("T-BLOG-001-FUNC-005", kind="정상", input="The Great Icelandic Baking Show",
         expect="March 21, 2019 by Lightnin' Hopkins", why="카드의 날짜와 저자 줄"),
    Case("T-BLOG-001-FUNC-006", kind="정상", input="The Joy of (Baking) Soda",
         expect="Feb. 8, 2019 by Lightnin' Hopkins, Roberta Johnson", why="저자가 둘이면 지정한 순서로 나온다"),
    Case("T-BLOG-001-FUNC-007", kind="누락", input="T Undated", expect="Roberta Johnson",
         setup=lambda: BlogPostFactory(title="T Undated", date_published=None, authors=("Roberta Johnson",)),
         why="발행일이 없으면 날짜와 'by' 없이 저자만 나온다"),
]


@pytest.mark.feature("F-BLOG-001")
@cases(CARD_FOOTERS)
def test_blog_card_shows_date_and_authors(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get("/blog/")
    # Then
    footers = {card["title"]: card["footer"] for card in blog_cards(response)}
    assert footers[case.input] == case.expect


SAME_DAY_POSTS = [
    Case("T-BLOG-001-FUNC-008", kind="경계", input="/blog/",
         expect=ORDER[:2] + ["T Same Day A", "T Same Day B"] + ORDER[2:],
         setup=lambda: [BlogPostFactory(title="T Same Day A", date_published=SAME_DAY),
                        BlogPostFactory(title="T Same Day B", date_published=SAME_DAY)],
         why="발행일이 같은 두 글은 제 날짜 자리에 붙어 나온다(둘 사이의 순서는 규칙이 없다)"),
]


@pytest.mark.feature("F-BLOG-001")
@cases(SAME_DAY_POSTS)
def test_same_day_posts_sit_together(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get(case.input)
    # Then — 동률인 두 글은 집합으로만 견준다
    titles = texts(response, ".blog-list-title")
    assert titles[:2] + sorted(titles[2:4]) + titles[4:] == case.expect


EMPTY_LIST = [
    Case("T-BLOG-001-FUNC-009", kind="상태", input="/blog/",
         expect="Oh, snap. Looks like we were too busy baking to write any blog posts. Sorry.",
         setup=lambda: unpublish_children("/blog/"), why="0건 — 안내 문구가 나온다"),
]


@pytest.mark.feature("F-BLOG-001")
@cases(EMPTY_LIST)
def test_blog_list_without_posts_says_so(case, baseline_db, client):
    # Given
    case.arrange()
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == 200
    assert texts(response, ".blog-list-title") == []
    assert case.expect in visible_text(response)


CARDS_BASELINE = [
    Case("T-BLOG-001-REG-001", kind="정상", input="/blog/", expect="screens:blog_cards",
         why="전수 — 카드 6장의 제목 · 소개 · 날짜와 저자 줄이 기준값과 같다"),
]


@pytest.mark.feature("F-BLOG-001")
@cases(CARDS_BASELINE)
def test_blog_cards_match_baseline(case, baseline_db, client, baseline_store):
    # Given
    name, key = case.expect.split(":")
    # When
    response = client.get(case.input)
    # Then
    assert blog_cards(response) == baseline_store(name)[key]
