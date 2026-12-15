"""도메인 데이터 Factory — 모델 하나에 Factory 하나(specs/TEST_STANDARDS.md 5절).

만든 값은 기준 데이터와 구별된다: 제목은 "T ", slug 는 "t-" 로 시작한다(FA-5).
"""
import datetime

import factory
from django.apps import apps

from tests.support.factories.base import PageFactory, find_or_create


class BlogPostFactory(PageFactory):
    """블로그 색인 아래의 글. 저자는 이름("이름 성")으로 찾고 없으면 만든다."""

    class Meta:
        model = "blog.BlogPage"

    parent_path = "/blog/"
    title = factory.Sequence(lambda n: "T Post %03d" % n)
    slug = factory.Sequence(lambda n: "t-post-%03d" % n)
    introduction = "T introduction"
    date_published = datetime.date(2020, 1, 1)   # 정렬에 쓰이는 값은 명시한다(FA-4)
    authors = ("T Author",)

    @classmethod
    def _pop_related(cls, kwargs):
        return {"authors": kwargs.pop("authors")}

    @classmethod
    def _attach_related(cls, instance, related):
        link = apps.get_model("blog", "BlogPeopleRelationship")
        for name in related["authors"]:
            first, _, last = name.partition(" ")
            person = find_or_create("base.People", first_name=first, last_name=last,
                                    defaults={"job_title": "T Baker"})
            instance.blog_person_relationship.add(link(people=person))


class BreadFactory(PageFactory):
    """빵 색인 아래의 빵. 원산지 · 종류는 기본이 없음, 재료는 이름으로 찾고 없으면 만든다."""

    class Meta:
        model = "breads.BreadPage"

    parent_path = "/breads/"
    title = factory.Sequence(lambda n: "T Bread %03d" % n)
    slug = factory.Sequence(lambda n: "t-bread-%03d" % n)
    introduction = "T introduction"
    ingredients = ()

    @classmethod
    def _pop_related(cls, kwargs):
        return {"ingredients": kwargs.pop("ingredients")}

    @classmethod
    def _attach_related(cls, instance, related):
        instance.ingredients = [find_or_create("breads.BreadIngredient", name=name)
                                for name in related["ingredients"]]


class LocationFactory(PageFactory):
    """매장 색인 아래의 매장. 영업시간 행은 기본이 없음."""

    class Meta:
        model = "locations.LocationPage"

    parent_path = "/locations/"
    title = factory.Sequence(lambda n: "T Location %03d" % n)
    slug = factory.Sequence(lambda n: "t-location-%03d" % n)
    introduction = "T introduction"
    address = "1 T Street\nT Town"
    lat_long = "64.1,-21.9"


ALL = (BlogPostFactory, BreadFactory, LocationFactory)


def reset_sequences():
    """일련번호를 처음으로 돌린다 — 실행 순서와 무관하게 같은 값이 나온다."""
    for item in ALL:
        item.reset_sequence(0)
