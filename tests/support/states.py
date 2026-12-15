"""기존 데이터의 상태 바꾸기 — 만들기는 Factory, 바꾸기는 여기(specs/TEST_STANDARDS.md FA-8).

페이지는 화면 경로("/blog/wild-yeast/")로 찾고 공개 메서드로만 다룬다.
바꾼 것은 테스트의 트랜잭션과 함께 되돌아간다.
"""
from django.apps import apps


def page_at(path):
    """화면 경로의 페이지(구체 유형)."""
    site = apps.get_model("wagtailcore", "Site").objects.get(is_default_site=True)
    url_path = site.root_page.url_path.rstrip("/") + path
    return apps.get_model("wagtailcore", "Page").objects.get(url_path=url_path).specific


def unpublish(*paths):
    """페이지를 미발행으로 돌린다."""
    for path in paths:
        page_at(path).unpublish()


def unpublish_children(path):
    """그 페이지 아래의 발행된 페이지를 모두 미발행으로 돌린다."""
    for child in page_at(path).get_children().live().specific():
        child.unpublish()


def hide_from_menu(path):
    """메뉴 표시를 끄고 다시 발행한다."""
    target = page_at(path)
    target.show_in_menus = False
    target.save_revision().publish()


def delete_page(path):
    """페이지를 지운다(트리의 자식 수도 함께 바뀐다)."""
    page_at(path).delete()


def overwrite_page_row(path, **values):
    """페이지 행의 값을 직접 덮어쓴다 — "대조가 차이를 잡는가"를 볼 때만 쓴다."""
    apps.get_model("wagtailcore", "Page").objects.filter(pk=page_at(path).pk).update(**values)


def delete_rows(model, **lookup):
    """참조 데이터(원산지 등)의 행을 지운다."""
    apps.get_model(model).objects.filter(**lookup).delete()
