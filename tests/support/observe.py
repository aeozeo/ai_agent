"""검증 도우미 — 밖에서 보이는 것만 뽑는다.

HTML 은 프로젝트 템플릿의 선택자로 고른 글, JSON 은 값, DB 는 행 수와 저장된 값.
기준: specs/TEST_STANDARDS.md 4.3절 · 8.2절, specs/FEATURE_CHECKLIST.md 6.5절.
"""
import json
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from django.apps import apps

URL_KEYS = ("detail_url", "html_url", "download_url")
SKIP_PREFIXES = ("/admin", "/static", "/media", "/api", "/search", "/django-admin", "/documents", "/__debug__")


# ---------- HTML ----------
def clean(text):
    """공백 · 줄바꿈을 한 칸으로 줄인다."""
    return " ".join(text.split())


def page(response):
    return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def texts(response, selector):
    """선택자에 걸린 요소들의 보이는 글."""
    return [clean(el.get_text()) for el in page(response).select(selector)]


def links(response, selector):
    """선택자에 걸린 링크들의 [글, href]."""
    return [[clean(a.get_text()), a.get("href")] for a in page(response).select(selector)]


def attributes(response, selector, names):
    """선택자에 걸린 요소들의 속성 값."""
    return [{name: el.get(name) for name in names} for el in page(response).select(selector)]


def visible_text(response):
    """화면 전체의 보이는 글(스크립트 · 스타일 제외)."""
    soup = page(response)
    for el in soup(["script", "style"]):
        el.decompose()
    return clean(soup.get_text(" "))


def blog_cards(response):
    """블로그 목록 카드의 제목 · 소개 · 날짜와 저자 줄."""
    return [{"title": clean(li.select_one(".blog-list-title").get_text()),
             "intro": clean(li.select_one(".text p").get_text()),
             "footer": clean(li.select_one(".footer").get_text())}
            for li in page(response).select(".blog-list-item")]


def bread_items(response):
    """빵 목록 항목의 이름과 원산지 · 종류 줄."""
    return [{"title": clean(a.select_one("h2").get_text()),
             "meta": [clean(li.get_text()) for li in a.select(".bread-meta li")]}
            for a in page(response).select(".bread-list-item")]


def search_results(response):
    """검색 결과 줄의 [유형 표지, 제목] — 표지는 "Blog post" · "Location" · "Bread"."""
    rows = []
    for h4 in page(response).select("li > h4"):
        title = clean(h4.select_one("a").get_text())
        label = clean(h4.get_text())[:-len(title)].strip().rstrip(":")
        rows.append([label, title])
    return rows


def form_fields(response, selector="form[method=POST]"):
    """폼의 입력 항목(숨은 항목 제외): 이름 · 종류 · 필수 · 최대 길이 · 값 · 선택지."""
    form = page(response).select_one(selector)
    fields = []
    for el in form.select("input, select, textarea") if form else []:
        if el.get("type") in ("hidden", "submit"):
            continue
        fields.append({
            "name": el.get("name"),
            "kind": el.get("type") if el.name == "input" else el.name,
            "required": el.has_attr("required"),
            "maxlength": el.get("maxlength"),
            "value": clean(el.get_text()) if el.name == "textarea" else el.get("value"),
            "options": [clean(o.get_text()) for o in el.select("option")],
        })
    return fields


def crawl(client, start="/"):
    """start 에서 내부 링크만 따라가 닿는 화면 → {경로: [클릭 수, 상태 코드]}."""
    seen, queue = {}, [(start, 0)]
    while queue:
        url, depth = queue.pop(0)
        if url in seen:
            continue
        response = client.get(url)
        if response.status_code in (301, 302):
            queue.append((urlsplit(response["Location"]).path, depth))
            continue
        seen[url] = [depth, response.status_code]
        if response.status_code != 200:
            continue
        for a in page(response).select("a[href]"):
            path = urlsplit(a["href"])
            if path.netloc or not path.path.startswith("/") or path.path.startswith(SKIP_PREFIXES):
                continue
            queue.append((path.path, depth + 1))
    return seen


# ---------- JSON ----------
def without_hosts(value):
    """JSON 값 안의 URL 항목에서 호스트를 떼고 경로만 남긴다(체크리스트 ⚠9 · D7)."""
    if isinstance(value, dict):
        return {k: (urlsplit(v).path if k in URL_KEYS and isinstance(v, str) else without_hosts(v))
                for k, v in value.items()}
    if isinstance(value, list):
        return [without_hosts(v) for v in value]
    return value


def api_get(client, path):
    """JSON 으로 요청하고 (상태 코드, 본문)을 준다. 본문이 JSON 이 아니면 None."""
    response = client.get(path, HTTP_ACCEPT="application/json")
    try:
        body = json.loads(response.content.decode("utf-8"))
    except ValueError:
        body = None
    return response.status_code, without_hosts(body)


# ---------- 문의 ----------
CONTACT_FIELDS = ("subject", "your_name", "your_email", "purpose", "body")


def contact_form(**overrides):
    """유효한 문의 한 건의 입력. 사례는 달라지는 항목만 넘긴다."""
    data = {"subject": "Hello", "your_name": "Kim", "your_email": "kim@example.com",
            "purpose": "Question", "body": "Do you deliver?"}
    data.update(overrides)
    return data


def submission_count():
    return apps.get_model("wagtailforms", "FormSubmission").objects.count()


def last_submission():
    """마지막으로 저장된 문의의 값(제출 시각 제외)."""
    row = apps.get_model("wagtailforms", "FormSubmission").objects.order_by("-id").first()
    data = dict(row.get_data())
    data.pop("submit_time", None)
    return data
