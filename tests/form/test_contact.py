"""F-FORM-001 문의 화면 · F-FORM-002 문의 제출 → 감사 화면."""
import pytest

from tests.support.cases import Case, cases
from tests.support.observe import contact_form, form_fields, last_submission, submission_count, texts


def field(name, kind, required=True, maxlength=None, value=None, options=()):
    return {"name": name, "kind": kind, "required": required, "maxlength": maxlength, "value": value,
            "options": list(options)}


FORM = {
    "h1": ["Contact Us"],
    "labels": ["Subject", "Your Name", "Your Email", "Purpose", "Body"],
    "required_marks": 5,
    "help": ["What's on your mind?"],
    "fields": [
        field("subject", "text", maxlength="255"),
        field("your_name", "text", maxlength="255"),
        field("your_email", "email", value="you@example.com"),
        field("purpose", "select", required=False, options=("Comment", "Question", "Feedback")),
        field("body", "textarea", value=""),
    ],
}

FORM_SCREEN = [
    Case("T-FORM-001-FUNC-001", kind="정상", input="/contact-us/", expect=FORM,
         why="문의 폼의 항목 5개 — 이름 · 종류 · 필수 표시 · 기본값 · 선택지"),
    Case("T-FORM-001-FUNC-002", kind="비정상", input="/contact-us/?subject=prefill", expect=FORM,
         why="주소의 값으로 미리 채워지지 않는다"),
]


@pytest.mark.feature("F-FORM-001")
@cases(FORM_SCREEN)
def test_contact_screen_shows_the_form(case, baseline_db, client):
    # When
    response = client.get(case.input)
    # Then
    assert response.status_code == 200
    assert {"h1": texts(response, "h1"),
            "labels": texts(response, "form label"),
            "required_marks": len(texts(response, "form span.required")),
            "help": texts(response, "form p.help"),
            "fields": form_fields(response)} == case.expect


THANKS = ["Thanks!", "We've received your message and will get back to you shortly."]

VALID_SUBMISSIONS = [
    Case("T-FORM-002-FUNC-001", kind="정상", input={"fields": {}, "extra": {}}, expect=THANKS,
         why="요청서 문장 그대로 — 문의를 보내면 감사 화면이 뜬다"),
    Case("T-FORM-002-FUNC-002", kind="경계", input={"fields": {"subject": "x" * 255}, "extra": {}}, expect=THANKS,
         why="제목 최대 길이 정각(255자)"),
    Case("T-FORM-002-FUNC-003", kind="정상",
         input={"fields": {"your_name": "김빵", "body": "첫 줄\n둘째 줄 🍞"}, "extra": {}}, expect=THANKS,
         why="한글 · 이모지 · 줄바꿈이 든 값"),
    Case("T-FORM-002-FUNC-004", kind="정상", input={"fields": {}, "extra": {"extra": "1"}}, expect=THANKS,
         why="정의 안 된 항목은 무시되고 저장되지 않는다"),
    Case("T-FORM-002-FUNC-005", kind="경계", input={"fields": {"body": "b" * 10000}, "extra": {}}, expect=THANKS,
         why="여러 줄 항목은 길이 제한이 없다"),
]


@pytest.mark.feature("F-FORM-002")
@cases(VALID_SUBMISSIONS)
def test_valid_contact_shows_thanks(case, baseline_db, client, mailoutbox):
    # Given — 유효한 문의에서 사례의 항목만 바꾼다
    form = contact_form(**case.input["fields"])
    before = submission_count()
    # When
    response = client.post("/contact-us/", dict(form, **case.input["extra"]))
    # Then — 같은 주소에서 200, 폼이 사라지고 감사 문구가 나온다. 한 건이 저장되고 메일 한 통이 나간다
    assert response.status_code == 200
    assert texts(response, ".form-page-thanks p") == case.expect
    assert form_fields(response) == []
    assert submission_count() - before == 1
    assert last_submission() == form
    assert len(mailoutbox) == 1
