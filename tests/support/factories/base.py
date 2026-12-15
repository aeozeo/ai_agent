"""Factory 공통 기반 — 페이지를 공개 메서드로 만든다(specs/TEST_STANDARDS.md 5절, FA-7).

모델은 앱 레지스트리에서 이름으로 얻는다. Wagtail 의 import 경로는 판마다 다르기 때문이다.
"""
import datetime

import factory
from django.apps import apps
from factory.django import DjangoModelFactory

from tests.support.states import page_at

# 만든 페이지의 첫 발행 시각. 기준 데이터(2019년)보다 뒤여서 "최신순" 목록의 맨 앞에 온다.
FIRST_PUBLISHED = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)


class PageFactory(DjangoModelFactory):
    """기준 데이터의 색인 페이지 아래에 페이지를 만든다. 기본 상태는 발행됨."""

    class Meta:
        abstract = True

    parent_path = None      # 부모의 화면 경로. 하위 클래스가 정한다
    live = True
    first_published_at = factory.Sequence(lambda n: FIRST_PUBLISHED + datetime.timedelta(minutes=n))

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        parent = page_at(kwargs.pop("parent_path"))
        publish = kwargs.pop("live")
        related = cls._pop_related(kwargs)
        instance = model_class(live=False, **kwargs)
        cls._attach_related(instance, related)
        parent.add_child(instance=instance)
        if publish:
            instance.save_revision().publish()
        return instance

    @classmethod
    def _pop_related(cls, kwargs):
        """모델 필드가 아닌 인자(저자 · 재료 등)를 떼어 낸다."""
        return {}

    @classmethod
    def _attach_related(cls, instance, related):
        """떼어 낸 인자로 딸린 행을 붙인다(저장 전)."""


def find_or_create(model, **natural_key):
    """참조 데이터는 자연 키로 찾고 없을 때만 만든다(FA-6, 5.3절)."""
    row, _ = apps.get_model(model).objects.get_or_create(**natural_key)
    return row
