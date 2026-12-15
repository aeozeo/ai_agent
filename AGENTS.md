# AGENTS.md — bakerydemo 현대화

이 저장소에서 일하는 에이전트가 따르는 규칙이다. `CLAUDE.md`는 이 파일을 불러오기만 한다(규칙은 여기 한 곳에만 쓴다).
요청의 원문은 `notes/request.md`다. 이 파일과 요청서가 어긋나면 요청서가 이긴다 — 그리고 어긋났다고 사용자에게 알린다.

## 0. 자원 맥락 (2026-12-15 측정)

| 항목 | 값 |
|---|---|
| OS | Windows 11 Pro 10.0.26300, 64비트 |
| CPU · 메모리 | AMD Ryzen 7 3700X (8코어 16스레드) · RAM 32GB |
| 디스크 | C: 여유 약 160GB |
| 셸 | PowerShell 7 (기본). Git Bash도 쓸 수 있다 |
| 도구 | git 2.56 · gh 2.106 · node 26 · uv 0.13 |
| 없는 것 | Docker(→ `Dockerfile` · `docker-compose.yml` 경로는 이 PC에서 검증할 수 없다) · pytest · ruff |
| 저장소 | `C:\ai_agent\lab\modernize\bakerydemo` — 키트 폴더 `..`(`modernize`) 안에 있다 |
| 원격 | `origin` = `github.com/aeozeo/ai_agent` (**공개** 저장소) |

Python은 세 벌이고 쓰임이 다르다.

| Python | 자리 | 쓰임 |
|---|---|---|
| 3.10.22 | `..\.tools\python\` → `.venv` | 레거시 앱 실행(지금의 가상환경) |
| 3.12.16 | `..\.tools\python\` | 목표 판 가상환경을 만들 때 쓴다(이미 받아져 있다) |
| 3.14 (시스템) | `py` | 키트 도구(`..\setup\*.py`)를 돌릴 때만 쓴다. 앱에는 쓰지 않는다 |

자주 쓰는 명령(저장소 루트에서):

```powershell
.\.venv\Scripts\python.exe manage.py runserver 8040      # 레거시 서버 (키트 약속 포트 8040)
.\.venv\Scripts\python.exe manage.py check
py ..\setup\kituv.py pip list -p .venv                    # 패키지 작업은 kituv로 (캐시가 키트 안에 남는다)
.\.venv\Scripts\python.exe tools\trace.py check          # 매핑 · ID 검증 (테스트를 돌리기 전에 먼저)
.\.venv\Scripts\python.exe tools\trace.py run            # 바뀐 코드의 영향 범위 테스트만 (--all 이면 전체 회귀)
```

## 1. 현황 · 문제 · 목표

**현황** — 2022년 원본 그대로다(태그 `legacy-start`, 커밋 `e6ce35a`).

- Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22 · jQuery 1.12.4 · Bootstrap 3.3.7
- 앱 5개: `base` · `blog` · `breads` · `locations` · `search`. DB는 SQLite(`bakerydemodb`, 페이지 30 · 이미지 37)
- 테스트 0개. 린트 설정은 `setup.cfg`의 flake8뿐

**문제**

- 테스트가 없어 "올린 뒤에도 그대로"를 증명할 수단이 없다. 테스트가 먼저다.
- 주 버전을 여러 단계 건너뛴다. 이미 아는 걸림돌: `wagtail.core` 경로 · `wagtail.contrib.modeladmin` · `wagtailfontawesome`. 전체 목록은 조사 단계에서 확정한다(추측으로 고치지 않는다).
- `base.py`에 개발용 값이 박혀 있다(`DEBUG = True`, `SECRET_KEY`, debug toolbar 상시 등록).

**목표** — `notes/request.md`가 기준이다. Wagtail 8.1 · Django 6 · Python 3.12로 올리고, 요청서의 「유지할 기능」 8개가 그대로여야 한다.
Django 6의 마이너 판(6.0 / 6.1)은 요청서에 없다 → 고르기 전에 묻는다.

**단계** — 앞 단계의 완료 조건을 채우기 전에는 다음으로 넘어가지 않는다.

| 단계 | 하는 일 | 완료 조건 |
|---|---|---|
| S0 하네스 | 이 문서 · 권한 · 폴더 뼈대 · ID 검증 도구 | 검증 도구가 돈다 |
| S1 명세 | 기능 명세 체크리스트에 기능 ID 부여 | 사용자가 명세를 승인 |
| S2 기준 테스트 | 레거시 판에서 기능 테스트 작성 | **레거시에서 전부 통과** + 기준값 저장 |
| S3 올리기 | 조사 → 경로 승인 → 한 번에 한 걸음씩 | 걸음마다 영향 범위 테스트 통과 |
| S4 통합 | 전체 회귀 · 데이터 대조 · 최종 보고 | 전체 통과, 실패 0 |

## 2. 보고 · 문서 · 테스트

### 2.1 답변과 보고 형식

모든 답변은 이 순서를 지킨다.

1. **결론 3줄** — 두괄식. 무엇을 했고, 결과가 무엇이고, 다음이 무엇인지.
2. **반드시 알아야 할 것** — 별도 항목으로, 항목마다 이유를 한두 문장 붙인다. 사용자의 결정이 필요한 것, 되돌리기 어려운 것, 요청과 달라진 것, 실패·미검증이 여기에 온다. 없으면 "없음"이라고 쓴다.
3. **상세** — 필요한 만큼만. 단계가 여럿이면 번호를 매겨 차례대로 설명한다.

- 확인한 것과 추정한 것을 섞지 않는다. 돌려 보지 않은 것은 "미확인"이라고 쓴다.
- 테스트 결과는 통과 · 실패 · 건너뜀의 수를 숫자로 적는다. 실패는 출력을 그대로 붙인다.
- 단계(S0~S4)를 마칠 때마다 `notes/reports/`에 보고서를 남긴다(같은 형식).

### 2.2 md 파일 체계

| 자리 | 내용 | 쓰는 이 |
|---|---|---|
| `AGENTS.md` | 규칙(이 파일) | 사용자 승인 후 에이전트 |
| `notes/request.md` | 요청 원문 | 사용자만. 에이전트는 고치지 않는다 |
| `notes/decisions.md` | 사용자가 내린 결정(날짜 · 결정 · 이유) | 에이전트가 덧붙인다(기존 줄은 고치지 않는다) |
| `notes/reports/S{n}-{주제}.md` | 단계 보고서 | 에이전트 |
| `specs/FEATURE_CHECKLIST.md` | 기능 명세 체크리스트(기능 ID의 원본) | 사용자 승인 후 에이전트 |
| `specs/TEST_STANDARDS.md` | Fixture · Factory · Parameterized 공통 기준 | 사용자 승인 후 에이전트 |
| `specs/MAPPING.md` | 기능 ↔ 소스 ↔ 테스트 매핑의 구조 · 갱신 규칙 · 수정 워크플로우 | 사용자 승인 후 에이전트 |
| `specs/trace-map.json` | 기능 → 직접 소스 매핑의 원본(기계가 읽는다) | 에이전트(코드 · 기능이 바뀌는 같은 변경 안에서) |
| `specs/traceability.md` | 기능 ↔ 소스 ↔ 테스트 매핑 표 | `tools/trace.py build`가 만든다(손으로 고치지 않는다) |
| `specs/glossary.md` | 승인된 DOMAIN · TYPE 용어 사전(아직 없다) | 사용자 승인 후 에이전트 |

- 문서는 한국어로 쓰고, 첫 줄 제목 아래 두세 줄 요약으로 시작한다.
- 같은 사실을 두 문서에 쓰지 않는다. 필요하면 경로로 가리킨다.
- 사용자가 청하지 않은 계획서 · 분석 문서는 만들지 않는다.

### 2.3 테스트 설계

1. **명세가 먼저** — `specs/FEATURE_CHECKLIST.md`의 기능마다 고유 ID를 준다. 테스트를 쓰거나 늘리기 전에 적용할 표준을 사용자에게 설명한다.
2. **Given–When–Then** — 모든 기능 테스트는 입력 데이터(Given) · 동작 실행(When) · 결과(Then)로 쓴다. 검증은 밖에서 보이는 것만 한다: HTTP 상태, 응답 본문과 JSON, 화면에 보이는 글, DB에 남은 결과.
   내부 구현(Wagtail · Django의 내부 클래스 · 비공개 함수 · 템플릿 이름)에 기대지 않는다 — 같은 테스트가 레거시 판과 목표 판 양쪽에서 돌아야 하기 때문이다.
3. **공통화** — 테스트 데이터 준비 · 실행 환경 설정 · 결과 검증은 `tests/conftest.py`와 `tests/support/`에 한 번만 만든다. 테스트 파일에 같은 준비 코드가 두 번 나오면 공통으로 올린다.
4. **Parameterized** — 같은 기능의 사례를 늘릴 때는 테스트 함수를 복사하지 않고 `pytest.mark.parametrize`에 입력값과 기대 결과를 한 줄 더한다. 사례마다 테스트 ID가 붙는다.
5. **선별 실행** — 코드를 고치는 모든 걸음은 `tools/trace.py run`으로 검증한다. 도구가 git diff에서 "바뀐 코드 → 직 · 간접으로 걸린 기능 → 테스트"를 찾아 그것만 돌린다.
   영향 범위를 확정할 수 없는 변경(설정 · 패키지 · 마이그레이션 · 매핑에 없는 소스 · 지워진 파일)은 도구가 전체를 돌린다. 단계 완료와 최종 병합 전에는 `tools/trace.py run --all`로 전체 회귀를 돌린다.
   구조와 걸음별 순서는 `specs/MAPPING.md`에 있다.
6. **기준값** — 올리기 전의 관측 결과(API 응답, 글 목록 순서, 페이지 · 이미지 수)를 `tests/baseline/`에 저장하고, 올린 뒤 같은 값과 견준다. 기준값은 레거시 판에서만 만든다.

- Fixture · Factory · Parameterized의 세부 기준은 `specs/TEST_STANDARDS.md`를 따른다. 테스트를 쓰거나 늘릴 때는 `.claude/skills/build-tests`의 순서를 따른다.
- 테스트를 통과시키려고 기대값을 고치거나 테스트를 건너뛰게 하지 않는다. 기대값이 틀렸다고 판단되면 멈추고 묻는다.
- 테스트는 원본 `bakerydemodb`를 건드리지 않는다(테스트용 DB나 복사본을 쓴다).

## 3. 프로젝트 구조

아래가 목표 구조다. ★는 아직 없고 단계를 밟으며 만든다. 새 최상위 폴더는 이 그림에 먼저 넣고(사용자 승인) 만든다.

```
bakerydemo/                      저장소 루트
├─ AGENTS.md · CLAUDE.md         규칙 · 불러오기
├─ notes/                        사람과 주고받는 글
│  ├─ request.md                 요청 원문
│  ├─ decisions.md            ★  결정 기록
│  └─ reports/                ★  단계 보고서
├─ .claude/skills/build-tests/   테스트 구축 순서(스킬)
├─ specs/                        명세 (ID의 원본)
│  ├─ FEATURE_CHECKLIST.md       기능 체크리스트
│  ├─ TEST_STANDARDS.md          테스트 구축 공통 기준
│  ├─ MAPPING.md                 매핑의 구조 · 갱신 규칙
│  ├─ trace-map.json             기능 → 직접 소스 (매핑 원본)
│  ├─ traceability.md            기능 ↔ 소스 ↔ 테스트 (도구가 생성)
│  └─ glossary.md             ★  DOMAIN · TYPE 용어 사전
├─ tests/                     ★
│  ├─ conftest.py                공통 픽스처 · 환경 설정
│  ├─ support/                   데이터 준비 · 검증 도우미
│  ├─ baseline/                  레거시 기준값
│  └─ {domain}/test_*.py         도메인별 테스트
├─ tools/                        하네스 도구
│  └─ trace.py                   매핑 검증 · 영향 범위 · 선별 실행
├─ bakerydemo/                   Django 프로젝트
│  ├─ settings/                  base · dev · production
│  ├─ base/ blog/ breads/ locations/ search/   앱
│  ├─ templates/ static/         화면
│  ├─ urls.py · api.py · wsgi.py
│  └─ media/                     업로드 (git 무시)
├─ requirements/                 base.txt · production.txt
├─ manage.py
└─ bakerydemodb                  SQLite DB (git 무시 — 지켜야 할 데이터)
```

## 4. 제약과 공통 기준

### 4.1 반드시 지킬 것

- **모호하거나 지시가 서로 충돌하면 추측하지 말고 반드시 사용자에게 되묻는다.** 요청서 · 이 문서 · 대화의 지시가 어긋날 때도 마찬가지다.
- 유지할 기능의 동작을 바꾸지 않는다. 바꿔야만 올릴 수 있으면 멈추고 묻는다.
- 키트 폴더(`..`) 밖을 바꾸지 않는다: 전역 설치 · PATH · 레지스트리 · 시스템 Python 변경 금지. 패키지는 `kituv`로, 가상환경 안에만 넣는다.
- `bakerydemodb`와 `bakerydemo/media/`는 지켜야 할 데이터다. 마이그레이션처럼 DB를 바꾸는 일 앞에는 복사본을 먼저 남긴다.
- 태그 `legacy-start`와 그 커밋은 옮기거나 고쳐 쓰지 않는다.
- 커밋 · 푸시는 사용자가 청할 때만 한다. 원격은 공개 저장소다 — 비밀 값 · 개인정보가 든 파일을 올리지 않는다.
- 한 번에 한 걸음: 한 변경에는 한 가지 목적만 담고, 걸음마다 영향 범위 테스트를 돌린 뒤 다음으로 간다.
- 요청에 없는 정리 · 리팩터링 · 디자인 변경은 하지 않는다. 눈에 띄면 보고에 적는다.

### 4.2 ID 규칙

| 대상 | 형식 | 예 |
|---|---|---|
| 기능 | `F-{DOMAIN}-{NNN}` | `F-BLOG-001` |
| 테스트 | `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` | `T-BLOG-001-FUNC-002` |

- 영문 대문자와 3자리 고정 숫자만 쓴다. 테스트 ID의 앞부분(`{DOMAIN}-{NNN}`)은 그 테스트가 주로 검증하는 기능의 ID와 같다.
- DOMAIN과 TYPE은 `specs/glossary.md`에 승인된 값만 쓴다. 새 값은 사용자 승인 후 사전에 먼저 넣는다.

| DOMAIN (처음 값 — 요청서의 8개 기능) | 뜻 |
|---|---|
| `NAV` · `BLOG` · `BREAD` · `LOC` | 메뉴 · 블로그 · 빵 · 매장 |
| `SEARCH` · `FORM` · `API` · `DATA` | 검색 · 문의 · 외부 연동 API · 데이터 보존 |

| TYPE | 뜻 |
|---|---|
| `FUNC` | 기능 하나의 동작 |
| `INT` | 여러 기능 · 구성요소가 이어진 흐름 |
| `REG` | 기준값과의 대조(회귀) |
| `PERF` | 성능 |

- **고유 · 불변**: ID는 저장소 안에서 하나뿐이다. 리팩터링 · 파일 이동 · 이름 변경에도 ID는 그대로 둔다.
- **재사용 금지**: 없어진 기능 · 테스트는 줄을 지우지 않고 상태를 `retired`로 바꾼다. 그 번호는 다시 쓰지 않는다.
- **매핑**: 모든 테스트는 검증하는 기능 ID를 밝힌다. 한 테스트가 여러 기능을 검증하면 그 전부를 밝힌다. 기능 ↔ 소스 ↔ 테스트의 다대다 관계는 원본 세 곳(체크리스트 · `specs/trace-map.json` · 테스트 코드)에서 `specs/traceability.md`로 만들어진다.
- **동기화와 확장**: 기능 · 테스트 · 소스 파일 · 클래스 · 함수를 더하거나 바꾸거나 없애면 **같은 변경 안에서** 매핑을 함께 맞추고 `tools/trace.py build`로 `specs/traceability.md`를 다시 만든다. 무엇이 바뀌면 무엇을 고치는지는 `specs/MAPPING.md` 6절에 있다. 매핑을 맞추지 않은 변경은 끝난 것이 아니다.
- **자동 검증**: `tools/trace.py check`가 ID 중복 · 형식 위반 · 끊어진 참조 · 매핑에 없는 소스 · 사라진 ID · 낡은 매핑 문서를 잡는다. 테스트를 돌리기 전에 먼저 돌리고, 위반이 있으면 실패로 본다(`run`은 위반이 있으면 테스트를 돌리지 않는다).
- **누락 보고**: `check`가 내는 누락(테스트 없는 기능, 기능에 걸리지 않은 심볼, 규칙 없는 파일)과 `run`이 내는 "영향받지만 테스트가 없는 기능"은 매번 보고의 「반드시 알아야 할 것」에 수와 함께 적는다.
