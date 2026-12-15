# TEST_STANDARDS — 테스트 구축 공통 기준

테스트를 쓰기 전에 정해 두는 Fixture · Factory · Parameterized Testing의 공통 기준이다.
같은 테스트가 레거시 판(Django 4.0 · Wagtail 2.16 · Python 3.10)과 목표 판(Django 6 · Wagtail 8.1 · Python 3.12) 양쪽에서 돌아야 한다는 조건에 맞췄다.
이 문서는 기준이다. 테스트 코드 · Fixture · Factory · 설정 파일은 아직 만들지 않았고, 패키지도 설치하지 않았다(작성일 2026-12-15).

## 0. 읽는 법

- 이 문서가 정하는 것: Fixture · Factory · Parameterized의 설계 기준, 재사용 절차, 리뷰 · 하네스 검증 대상.
- 다른 문서가 정하는 것(여기에 다시 쓰지 않는다):
  - 테스트 설계의 큰 원칙(Given–When–Then, 밖에서 보이는 것만 검증, 선별 실행, 기준값) → `AGENTS.md` 2.3절
  - ID 형식 · DOMAIN · TYPE → `AGENTS.md` 4.2절
  - 기능 · 예시 사례 · 공통 데이터의 이름과 책임 → `specs/FEATURE_CHECKLIST.md` 6절 · 7절
- 근거 표시: `[확인]` = 격리 복사본에서 실행해 봄 / `[문서]` = 공식 문서로 확인 / `[해석]` = 버전 풀이(설치 안 함) / `[미확인]`.
- 규칙 번호: `FX`(Fixture) · `FA`(Factory) · `PA`(Parameterized) · `RU`(재사용) · `H`(하네스 검증). 기능 · 테스트 ID가 아니다.

## 1. 결정이 필요한 것

| # | 결정할 것 | 추천 | 왜 |
|---|---|---|---|
| T1 | 테스트 도구 설치: pytest 9.2.0 · pytest-django 4.14.0 · freezegun 1.5.5 · factory-boy 3.3.3 (`.venv`에, `kituv`로) | 승인 | 양쪽 판에서 **같은 버전**으로 풀린다 `[해석]`. 다만 pytest-django 4.14가 공식 지원한다고 밝힌 Django는 5.2 · 6.0뿐이다 `[문서]` — 레거시(4.0)와 6.1에서 실제로 도는지는 설치 뒤 연기 테스트 1개로 확인해야 한다 `[미확인]` |
| T2 | Factory 구현 도구 | factory_boy + 프로젝트 자체의 페이지 기반 클래스 | `wagtail-factories`는 판마다 다른 버전으로 풀린다(레거시 4.0.0 / 목표 4.5.0) `[해석]` → 양쪽에서 같은 코드가 돈다는 보장이 약하다. factory_boy는 3.3.3 하나로 풀린다 |
| T3 | 테스트는 `DEBUG=False`로 돈다 — 그대로 둘지 | 그대로(pytest-django 기본값) | 체크리스트의 일부 관측값은 `DEBUG=True` 서버에서 얻었다. 테스트 환경에서는 `/static/…` · `/media/…` · `/favicon.ico` · `/test404/`가 **404**이고 404 화면은 프로젝트 템플릿이 나온다 `[확인]`. F-SITE-002 · 003의 해당 사례는 기대값을 다시 정해야 한다 |
| T4 | 새 파일의 자리: `pytest.ini`(루트), `tests/settings.py`, 이 문서 `specs/TEST_STANDARDS.md` | 승인 | `AGENTS.md` 2.2절 표와 3절 구조도에 없는 파일이다. 승인되면 `AGENTS.md`에 줄을 더한다 |
| T5 | 기준 DB의 출처: 원본 `bakerydemodb`를 세션마다 복사 / 고정 스냅샷을 따로 보관 | 세션마다 복사 | 원본은 읽기만 한다. 다만 원본은 서버를 띄워 볼 때마다 렌디션 · 검색 기록이 늘어난다 — 그 표는 대조에서 뺀다(체크리스트 6.4절) |

체크리스트의 D1~D9는 그대로 남아 있다. 이 가운데 D2(범위)와 D8(☰ 검증 도구)이 정해져야 이 기준의 적용 범위가 확정된다. 브라우저가 필요한 검증은 이 기준의 범위 밖이다.

## 2. 기술 스택과 전제

| 항목 | 레거시 판 | 목표 판 | 기준에 미치는 영향 |
|---|---|---|---|
| Python · Django · Wagtail | 3.10.22 · 4.0.10 · 2.16.3 | 3.12 · 6.0 또는 6.1 · 8.1 | 테스트 파일은 Django · Wagtail을 직접 import하지 않는다(4절 FX-2, 5절 FA-7) |
| 기존 테스트 | **없음**(테스트 파일 · pytest 설정 · CI 0개) | — | 맞출 기존 구조가 없다. `AGENTS.md` 3절의 `tests/` 구조가 기준이다 |
| DB | SQLite 파일 `bakerydemodb` | 같음 | 복사본 + 트랜잭션 되돌리기로 격리한다 |
| 검색 | `wagtail.search.backends.database` | 조사 전 | 색인이 DB 안에 있어 트랜잭션과 함께 되돌아간다 `[확인]` |
| 메일 | 콘솔 출력(dev 설정) | — | 테스트 환경은 메모리 보관함으로 바뀐다 `[확인]` |
| 현재 시각 | `locations/models.py:186`의 `datetime.now()` 한 곳 | — | 시각 고정이 필요한 곳은 영업 상태뿐이다 |
| 캐시 | 프로세스 메모리(기본) | — | Wagtail이 `wagtail_site_root_paths`를 캐시에 둔다 `[확인]` → 테스트마다 비운다 |

격리 복사본에서 Django 테스트 환경으로 실행해 확인한 것(2026-12-15, 레거시 판):

| 확인한 것 | 결과 |
|---|---|
| 트랜잭션 안에서 글 1개를 미발행 → 되돌리기 | 안: 목록 5 · API 29 · 상세 404 / 되돌린 뒤: 목록 6 · API 30 |
| 공개 모델 메서드로 글을 만들면(`add_child` → `save_revision().publish()`) | 상세 200, 목록에 나옴, 제목 · 본문으로 **검색됨**(색인 갱신 명령 불필요), 되돌리면 사라짐 |
| StreamField 본문을 JSON 문자열로 넣으면 | 화면에 그대로 그려짐 |
| 문의 제출 | 감사 화면, 제출 +1, 메모리 보관함에 메일 1통(제목 · 받는 이 일치), 되돌리면 +0 |
| 기본 테스트 클라이언트의 CSRF | **검사하지 않는다**(토큰 없이 200). 검사를 켠 클라이언트는 403 |
| 트랜잭션 밖에서 화면을 열면 | DB 파일이 바뀐다(검색 기록 등) → 모든 테스트는 트랜잭션 안에서 돈다 |

## 3. 구조와 계층

```
pytest.ini                        설정: 설정 모듈, 마커 등록, --strict-markers
tests/
├─ settings.py                    테스트 전용 설정(앱 설정을 불러와 DB · 미디어 자리만 바꾼다)
├─ conftest.py                    모든 도메인이 쓰는 Fixture · 수집 훅
├─ support/
│  ├─ cases.py                    Case 구조와 cases() — Parameterized의 유일한 입구
│  ├─ factories/                  도메인별 Factory (blog.py · breads.py · locations.py · base.py · media.py · auth.py)
│  ├─ states.py                   기존 페이지의 상태 바꾸기(미발행 · 초안 · 열람 제한 · 메뉴 숨김)
│  ├─ observe.py                  검증 도우미(보이는 글 뽑기, JSON 요청, 행 수 · 증가량)
│  └─ baseline.py                 기준값 읽기 · 견주기, DB 스냅샷
├─ baseline/                      레거시 기준값(JSON)
└─ {domain}/                      nav · blog · bread · loc · search · form · api · data · page · site · auth · admin
   ├─ conftest.py                 그 도메인만 쓰는 Fixture(있을 때만)
   └─ test_{주제}.py
```

의존 방향은 한쪽이다: `test_*.py` → `conftest.py` · `tests/support/` → Django · Wagtail · 앱 모델.
테스트 파일이 모델을 직접 만지지 않으므로, 판을 올릴 때 고칠 곳이 `tests/support/` 한 곳으로 모인다.

## 4. Fixture 기준

Fixture의 책임은 **환경**이다: 설정, 초기화, 정리, 격리. 업무 데이터를 만드는 일은 Factory의 책임이다(5절).

### 4.1 규칙

| 번호 | 규칙 | 이유 |
|---|---|---|
| FX-1 | Fixture는 `conftest.py`에만 둔다. 테스트 파일에는 정의하지 않는다 | 같은 준비 코드가 파일마다 생기는 것을 막는다 |
| FX-2 | pytest-django가 주는 것을 먼저 쓴다: `db` · `client` · `admin_client` · `settings` · `mailoutbox` · `django_user_model`. 같은 일을 하는 Fixture를 새로 만들지 않는다 | 판이 바뀌어도 도구가 차이를 흡수한다 |
| FX-3 | 범위는 **기본이 function**이다. session 범위는 "읽기만 하는 것"에만 쓴다(4.2절) | 범위가 넓은 Fixture가 상태를 가지면 테스트끼리 영향을 준다 |
| FX-4 | 준비한 것은 그 Fixture가 정리한다(`yield` 뒤). 테스트 본문에 정리 코드를 쓰지 않는다 | 테스트가 실패해도 정리가 돈다 |
| FX-5 | `autouse`는 격리 장치에만 쓴다(4.4절의 캐시 비우기 · 일련번호 초기화). 데이터를 만드는 Fixture는 autouse로 두지 않는다 | 테스트가 무엇에 기대는지 인자 목록에서 보여야 한다 |
| FX-6 | 설정 값은 `settings` Fixture로만 바꾼다. 전역 변수 · 환경 변수를 직접 고치지 않는다 | 테스트가 끝나면 자동으로 되돌아간다 |
| FX-7 | 한 도메인만 쓰면 `tests/{domain}/conftest.py`, 둘 이상이 쓰면 `tests/conftest.py`로 올린다. 같은 이름을 두 곳에 두지 않는다 | 가려짐(shadowing)으로 동작이 달라지는 것을 막는다 |
| FX-8 | Fixture 이름은 "주는 것"의 명사로 쓴다(`editor_client`, `frozen_now`). 한 Fixture는 한 가지만 준비한다 | 재사용 가능한 단위가 된다 |
| FX-9 | 원본 `bakerydemodb` · `bakerydemo/media/`에 쓰지 않는다. 외부 네트워크를 부르지 않는다 | 지켜야 할 데이터다(`AGENTS.md` 4.1절). 네트워크는 재현되지 않는다 |

### 4.2 범위

| 범위 | 쓰는 곳 | 조건 |
|---|---|---|
| session | 기준 DB · 미디어의 복사본 준비, 기준값 파일 읽기 | 만든 뒤 아무도 바꾸지 않는다(DB의 변경은 테스트마다 되돌린다) |
| function | 그 밖의 모든 것: 클라이언트, 역할별 로그인, 시각 고정, 메일 보관함, 설정 바꾸기 | 테스트가 끝나면 사라진다 |
| module · class | 쓰지 않는다 | 실행 순서에 따라 결과가 달라질 여지가 생긴다 |

### 4.3 표준 Fixture

체크리스트 6.3절의 이름을 그대로 쓴다. 달라진 것은 표 아래에 적었다.

| Fixture | 범위 | 준비 | 정리 · 격리 |
|---|---|---|---|
| `django_db_setup`(pytest-django 훅을 대체) | session | `bakerydemodb`와 미디어를 임시 폴더로 복사하고 설정이 그 복사본을 가리키게 한다. 복사본에 적용 안 된 마이그레이션이 있으면 적용한다(레거시에서는 0건). 판을 올릴 때 원본보다 복사본이 먼저 마이그레이션을 겪는다 | 임시 폴더는 pytest가 지운다. 원본은 읽기만 |
| `baseline_db` | function | `db`를 요청해 트랜잭션을 연다. DB를 쓰는 모든 테스트의 출발점 | 테스트가 끝나면 되돌린다 |
| `site_record` | function | Site의 호스트 · 포트가 기준값인지 확인하고 돌려준다 | 바꾸지 않는다 |
| `client` | function | pytest-django의 것. 테스트마다 새 클라이언트 | 쿠키 · 메시지가 남지 않는다 |
| `csrf_client` | function | CSRF 검사를 켠 클라이언트 — F-SITE-009와 토큰 사례 전용 | 같음 |
| `role_users` · `editor_client` · `moderator_client` · `nogroup_client` | function | 역할별 사용자를 Factory로 만들고 로그인한 클라이언트를 준다 | 사용자는 트랜잭션과 함께 사라진다 |
| `admin_client` | function | pytest-django의 것. 이름이 `admin`인 사용자가 있으면 그 사용자로 로그인한다 `[문서]` — 기준 데이터에 있다 | 같음 |
| `frozen_now` | function | (요일, 시각)을 받아 시계를 고정하는 함수를 준다 | 테스트가 끝나면 시계를 푼다 |
| `mailoutbox` | function | pytest-django의 것. 보낸 메일 목록 | 테스트마다 비워진다 |
| `baseline_store` | session | `tests/baseline/`의 기준값을 읽는다 | 쓰기는 레거시 판에서, 별도 명령으로만 |
| `db_snapshot` | function | 보존 대상 표의 행 수 · 값 · 원본 파일 해시를 뽑는 함수를 준다 | 읽기만 |

- 체크리스트의 `mail_outbox`는 pytest-django의 `mailoutbox`다(FX-2).
- 체크리스트의 `visible_text` · `api_get`은 상태가 없으므로 Fixture가 아니라 `tests/support/observe.py`의 함수로 둔다.
- 체크리스트의 `search_index_ready`는 필요 없을 가능성이 높다: 저장하면 색인이 따라간다 `[확인]`. 목표 판에서 달라지면 그때 넣는다.
- `csrf_client`와 역할별 클라이언트는 체크리스트에 없던 것이다. 기본 클라이언트가 CSRF를 검사하지 않는다는 확인 결과에서 나왔다.

### 4.4 독립성과 재현성을 보장하는 장치

| 위험 | 장치 | 근거 |
|---|---|---|
| 한 테스트의 DB 변경이 다음 테스트에 남는다 | 모든 테스트가 트랜잭션 안에서 돌고 끝나면 되돌린다 | `[확인]` |
| 화면을 열기만 해도 DB가 바뀐다(검색 기록 · 렌디션) | DB 접근은 `baseline_db`를 요청한 테스트에서만 된다(pytest-django가 그 밖의 접근을 막는다) | `[문서]` |
| 되돌려도 캐시는 남는다 | 테스트 앞뒤로 캐시를 비운다(autouse) | 캐시 키 존재 `[확인]` |
| 렌디션 파일이 원본 미디어 폴더에 생긴다 | 미디어 자리를 세션 임시 폴더로 바꾼다 | `[확인]` |
| 요일 · 시각에 따라 결과가 달라진다 | `frozen_now`. 시계를 고정하지 않은 영업 상태 검증은 금지 | 체크리스트 ⚠1 |
| Factory 일련번호가 실행 순서에 따라 달라진다 | 테스트마다 일련번호를 처음으로 돌린다(autouse) | — |
| 실행 순서에 기대는 테스트 | 단계 완료 때 전체 회귀를 정순 · 역순으로 한 번씩 돌려 결과가 같은지 본다(H-14) | — |
| 테스트가 원본을 건드린다 | 실행 전후로 원본 DB의 해시와 미디어 파일 수를 견준다(H-15) | — |
| 병렬 실행이 같은 복사본을 쓴다 | 병렬 실행은 쓰지 않는다(프로세스 하나) | 복사본이 파일 하나다 |

## 5. Factory 기준

Factory의 책임은 **업무 데이터**다: 한 모델의 유효한 행 하나를 기본값으로 만들고, 달라지는 값만 받는다.

### 5.1 규칙

| 번호 | 규칙 | 이유 |
|---|---|---|
| FA-1 | 모델 하나에 Factory 하나. 같은 모델을 만드는 두 번째 Factory를 두지 않는다 | 기본값이 갈라지는 것을 막는다 |
| FA-2 | 인자 없이 불러도 유효한 행이 나온다. 테스트는 **그 사례에 의미 있는 값만** 넘긴다 | 테스트 본문에 무관한 값이 없어야 무엇을 검증하는지 보인다 |
| FA-3 | 기본값은 결정적이다. 난수 · 현재 시각 · 가짜 데이터 생성기를 쓰지 않는다. 고유해야 하는 값은 일련번호로 만든다 | 재현성 |
| FA-4 | 정렬 · 필터에 쓰이는 값은 기본값에서 **명시**한다(발행일, 첫 발행 시각) | null · 동률이면 순서가 DB마다 다르다(체크리스트 6.5절) |
| FA-5 | 만든 값은 기준 데이터와 구별된다: 제목 · 이름은 `T ` 로, slug는 `t-`로 시작하고, 이메일은 `@example.com`이다 | 기준 데이터와 섞여 검색 · 목록 검증이 흔들리지 않는다. 공개 저장소에 실제 개인정보를 넣지 않는다 |
| FA-6 | 의존 데이터는 Factory가 해결한다(5.3절). 테스트가 부모 · 참조 행을 손으로 만들지 않는다 | 의존 관계가 한 곳에만 적힌다 |
| FA-7 | 모델은 앱 레지스트리에서 이름으로 얻고(`apps.get_model`), 페이지는 공개 메서드로만 다룬다(`add_child`, `save_revision().publish()`, `unpublish()`) | Wagtail의 import 경로는 판마다 다르다(`wagtail.core` → `wagtail`). 공개 메서드는 레거시에서 동작한다 `[확인]`, 목표 판은 `[미확인]` |
| FA-8 | 기존 행의 상태를 바꾸는 것은 Factory가 아니라 `tests/support/states.py`의 일이다(체크리스트의 `PageStateFactory`) | "만들기"와 "바꾸기"를 섞지 않는다 |
| FA-9 | Factory는 검증하지 않는다. 기대 결과를 계산해 돌려주지도 않는다 | 검증은 테스트와 `observe.py`의 책임이다 |

### 5.2 기본값과 재정의

- 재정의는 이름 있는 인자로만 한다: `BreadFactory(origin="Japan")`, `BlogPostFactory(date_published="2020-01-02", tags=["yeast"])`.
- 자주 쓰는 상태는 이름 붙인 선택지로 둔다: `live=False`(미발행), `with_hours="weekday_9_17"`(영업시간 묶음). 같은 인자 묶음이 두 번째 나오면 선택지로 올린다.
- 페이지 Factory의 기본 상태는 "발행됨"이다. 기준 데이터가 전부 발행 상태이기 때문이다.
- 경계값은 Factory 기본값에 넣지 않는다. 경계는 사례가 넘긴다(예: `title="x" * 255`).

### 5.3 의존 관계와 중복 생성 방지

| Factory | 부모 · 의존 | 해결 순서 |
|---|---|---|
| `BlogPostFactory` | 블로그 색인(부모), 저자 1명 이상, 태그 | 부모: 기준 데이터의 `/blog/` → 없으면 만든다. 저자: 넘긴 값 → 없으면 `PersonFactory` |
| `BreadFactory` | 빵 색인(부모), 원산지 · 종류 · 재료(모두 선택) | 부모: 기준 데이터의 `/breads/`. 원산지 등은 넘긴 이름으로 찾고 없으면 만든다 |
| `LocationFactory` · `OperatingHoursFactory` | 매장 색인(부모), 요일별 시간 행 | 부모: 기준 데이터의 `/locations/`. 시간 행은 매장에 딸려 만든다 |
| `PersonFactory` · `CountryFactory` · `BreadTypeFactory` · `IngredientFactory` · `TagFactory` | 없음(사람은 이미지 선택) | **이름으로 찾고 없을 때만 만든다** |
| `ImageFactory` · `DocumentFactory` · `CollectionFactory` | 컬렉션(부모) | 작은 실제 파일을 임시 미디어 폴더에 만든다. 컬렉션은 이름으로 찾고 없을 때만 만든다 |
| `FormFieldFactory` | 문의 페이지 | 기준 데이터의 `/contact-us/` |
| `RedirectFactory` · `TranslationFactory` | Site · Locale | 기준 데이터의 것 |
| 사용자(`UserFactory`) | 그룹(Editors · Moderators) | 그룹은 기준 데이터의 것을 **찾기만** 한다(권한이 거기에 붙어 있다) |

- **부모는 기준 데이터를 먼저 쓴다.** 색인 페이지를 테스트마다 새로 만들면 메뉴 · 홈 추천 · API 수가 함께 달라져 다른 기능의 기대값이 흔들린다.
- **참조 데이터는 자연 키로 찾고 없을 때만 만든다**(원산지 = 이름, 태그 = 이름, 그룹 = 이름). 같은 이름의 행이 둘 생기지 않는다.
- **고유해야 하는 값은 일련번호로 만든다**(slug, 사용자 이름). 일련번호는 테스트마다 처음으로 돌아간다(4.4절).
- 한 테스트에서 같은 의존 행이 여러 번 필요하면 한 번 만들어 넘긴다: `author = PersonFactory()` → 글 둘에 같은 `author`.

### 5.4 본문(StreamField) 데이터

`StreamBodyBuilder`가 블록 5종의 데이터를 **저장 형식(JSON)** 으로 만든다. 블록 클래스를 import하지 않는다.
JSON 문자열로 넣은 본문이 레거시에서 그려진다 `[확인]`. 목표 판에서 같은 방식이 되는지는 `[미확인]`이고, 달라지면 고칠 곳은 이 빌더 하나다.

## 6. Parameterized Testing 기준

### 6.1 쓰는 때와 쓰지 않는 때

| 번호 | 규칙 |
|---|---|
| PA-1 | **실행과 검증의 흐름이 같고 값만 다를 때** 쓴다. 사례를 늘릴 때는 함수를 복사하지 않고 행을 더한다 |
| PA-2 | 사례에 따라 `if`로 갈라지는 검증이 필요하면 흐름이 다른 것이다 → 테스트 함수를 나눈다 |
| PA-3 | 사례가 하나뿐이어도 같은 구조로 쓴다(행 하나). 테스트 ID를 붙이는 방법이 하나로 통일된다 |
| PA-4 | 사례 행은 `Case` 하나다. 맨 튜플 · 위치 인자로 쓰지 않는다 |
| PA-5 | 사례 목록은 그 테스트 함수 바로 위에 둔다. 응답 전체처럼 큰 기대값은 `tests/baseline/`에 두고 사례는 열쇠만 가진다 |
| PA-6 | 기대 결과는 사례에 **값으로** 적는다. 테스트 안에서 앱 코드를 불러 기대값을 계산하지 않는다 |
| PA-7 | 사례를 건너뛰게 하거나 실패를 허용하는 표시(`skip` · `xfail`)를 쓰지 않는다. 기대값이 틀렸다고 판단되면 멈추고 묻는다(`AGENTS.md` 2.3절) |

### 6.2 사례의 데이터 구조

체크리스트 6.2절의 네 단계(초기 상태 → 사전 데이터 → 입력 → 기대 결과)와 같은 순서다. 초기 상태는 Fixture가 맡고, 나머지 셋이 사례에 들어간다.

| 항목 | 필수 | 내용 |
|---|---|---|
| `tid` | 예 | 테스트 ID `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}`. pytest의 사례 ID로 그대로 쓰인다 |
| `kind` | 예 | 사례의 축. 아래 표의 값만 쓴다 |
| `setup` | 아니오 | 사전 데이터 — Factory · 상태 도우미에 넘길 값 |
| `input` | 예 | 입력 — URL, 쿼리 문자열, POST 본문, (요일, 시각) |
| `expect` | 예 | 기대 결과 — 상태 코드, 보이는 글, JSON 값, DB 증가량, 또는 기준값의 열쇠 |
| `why` | 예 | 이 사례를 고른 이유 한 줄(체크리스트 예시 표의 "선정 근거") |
| `also` | 아니오 | 주 기능 외에 함께 검증하는 기능 ID |
| `retired` | 아니오 | 없어진 사례. 줄을 지우지 않고 이 표시를 붙인다 — 수집되지 않지만 ID는 계속 차지한다 |

| 분류 | `kind` 값 | 뜻 |
|---|---|---|
| 정상값 | `정상` | 대표 입력 |
| 경계값 | `경계` · `직전` · `직후` | 제약이 바뀌는 지점과 그 양옆 |
| 예외값 | `비정상` · `누락` | 형식 · 범위 밖, 값이 없음 |
| 조건 | `권한` · `상태` | 역할 · 데이터 상태에 따라 달라짐 |

값의 이름은 체크리스트 6.6절과 같다. 체크리스트 예시 표의 한 줄이 사례 한 행이 된다.

### 6.3 테스트 ID와 기능 연결

- 테스트 함수에는 주 기능을 마커로 단다. 마커는 등록된 것만 쓸 수 있게 한다(`--strict-markers`) — 오타가 수집 단계에서 잡힌다.
- 사례의 `tid` 앞부분(`{DOMAIN}-{NNN}`)은 그 함수의 주 기능과 같아야 한다(`AGENTS.md` 4.2절).
- 끝 번호는 (기능, TYPE)마다 001부터 차례로 준다. 사례의 순서를 바꾸거나 파일을 옮겨도 번호는 그대로다. 없어진 번호는 다시 쓰지 않는다.
- TYPE은 흐름으로 정한다: 기능 하나의 동작 `FUNC` / 여러 기능에 걸친 연계(F-SITE-007 같은 것) `INT` / 기준값 파일과의 대조 `REG` / 성능 `PERF`.
- `tools/trace.py`가 테스트 파일을 실행하지 않고 읽어(마커와 `Case`의 글자 그대로) `specs/traceability.md`를 만든다. 그래서 `tid` · `kind` · `also` · `retired`와 마커의 기능 ID는 **문자열 상수**로 적는다(변수 · 계산식 금지). 구조는 `specs/MAPPING.md`에 있다.

### 6.4 모양 (예시 — 이 파일은 아직 없다)

체크리스트 F-FORM-003의 예시 표를 옮긴 것이다.

```python
# tests/form/test_validation.py
import pytest
from tests.support.cases import Case, cases
from tests.support.observe import contact_form, has_thanks, submission_count

CASES = [
    Case("T-FORM-003-FUNC-001", kind="누락",   input={"subject": ""},
         expect={"saved": 0, "thanks": False}, why="필수 항목"),
    Case("T-FORM-003-FUNC-002", kind="직후",   input={"subject": "x" * 256},
         expect={"saved": 0, "thanks": False}, why="최대 길이 + 1"),
    Case("T-FORM-003-FUNC-003", kind="비정상", input={"your_email": "not-an-email"},
         expect={"saved": 0, "thanks": False}, why="이메일 형식"),
]

@pytest.mark.feature("F-FORM-003")
@cases(CASES)
def test_invalid_contact_is_not_saved(case, baseline_db, client, mailoutbox):
    # Given — 유효한 문의에서 한 항목만 바꾼다
    before = submission_count()
    # When
    response = client.post("/contact-us/", contact_form(**case.input))
    # Then
    assert response.status_code == 200
    assert has_thanks(response) is case.expect["thanks"]
    assert submission_count() - before == case.expect["saved"]
    assert len(mailoutbox) == 0
```

## 7. 재사용 우선 절차

새 테스트를 쓰거나 사례를 늘릴 때 이 순서로 확인한다. 앞 단계에서 해결되면 뒤로 가지 않는다.

| 번호 | 확인할 것 | 해결되면 |
|---|---|---|
| RU-1 | 같은 흐름의 테스트 함수가 이미 있는가 | 사례 행만 더한다(PA-1) |
| RU-2 | 필요한 환경을 주는 Fixture가 있는가(pytest-django의 것 포함) | 그것을 쓴다 |
| RU-3 | 필요한 데이터를 만드는 Factory가 있는가 | 인자로 재정의한다. 같은 인자 묶음이 두 번째 나오면 선택지로 올린다(5.2절, `AGENTS.md` 2.3절) |
| RU-4 | 필요한 검증이 `observe.py` · `baseline.py`에 있는가 | 그것을 쓴다 |
| RU-5 | 없으면 **공통 자리에** 새로 만든다. 테스트 파일 안에 만들지 않는다 | 같은 변경 안에서 이 문서의 표(4.3절 · 5.3절)에 줄을 더한다 |

변경 설명에는 "무엇을 재사용했고 무엇을 새로 만들었는지, 새로 만든 이유"를 한 줄씩 적는다. 리뷰가 이것을 본다.

## 8. 리뷰와 하네스 검증 대상

### 8.1 하네스가 자동으로 잡는 것

테스트를 돌리기 전에 먼저 돌리고, 위반이 하나라도 있으면 실패로 본다(`AGENTS.md` 4.2절).
지금 `tools/trace.py check`가 잡는 것은 H-01 · H-02 · H-03 · H-04 · H-12다. 나머지(H-05~H-11, H-13~H-15)는 테스트를 처음 만드는 걸음에서 도구에 더한다(아직 없다).

| 번호 | 잡는 것 | 방법 | 관련 규칙 |
|---|---|---|---|
| H-01 | 테스트 ID의 형식 위반 · 중복, ID 없는 테스트 | 테스트 파일 읽기 | 6.3절 |
| H-02 | `tid` 앞부분이 함수의 주 기능과 다름. 명세에 없거나 `retired`인 기능을 가리킴 | 테스트 파일 읽기 + 명세 | 6.3절 |
| H-03 | 테스트 없는 기능(범위 안), 기능 없는 테스트 | 테스트 파일 읽기 + 명세 | `AGENTS.md` 4.2절 |
| H-04 | 승인되지 않은 DOMAIN · TYPE · `kind` 값 | 테스트 파일 읽기 + 용어 목록 | 6.2절 |
| H-05 | 테스트 파일이 `pytest` · 표준 라이브러리 · `tests.support` 밖의 것을 import(Django · Wagtail · 앱 모듈) | 정적 | FA-7 |
| H-06 | 테스트 파일 안의 Fixture 정의 | 정적 | FX-1 |
| H-07 | 테스트 · conftest에서 모델을 직접 만들거나 고침(`objects.create`, `.save()`, `.delete()`, `add_child`) | 정적 | FA-6 · FA-8 |
| H-08 | 같은 모델을 만드는 Factory가 둘 이상. 같은 이름의 Fixture가 두 conftest에 있음 | 정적 | FA-1 · FX-7 |
| H-09 | 본문이 같은 테스트 함수가 둘 이상(이름 · 상수만 다른 복사본) | 정적(구문 트리 비교) | PA-1 |
| H-10 | `cases()`를 거치지 않은 parametrize, `why`가 빈 사례 | 정적 | PA-4 |
| H-11 | 금지된 것: `skip` · `skipif` · `xfail`, `time.sleep`, 난수, 고정하지 않은 현재 시각, 네트워크 호출, module · class 범위 Fixture | 정적 | PA-7 · FA-3 · FX-3 · FX-9 |
| H-12 | 전에 있던 테스트 ID가 사라짐(`retired` 표시 없이 지움), `retired`였던 ID의 재사용 | 직전 커밋의 `traceability.md`와 대조 | 6.2절 |
| H-13 | 쓰이지 않는 Fixture · Factory · 검증 도우미 | 정적(경고) | RU-5 |
| H-14 | 실행 순서에 따라 결과가 달라짐 | 실행(단계 완료 때 정순 · 역순) | 4.4절 |
| H-15 | 원본 DB · 미디어가 바뀜 | 실행(전후 해시 · 파일 수) | FX-9 |

### 8.2 리뷰가 보는 것 (도구로는 판단할 수 없는 것)

- 검증이 밖에서 보이는 것만 보는가. 판이 달라도 같은 관측점인가(체크리스트 6.5절).
- 사례의 `kind`와 `why`가 실제 내용과 맞는가. 정상값만 있고 경계 · 예외가 빠지지 않았는가.
- 새로 만든 Fixture · Factory · 도우미가 기존 것으로 대신할 수 없었는가(RU-1~5의 설명이 변경에 적혀 있는가).
- 한 테스트가 한 가지 흐름만 검증하는가. 사례에 따른 분기가 숨어 있지 않은가(PA-2).
- 기대값이 관측에서 왔는가. 통과시키려고 기대값을 고친 흔적이 없는가.
- Factory 기본값이 특정 테스트의 기대값에 맞춰져 있지 않은가(FA-2 · FA-9).

## 9. 확인한 것과 확인하지 못한 것

| 구분 | 내용 |
|---|---|
| `[확인]` | 2절 아래 표의 6가지(레거시 판, 격리 복사본, Django 자체 테스트 도구로 실행) |
| `[문서]` | pytest-django 4.14.0: 테스트는 기본으로 `DEBUG=False`(`django_debug_mode`로 바꿀 수 있다), DB 접근은 요청한 테스트에서만 허용, 기존 DB를 쓰도록 `django_db_setup`을 대체하는 방법, `client` · `admin_client` · `db` · `settings` · `mailoutbox` 제공, 지원 범위는 Django 5.2 · 6.0 · Python 3.10 이상 · pytest 7.0 이상 |
| `[해석]` | 키트의 uv로 풀어 본 버전(설치 안 함, 기준일 2026-12-05): 레거시 · 목표(6.0, 6.1) 모두 pytest 9.2.0 · pytest-django 4.14.0 · freezegun 1.5.5 · factory-boy 3.3.3. `wagtail-factories`는 4.0.0(레거시) / 4.5.0(목표) |
| `[미확인]` | pytest · pytest-django · factory_boy · freezegun이 레거시 판에서 실제로 도는지(설치하지 않았다) |
| `[미확인]` | pytest-django의 트랜잭션 격리가 "기존 DB 복사본" 방식에서도 위 확인 결과와 같게 동작하는지(확인은 Django의 트랜잭션으로 했다) |
| `[미확인]` | 목표 판에서의 전부: 공개 메서드로 페이지 만들기, JSON 본문, 저장 시 색인 갱신, 검색 기록 모델의 자리, 복사본에 마이그레이션을 적용하는 데 걸리는 시간 |
| `[미확인]` | freezegun이 `locations/models.py`의 `datetime.now()`를 고정하는지 |
