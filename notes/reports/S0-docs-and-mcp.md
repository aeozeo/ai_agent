# S0 — 단계별 참고 공식 문서 · MCP 추천

조사일 2026-12-15. 분석과 추천만 담았다. 설치 · `AGENTS.md` 반영은 하지 않았다(적용은 사용자가 정한다).
모든 URL은 이번 조사에서 실제로 열어 확인했다. 열지 못한 것은 끝의 「미확인」에 따로 적었다.

## 결론

1. 공식 문서만으로 전 단계를 덮을 수 있다. 기준 문서는 Wagtail 「Upgrading Wagtail」과 Django 「How to upgrade Django」 둘이다.
2. MCP는 **브라우저 도구 하나**(☰ 단추 확인용)만 효용이 있다. 나머지 후보는 보관 처리됐거나, 레거시 판에서 돌지 않거나, 이미 있는 도구와 겹친다.
3. 키트에 든 Wagtail 공식 스킬 `upgrade-wagtail`이 MCP보다 이 작업에 직접 맞는다(MCP는 아니지만 함께 판단할 것).

## 반드시 알아야 할 것

- **한 번에 한 판씩 올리는 것이 공식 권고다.** Wagtail · Django 문서 모두 그렇게 적는다. 2.16 → 8.1은 Wagtail 기능 릴리스 **19걸음**이다(3.0, 4.0, 4.1, 4.2, 5.0, 5.1, 5.2, 6.0~6.4, 7.0~7.4, 8.0, 8.1). LTS만 밟으라는 말은 문서에 없다.
- **Wagtail과 Django · Python은 따로 올린다.** Wagtail 문서: "always carrying out upgrades to Django and Python as a separate step". 걸음 수는 19보다 늘어난다.
- **Python을 바꿀 수 있는 구간이 정해져 있다.** 호환표상 Wagtail 4.1은 Python 3.11까지, 5.2는 3.12까지 지원한다. Django 6.0은 3.12 이상만 받고, 3.10은 Django 5.2가 마지막이다. Wagtail 8.1은 3.10을 버렸다.
- **유지할 기능인 API v2가 퇴역 예고됐다.** Wagtail 8.1 릴리스 노트: 8.2부터 경고, 9.0에서 제거. 목표 판 8.1에서는 그대로 돌지만 수명이 정해졌다.
- **「데이터가 그대로」에 걸리는 변경이 있다.** 3.0은 StreamField에 `use_json_field=True`와 마이그레이션을 요구한다. 이 코드는 StreamField 7곳 모두 미지정이다. 화면 내용이 같아도 DB 저장 형식은 바뀐다 → "그대로"의 기준을 정해야 한다.
- **테스트 도구 판이 양쪽에서 다르다.** 최신 pytest-django 4.14는 Django 5.2 · 6.0만 공식 지원한다. 레거시(Django 4.0)는 구판을 고정해야 하고, Django 6.1은 지원 목록에 없다. Django 6.0 / 6.1 선택에 영향을 준다.
- **MCP 설치는 「키트 밖을 바꾸지 않는다」 규칙과 부딪힌다.** `npx` 캐시와 브라우저 파일이 사용자 폴더에 쌓이고, 기본 설정은 `~/.claude.json`에 쓰인다. 예외로 둘지 정해야 한다.
- **규칙 문서는 강제 수단이 아니다.** Claude Code 문서: 행동을 확실히 막으려면 PreToolUse 훅을 쓰라. DB · 기준값 보호를 규칙으로만 둘지 훅으로 막을지 정해야 한다.

### 문서의 변경점이 이 코드에 걸리는 곳 (직접 세어 본 줄 수)

| 변경 | 문서 | 이 코드 |
|---|---|---|
| `wagtail.core` 경로 제거 | 3.0에서 이동, 5.0에서 제거 | 14줄 |
| `edit_handlers` 경로 제거 | 5.0 | 9줄 |
| 전용 패널(`ImageChooserPanel` 등) | 3.0 | 34줄 |
| `wagtail.contrib.modeladmin` 제거 | 6.0 (외부 패키지 `wagtail-modeladmin` 또는 스니펫) | 2줄 |
| `use_json_field` | 3.0 | StreamField 7곳, 지정 0 |
| `BASE_URL` → `WAGTAILADMIN_BASE_URL` | 3.0 | 2줄 |
| `USE_L10N` 설정 제거 | Django 5.0 | 1줄 |
| `pkg_resources` 기본 미설치 | Python 3.12 | `wagtailfontawesome`이 import한다 |

## 한눈에 보기

| 단계 | 공식 문서 | MCP |
|---|---|---|
| 1 체크리스트 설계 | Wagtail API v2 · Form builder · Search, 8.0 · 8.1 릴리스 노트 | 브라우저 도구 |
| 2 테스트 기준 설계 | pytest parametrize · fixtures · marks, pytest-django, Django Testing tools | 없음 |
| 3 테스트 구축 | pytest-django Database, Playwright Python, Django upgrade(경고 켜기) | 브라우저 도구 |
| 4 기능-코드-테스트 매핑 | pytest marks · cache, Claude Code hooks | 없음 |
| 5 하네스 구축 | Claude Code memory · permissions · hooks · skills · MCP · checkpointing | (설치 결정) |
| 6 단계별 이관 | Wagtail Upgrading · 릴리스 노트, Django upgrade · 릴리스 노트, Python What's New | Context7(선택) |
| 7 코드 리뷰 설계 | Claude Code code-review · sub-agents · best-practices, Django deployment checklist | 없음 |

## 1. 체크리스트 설계

참고 docs & MCP: A API v2 가이드, B Form builder, C Search, D 8.0 · 8.1 릴리스 노트, E 브라우저 도구

- **A** — https://docs.wagtail.org/en/stable/advanced_topics/api/v2/usage.html · https://docs.wagtail.org/en/stable/advanced_topics/api/v2/configuration.html
  "항목 이름과 값이 그대로"의 범위를 정하는 근거다. 이 코드는 `api_fields` 선언이 0개라 응답이 기본 항목뿐이다 → 체크리스트에 항목 목록을 그대로 적을 수 있다.
- **B** — https://docs.wagtail.org/en/stable/reference/contrib/forms/index.html
  문의 기능(제출 → 감사 화면)이 Wagtail의 어느 동작에 기대는지 확인한다. 8.0에 폼 제출 목록 관련 변경이 있어 경계를 미리 그어 둔다.
- **C** — https://docs.wagtail.org/en/stable/topics/search/index.html
  색인 · 검색 · 백엔드 구성을 설명한다(이 코드는 database 백엔드). 판이 오르면 순위가 달라질 수 있다는 것은 문서가 아닌 내 판단이다 → 체크리스트를 "순서"가 아닌 "맞는 항목이 나온다"로 쓰기를 권한다.
- **D** — https://docs.wagtail.org/en/stable/releases/8.0.html · https://docs.wagtail.org/en/stable/releases/8.1.html
  목표 판에서 겉으로 달라지는 동작을 미리 표시한다(8.1: 사이트맵이 모든 로케일 포함, API v2 퇴역 예고).
- **E** — 브라우저 도구(아래 MCP 판정)
  ☰ 단추는 좁은 화면의 실제 브라우저에서만 관측된다. 지금 동작을 눈으로 확인해 체크리스트 문장을 쓴다.

## 2. 테스트 구축 기준 설계

참고 docs & MCP: A parametrize, B fixtures · conftest, C marks, D pytest-django, E Django Testing tools, F Wagtail testing — MCP 없음

- **A** — https://docs.pytest.org/en/stable/how-to/parametrize.html · https://docs.pytest.org/en/stable/example/parametrize.html
  `pytest.param(..., id="...")`로 사례마다 ID를 준다. 테스트 ID(`T-…`)를 사례 단위로 붙이는 공식 방법이다(설명은 example 쪽에 있다).
- **B** — https://docs.pytest.org/en/stable/reference/fixtures.html#conftest-py-sharing-fixtures-across-multiple-files
  `conftest.py`가 폴더 전체에 픽스처를 준다. 데이터 준비 · 환경 설정 공통화의 근거다.
- **C** — https://docs.pytest.org/en/stable/how-to/mark.html · https://docs.pytest.org/en/stable/example/markers.html
  커스텀 마커 등록과 `--strict-markers`(미등록 마커는 오류). 기능 ID를 마커로 달면 오타 · 미등록을 pytest가 잡는다.
- **D** — https://pytest-django.readthedocs.io/en/latest/ · https://pypi.org/project/pytest-django/
  지원 범위 확인용: 4.14.0은 Django 5.2 · 6.0, Python 3.10 이상. 레거시 판용 고정 버전을 이 표로 정해야 한다.
- **E** — https://docs.djangoproject.com/en/6.1/topics/testing/tools/
  테스트 클라이언트로 HTTP 응답을 검증한다. "밖에서 보이는 것만 검증" 기준에 맞는 도구다.
- **F** — https://docs.wagtail.org/en/stable/advanced_topics/testing.html
  `WagtailPageTestCase`는 `wagtail.test.utils`에 있고 3.0 전에는 `wagtail.tests`였다. 양쪽 판에서 돌 테스트에는 **쓰지 않을 근거**로 참고한다.

## 3. 실제 테스트 구축

참고 docs & MCP: A pytest-django Database, B Playwright Python, C Django upgrade(경고), D 브라우저 도구

- **A** — https://pytest-django.readthedocs.io/en/latest/database.html
  `django_db_setup`은 세션당 한 번 돈다. 픽스처 데이터를 한 번만 올리거나 기존 DB를 쓰는 방법이 여기 있다. 원본 `bakerydemodb`를 건드리지 않는 설계의 근거다.
- **B** — https://playwright.dev/python/docs/test-runners
  ☰ 검증을 pytest 안에 남기는 방법(화면 폭 · 기기 지정). MCP로 본 것은 회귀 테스트가 아니므로 남는 검증은 여기로 간다.
- **C** — https://docs.djangoproject.com/en/6.1/howto/upgrade-version/
  `PYTHONWARNINGS=always pytest tests --capture=no`로 폐기 경고를 드러낸다. 기준 테스트를 돌릴 때부터 경고를 모아야 다음 걸음이 보인다.
- **D** — 브라우저 도구
  테스트를 쓰기 전에 선택자 · 화면 폭 기준점을 탐색한다. 탐색용이고 판정용이 아니다.

## 4. 체크리스트 기반 기능-코드-테스트 매핑

참고 docs & MCP: A marks, B cache, C Claude Code hooks — MCP 없음

- **A** — https://docs.pytest.org/en/stable/example/markers.html
  `pytest -m <마커>`로 고르고 `pytest --markers`로 목록을 뽑는다. 영향 범위 선별 실행과 매핑 표 생성의 재료다.
- **B** — https://docs.pytest.org/en/stable/how-to/cache.html
  `--lf`(실패한 것만) · `--ff`(실패 먼저). 걸음마다 다시 돌릴 범위를 줄인다.
- **C** — https://code.claude.com/docs/en/hooks-guide.md · https://code.claude.com/docs/en/hooks.md
  PostToolUse 훅으로 편집 뒤 ID 검증 도구를 자동 실행한다. "ID 중복 · 형식 위반 · 끊어진 참조를 하네스가 자동 검증"의 구현 수단이다.

## 5. 하네스 구축

참고 docs & MCP: A memory, B settings · permissions, C hooks, D skills, E MCP, F checkpointing, G 키트 스킬

- **A** — https://code.claude.com/docs/en/memory.md
  `CLAUDE.md`가 있으면 `AGENTS.md`는 직접 읽히지 않는다 → `@AGENTS.md` 불러오기가 안전한 방식이다(지금 구성과 같다). 권장 길이는 200줄 미만(지금 138줄).
- **B** — https://code.claude.com/docs/en/settings.md · https://code.claude.com/docs/en/permissions.md
  규칙 평가는 deny → ask → allow 순이다. `PowerShell(...)` 규칙 문법과 Windows 경로 표기가 여기 있다. 권한 파일 설계의 기준이다.
- **C** — https://code.claude.com/docs/en/hooks-guide.md
  PreToolUse 훅이 종료 코드 2로 편집을 막는다. 권한의 deny 규칙과 함께, `bakerydemodb` · `tests/baseline/` 보호를 실제로 강제하는 수단이다.
- **D** — https://code.claude.com/docs/en/skills.md
  `.claude/skills/<이름>/SKILL.md` 자리와 호출 방식. 키트 스킬을 넣을 때의 기준이다.
- **E** — https://code.claude.com/docs/en/mcp.md
  범위 세 가지(local · project · user)와 경고: "Verify you trust each server before connecting it."
- **F** — https://code.claude.com/docs/en/checkpointing.md
  되감기는 Bash로 바꾼 것(예: 마이그레이션한 DB)을 되돌리지 못한다. DB 복사본을 따로 남겨야 하는 근거다.
- **G** — `..\optional-skills\upgrade-wagtail\` (Wagtail 코어 팀 제작, MIT, 2026-02-04 고정본)
  판 순서 확인 → 기준 QA → 의존성 → 보고의 절차가 들어 있다. 다만 "단계마다 커밋", "동작이 바뀌면 테스트를 고쳐라"는 `AGENTS.md` 규칙과 충돌하므로 쓸 때 예외를 명시해야 한다.

## 6. 안전한 이관을 위한 단계별 수정 워크플로우

참고 docs & MCP: A Wagtail Upgrading, B Wagtail 릴리스 노트, C ModelAdmin 이전 안내, D Wagtail 릴리스 정책, E Django upgrade, F Django 릴리스 노트 · 폐기 일정, G Python 지원표 · What's New, H django-admin, I Context7(선택)

- **A** — https://docs.wagtail.org/en/stable/releases/upgrading.html
  **기준 문서.** 절차(경고 해소 → DB 백업 → 한 판 올림 → 반복)와 Wagtail ↔ Django ↔ Python 호환표가 있다. 걸음의 순서는 이 표로 정한다.
- **B** — https://docs.wagtail.org/en/stable/releases/index.html (판별: `…/releases/3.0.html`, `5.0.html`, `6.0.html`, `8.0.html`, `8.1.html`)
  걸음마다 그 판의 "Upgrade considerations"를 읽는다. 3.0에는 경로를 자동으로 바꾸는 `wagtail updatemodulepaths`(`--list` · `--diff`)가 있다.
- **C** — https://docs.wagtail.org/en/v5.2/reference/contrib/modeladmin/migrating_to_snippets.html
  6.0에서 ModelAdmin이 빠진다. 스니펫으로 옮길지 외부 패키지 `wagtail-modeladmin`(유지보수 모드)을 쓸지 정할 근거다.
- **D** — https://docs.wagtail.org/en/stable/contributing/release_process.html
  폐기 예고는 최소 2개 기능 릴리스 동안 경고로 남는다. 경고가 곧 "다음에 깨질 것"의 목록이다.
- **E** — https://docs.djangoproject.com/en/6.1/howto/upgrade-version/
  Django 쪽 기준 문서. 큰 판 올림은 새 가상환경을 먼저 만들라고 권한다 → 레거시 `.venv`를 남기고 새 환경을 만드는 근거다.
- **F** — https://docs.djangoproject.com/en/6.1/releases/ · https://docs.djangoproject.com/en/6.1/internals/deprecation/
  판별 "Backwards incompatible changes"와 제거 일정. 6.0은 `DEFAULT_AUTO_FIELD` 기본값이 바뀐다(이 코드는 `base.py`에 값을 명시해 두었다).
- **G** — https://docs.djangoproject.com/en/6.1/faq/install/ · https://docs.python.org/3/whatsnew/3.12.html
  Django별 Python 지원표와 3.12에서 빠진 모듈(`distutils`, `imp`, 가상환경의 `setuptools` · `pkg_resources`). Python을 바꾸는 걸음의 점검 목록이다.
- **H** — https://docs.djangoproject.com/en/6.1/ref/django-admin/
  걸음마다 돌릴 점검 명령: `check`, `check --deploy`, `makemigrations --check`(빠진 마이그레이션이 있으면 실패).
- **I** — Context7 (선택, 아래 판정)
  Wagtail 6.3~8.1 · Django 4.2~6.1 문서만 색인돼 있다. 없는 판을 물으면 오류 없이 가까운 판을 준다 → 2.16~5.x 구간에서는 쓰지 않는다.

## 7. 코드 리뷰 설계

참고 docs & MCP: A /code-review, B sub-agents · best-practices, C GitHub Code Review, D Django deployment checklist, E 릴리스 노트 — MCP 없음

- **A** — https://code.claude.com/docs/en/code-review-local.md
  내 세션 안에서 브랜치를 검토한다(요금제 사용량에 포함). 걸음마다 돌리는 기본 리뷰로 맞다.
- **B** — https://code.claude.com/docs/en/sub-agents.md · https://code.claude.com/docs/en/best-practices.md
  별도 에이전트에게 "명세에 견줘 정확성에 영향을 주는 것만" 보게 한다. 문서의 경고: 문제를 찾으라고만 하면 리뷰어는 항상 뭔가를 찾는다.
- **C** — https://code.claude.com/docs/en/code-review.md · https://code.claude.com/docs/en/code-review-costs.md
  PR에 자동으로 붙는 리뷰. Team · Enterprise 요금제 전용이고 **별도 과금**이다. 쓸지는 비용 판단이다.
- **D** — https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/
  설정 파일 리뷰의 기준이다(`DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`). 일부는 `check --deploy`로 자동화된다.
- **E** — 6번의 B · F
  걸음마다 그 판의 "Upgrade considerations"가 리뷰 체크리스트가 된다(빠뜨린 항목이 없는지 대조).

## MCP 판정

| 판정 | 후보 | 근거 |
|---|---|---|
| **추천** | Playwright MCP (Microsoft 공식, v0.0.87 2026-12-10) | 화면 폭 · 기기 지정(`browser_resize`, `--device`)이 된다. 키 · Docker 불필요. 3번 B의 pytest용 Playwright와 같은 계열이다 |
| 대안 | Playwright CLI (Microsoft 공식) | Microsoft가 코딩 에이전트에는 CLI가 토큰을 덜 쓴다고 안내한다. 단 `npm install -g`(전역 설치)가 필요하다 |
| 대안 | Chrome DevTools MCP (Google 공식, v1.16.0) | 콘솔 · 네트워크 · CSS 조사가 강하다. 사용 통계 수집이 기본으로 켜져 있다(`--no-usage-statistics`로 끔) |
| 선택 | Context7 (Upstash 공식) | 목표 쪽 판만 색인. 질의가 외부 서버로 나간다. Wagtail 문서는 자체 Markdown 판(`.html.md`)이 있어 대체 가능 |
| 제외 | GitHub MCP | `gh`가 이미 인증돼 있다. 토큰을 하나 더 저장할 이유가 없다 |
| 제외 | SQLite 참조 MCP | 2025-05 보관 처리, 보안 수정 없음. 파이썬 `sqlite3`로 대조하면 된다 |
| 제외 | Semgrep MCP | 단독 저장소 보관 처리. 호스팅 판은 Teams · Enterprise 계정 필요 |
| 제외 | `wagtail-mcp` (Wagtail 공식) | 콘텐츠 조작용이고 Wagtail 8.0 이상 필요. README가 스스로 초기 시제품이라 밝힌다 |
| 제외 | `django-ai-boost` · `mcp-django` | Python 3.12 · Django 4.2 이상이라 레거시 판에서 돌지 않는다 → 전후 비교에 못 쓴다 |

설치 명령(README 원문): `claude mcp add playwright npx @playwright/mcp@latest`
- 서버 옵션을 붙이려면 `--` 형식이 필요하다(예: `claude mcp add --scope project playwright -- npx @playwright/mcp@latest --isolated`). 이 줄은 Claude Code 문서의 문법으로 조합한 것이다.
- `--scope project`면 설정이 저장소의 `.mcp.json`에 남는다. 기본값(local)은 `~/.claude.json`에 쓰인다.
- 주의(README): "Playwright MCP is not a security boundary." 로컬 서버(`127.0.0.1`)에만 쓴다.

## 미확인

- Playwright MCP가 브라우저를 따로 내려받는지(README의 해당 절을 읽지 못했다).
- `playwright.dev`의 pytest 안내 본문(하위 조사가 인용한 주소이고 직접 열어 보지 않았다).
- pytest-django가 Django 6.1에서 도는지, 레거시(Django 4.0)에 맞는 구판이 어느 것인지.
- `wagtailfontawesome` · `wagtail-modeladmin`이 Wagtail 8.1에서 도는지.
- Wagtail 4.x · 5.1 · 6.1~7.4 릴리스 노트 본문(걸음마다 읽을 대상이고 이번에는 3.0 · 5.0 · 6.0 · 8.0 · 8.1만 읽었다).
- `upgrade-wagtail` 스킬이 가리키는 `docs.wagtail.org/en/latest/llms.txt`와 릴리스 일정 위키.
- 키트 폴더의 `..\.claude\settings.json`이 이 저장소에서 켠 세션에 적용되는지(문서에 규칙이 없다).

## 적용을 지시하면 하는 일

1. 고른 MCP를 고른 범위로 설치하고 `claude mcp list`로 확인한다.
2. `AGENTS.md`에 「단계별 참조」 절을 더해 단계 ↔ URL ↔ 핵심 한 줄을 매핑한다(약 30줄 — 200줄 권장 안에 든다).
3. 위 「반드시 알아야 할 것」에서 정해진 결정을 `notes/decisions.md`에 남긴다.
