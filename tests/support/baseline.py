"""기준값 — 레거시 판의 관측 결과를 뽑고(collect_*), 읽고(load), 견준다(diff).

기준값 파일은 tests/baseline/*.json 이다. 쓰기는 레거시 판에서만, 이 명령으로만 한다:

    .\\.venv\\Scripts\\python.exe -m tests.support.baseline --write

테스트는 같은 collect_* 로 지금 상태를 뽑아 파일과 견준다(specs/TEST_STANDARDS.md 4.3절).
"""
import hashlib
import json
import os
import sys
from pathlib import Path

BASELINE_DIR = Path(__file__).resolve().parent.parent / "baseline"
LEGACY_WAGTAIL = "2.16"
PAGE_FIELDS = ("path", "depth", "numchild", "title", "slug", "url_path", "live", "show_in_menus",
               "seo_title", "search_description")


# ---------- 읽기 · 쓰기 · 견주기 ----------
def load(name):
    with open(BASELINE_DIR / (name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def write(name, data):
    BASELINE_DIR.mkdir(exist_ok=True)
    with open(BASELINE_DIR / (name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def plain(value):
    """JSON 에 담을 수 있는 값으로 바꾼다(날짜 · 시각은 ISO 문자열)."""
    return json.loads(json.dumps(value, default=lambda v: v.isoformat() if hasattr(v, "isoformat") else str(v)))


def diff(expected, actual, where=""):
    """두 값의 차이를 "자리: 기준 → 지금" 줄의 목록으로 준다. 같으면 빈 목록."""
    if isinstance(expected, dict) and isinstance(actual, dict):
        out = []
        for key in sorted(set(expected) | set(actual)):
            here = "%s.%s" % (where, key) if where else str(key)
            if key not in actual:
                out.append("%s: 없어졌다" % here)
            elif key not in expected:
                out.append("%s: 새로 생겼다" % here)
            else:
                out += diff(expected[key], actual[key], here)
        return out
    if isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        out = []
        for i, (e, a) in enumerate(zip(expected, actual)):
            out += diff(e, a, "%s[%d]" % (where, i))
        return out
    return [] if expected == actual else ["%s: %r → %r" % (where, expected, actual)]


def places(differences):
    """diff 결과에서 자리만 뽑는다."""
    return [line.split(": ", 1)[0] for line in differences]


# ---------- DB 에서 뽑기 ----------
def collect_pages():
    """페이지 행 전부: 공통 값 + 유형 고유 값(본문은 파싱한 값) + 실제 자식 수."""
    from django.apps import apps

    Page = apps.get_model("wagtailcore", "Page")
    common = {f.name for f in Page._meta.concrete_fields}
    rows = {}
    for row in Page.objects.order_by("path"):
        item = {name: getattr(row, name) for name in PAGE_FIELDS}
        item["type"] = "%s.%s" % (row.content_type.app_label, row.content_type.model)
        item["locale"] = row.locale.language_code
        item["first_published_at"] = row.first_published_at
        item["children"] = row.get_children().count()
        specific = row.specific
        own = {}
        for field in type(specific)._meta.concrete_fields:
            if field.name in common or field.primary_key:
                continue
            value = field.value_from_object(specific)
            own[field.name] = value.get_prep_value() if hasattr(value, "get_prep_value") else value
        item["own"] = own
        rows[str(row.pk)] = item
    return plain({"count": len(rows), "rows": rows})


def collect_images():
    """이미지 행 전부 + 컬렉션별 수 + 원본 파일의 해시(파일이 없으면 None)."""
    from django.apps import apps
    from django.conf import settings

    rows, collections = {}, {}
    for image in apps.get_model("wagtailimages", "Image").objects.select_related("collection").order_by("pk"):
        name = image.file.name
        full = os.path.join(settings.MEDIA_ROOT, name)
        digest = hashlib.sha256(Path(full).read_bytes()).hexdigest() if os.path.exists(full) else None
        rows[str(image.pk)] = {"title": image.title, "file": name, "width": image.width, "height": image.height,
                               "collection": image.collection.name, "sha256": digest}
        collections[image.collection.name] = collections.get(image.collection.name, 0) + 1
    return plain({"count": len(rows), "collections": collections, "rows": rows})


# ---------- 화면 · API 에서 뽑기 ----------
def collect_api(client):
    """페이지 API: 목록(기본 쪽 + 나머지)과 id 별 상세. URL 값은 호스트를 뗀 경로다."""
    from tests.support.observe import api_get

    first = api_get(client, "/api/v2/pages/")[1]
    rest = api_get(client, "/api/v2/pages/?offset=20")[1]
    ids = [item["id"] for item in first["items"] + rest["items"]]
    return {"list": {"first": first, "rest": rest},
            "detail": {str(i): api_get(client, "/api/v2/pages/%d/" % i)[1] for i in ids}}


def collect_screens(client):
    """방문자 화면의 목록과 표: 닿는 화면, 블로그 카드, 빵 목록, 영업시간."""
    from tests.support import observe

    return {
        "reach": observe.crawl(client),
        "blog_cards": observe.blog_cards(client.get("/blog/")),
        "bread_items": observe.bread_items(client.get("/breads/")),
    }


def collect_all(client):
    return {"pages": collect_pages(), "images": collect_images(),
            "api_pages": collect_api(client), "screens": collect_screens(client)}


# ---------- 기준값 쓰기(레거시 판에서만) ----------
def main(argv):
    if argv != ["--write"]:
        print(__doc__)
        return 2
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings")
    import django
    import wagtail

    django.setup()
    if not wagtail.__version__.startswith(LEGACY_WAGTAIL):
        print("기준값은 레거시 판(Wagtail %s)에서만 만든다. 지금은 %s 다." % (LEGACY_WAGTAIL, wagtail.__version__))
        return 1
    from django.db import connections, transaction
    from django.test import Client
    from django.test.utils import setup_test_environment

    from tests.support.copies import make_copies, remove_copies

    make_copies()
    setup_test_environment()
    try:
        with transaction.atomic():
            data = collect_all(Client())
            transaction.set_rollback(True)
    finally:
        connections.close_all()
        remove_copies()
    for name, value in data.items():
        write(name, value)
        print("tests/baseline/%s.json" % name)
    write("stack", {"python": "%d.%d" % sys.version_info[:2], "django": django.get_version(),
                    "wagtail": wagtail.__version__})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
