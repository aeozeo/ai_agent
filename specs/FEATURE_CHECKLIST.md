# FEATURE_CHECKLIST — bakerydemo 기능 중심 체크리스트

레거시 판(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22)이 제공하는 기능 85개를 사용자 · 외부 시스템이 관측할 수 있는 동작 단위로 정의했다.
기능 · 확장성(데이터) · 보안 세 관점의 분석을 합쳤고, 기대 결과는 격리 서버에서 실제로 요청해 얻은 값이다(조사일 2026-12-15).
이 문서는 설계다. 테스트 데이터 · 테스트 코드 · 소스 변경은 하지 않았다.

## 0. 읽는 법

- **기능 ID**: `F-{DOMAIN}-{NNN}` (`AGENTS.md` 4.2절). 기능이 없어지면 줄을 지우지 않고 상태를 `retired`로 바꾼다.
- **범위 표지**: `필수` = `notes/request.md`의 유지할 기능 8개에 직접 해당 / `인접` = 그 기능의 예외 · 경계 · 연계 / `밖` = 요청서에 없는 기능.
- **확인 수준**: `확인` = 격리 서버에서 실행해 봄 / `일부` = 일부만 실행 / `코드만` = 코드로만 읽음.
- **역할**: V 비로그인 방문자 · E 편집자(Editors) · M 중재자(Moderators) · A 관리자(superuser) · C 외부 API 소비자.
- **⚠** = 기존 버그로 의심되거나 사용자 결정이 필요한 동작. 번호는 9절을 가리킨다.
- 코드 경로는 `bakerydemo/` 기준이다(예: `blog/models.py` = `bakerydemo/blog/models.py`).
- 기능 블록의 항목은 모두 같다: 목적 · 사전 조건 · 입력과 행동 · 기대 결과 · 데이터와 구축 · 예시(입력 → 기대 결과, 선정 근거) · 근거.

## 1. 결정이 필요한 것

체크리스트를 테스트로 옮기기 전에 사용자가 정해야 한다. 정해지기 전까지 해당 기대 결과는 "레거시 관측값"일 뿐 합격 기준이 아니다.

| # | 결정할 것 | 왜 | 걸린 기능 |
|---|---|---|---|
| D1 | 새 DOMAIN 4개(`PAGE` · `SITE` · `AUTH` · `ADMIN`) 승인 | 기존 8개에 맞지 않는 기능이 40개다(PAGE 6 · SITE 11 · AUTH 14 · ADMIN 9). 용어 사전은 승인된 값만 쓴다 | 2절 |
| D2 | 테스트 범위: `필수` 20개만 / `인접`까지 / 전부 | 요청서의 8개는 방문자 화면 위주다. 관리자 · 권한은 요청서에 없다 | 3절 |
| D3 | 화 · 목요일은 항상 "closed"로 나온다 — 그대로 둘지 | 요일 코드 불일치(⚠1). "그대로"가 버그까지 포함하는지 | F-LOC-003 |
| D4 | 검색 결과의 합격 기준: 전체 일치 / 맞는 항목 포함 | 지금 결과에 오탐이 섞여 있다(⚠2). 판을 올리면 사라질 수 있다 | F-SEARCH-002 |
| D5 | 검색 이상 입력의 500 — 기대값으로 잠글지 | 공백만 · 큰따옴표 입력에 500(⚠3). 올리면 고쳐질 수 있다 | F-SEARCH-005 |
| D6 | "DB가 그대로"의 대조 범위 | 방문만으로 바뀌는 표가 있고(6.4절), StreamField 저장 형식은 올리면 바뀐다 | F-DATA-001~003 |
| D7 | API URL 값의 기준: Site 레코드 값(`127.0.0.1:8000`)으로 잠글지 | `detail_url` · `html_url`이 요청 주소가 아닌 Site 레코드에서 나온다(⚠9) | F-API-001 · 002 |
| D8 | ☰ 단추를 무엇으로 검증할지 | 브라우저가 있어야 관측된다. 지금은 코드로만 읽었다 | F-NAV-003 |
| D9 | 문서 이름: `AGENTS.md`는 `specs/features.md`, 이 파일은 `specs/FEATURE_CHECKLIST.md` | 지시가 서로 달랐다. 2026-12-15 사용자가 지정한 이 파일 이름으로 `AGENTS.md`를 맞췄다 — 반대로 정하면 되돌린다 | — |

## 2. DOMAIN

| DOMAIN | 뜻 | 상태 | 기능 수 |
|---|---|---|---|
| `NAV` | 메뉴 · 빵부스러기 · 바닥글 | 기존 | 7 |
| `BLOG` | 블로그 목록 · 태그 · 글 | 기존 | 5 |
| `BREAD` | 빵 목록 · 상세 | 기존 | 3 |
| `LOC` | 매장 · 영업시간 | 기존 | 5 |
| `SEARCH` | 사이트 검색 | 기존 | 7 |
| `FORM` | 문의 폼 | 기존 | 5 |
| `API` | 외부 연동 API v2 | 기존 | 9 |
| `DATA` | 데이터 보존 | 기존 | 4 |
| `PAGE` | 홈 · 일반 페이지 · 갤러리 · 본문 블록 | **제안(승인 대기)** | 6 |
| `SITE` | 사이트맵 · 오류 화면 · 파일 제공 · 발행 상태 연계 · 횡단 보안 동작 | **제안(승인 대기)** | 11 |
| `AUTH` | 로그인 · 세션 · 역할별 권한 · 열람 제한 | **제안(승인 대기)** | 14 |
| `ADMIN` | 편집자 화면(Wagtail 관리자) | **제안(승인 대기)** | 9 |

## 3. 기능 한눈에 보기

상태는 모두 `active`다. 없어진 기능은 줄을 지우지 않고 ⚠ 칸에 `retired`를 적는다(`tools/trace.py`가 이 표를 읽는다 — 구조는 `specs/MAPPING.md`).

| ID | 기능 | 범위 | 확인 | ⚠ |
|---|---|---|---|---|
| F-NAV-001 | 위 메뉴 항목 | 필수 | 확인 | |
| F-NAV-002 | 전 화면 도달 | 필수 | 확인 | |
| F-NAV-003 | 좁은 화면 ☰ 단추 | 필수 | 코드만 | D8 |
| F-NAV-004 | 현재 구역 표시 | 밖 | 확인 | |
| F-NAV-005 | 하위 메뉴 | 밖 | 일부 | |
| F-NAV-006 | 빵부스러기 | 밖 | 확인 | |
| F-NAV-007 | 바닥글 | 밖 | 확인 | |
| F-BLOG-001 | 글 목록과 순서 | 필수 | 확인 | |
| F-BLOG-002 | 태그 목록 | 필수 | 확인 | |
| F-BLOG-003 | 태그별 글 | 필수 | 확인 | ⚠6 |
| F-BLOG-004 | 태그 경로 예외 처리 | 인접 | 확인 | |
| F-BLOG-005 | 글 상세 | 인접 | 확인 | |
| F-BREAD-001 | 빵 목록(원산지 · 종류) | 필수 | 확인 | |
| F-BREAD-002 | 빵 상세(원산지 · 종류 · 재료) | 필수 | 확인 | |
| F-BREAD-003 | 빵 목록 페이지 나눔 | 인접 | 확인 | ⚠8 |
| F-LOC-001 | 매장 목록 | 인접 | 확인 | |
| F-LOC-002 | 영업시간 표 | 필수 | 확인 | |
| F-LOC-003 | 영업 상태 문구 | 필수 | 확인 | ⚠1 · D3 |
| F-LOC-004 | 주소와 지도 | 인접 | 일부 | ⚠15 |
| F-LOC-005 | 위경도 입력 규칙 | 밖 | 일부 | |
| F-SEARCH-001 | 헤더 검색창 | 인접 | 일부 | |
| F-SEARCH-002 | 검색 결과 | 필수 | 확인 | ⚠2 · D4 |
| F-SEARCH-003 | 검색 범위 | 필수 | 확인 | |
| F-SEARCH-004 | 빈 검색 · 무결과 | 인접 | 확인 | |
| F-SEARCH-005 | 검색어 이스케이프와 이상 입력 | 인접 | 확인 | ⚠3 · D5 |
| F-SEARCH-006 | 결과 쪽 나눔 | 인접 | 일부 | ⚠8 |
| F-SEARCH-007 | 검색어 기록 | 밖 | 확인 | |
| F-FORM-001 | 문의 화면 | 필수 | 확인 | |
| F-FORM-002 | 문의 제출 → 감사 화면 | 필수 | 확인 | ⚠7 |
| F-FORM-003 | 입력 검증 | 인접 | 확인 | ⚠7 |
| F-FORM-004 | 제출 저장 · 열람 · 내보내기 | 인접 | 일부 | |
| F-FORM-005 | 문의 알림 메일 | 인접 | 일부 | |
| F-API-001 | 페이지 목록 | 필수 | 확인 | ⚠9 · D7 |
| F-API-002 | 페이지 상세 | 필수 | 확인 | ⚠9 |
| F-API-003 | 거르기 · 정렬 · 쪽 나눔 | 인접 | 확인 | |
| F-API-004 | 경로로 찾기 | 인접 | 확인 | ⚠9 |
| F-API-005 | 파라미터 검증과 오류 응답 | 인접 | 확인 | ⚠3 |
| F-API-006 | 읽기 전용 | 인접 | 확인 | |
| F-API-007 | 노출 범위 | 인접 | 확인 | |
| F-API-008 | 이미지 목록 · 상세 | 밖 | 확인 | |
| F-API-009 | 문서 목록 | 밖 | 일부 | |
| F-DATA-001 | 페이지 보존 | 필수 | 확인 | D6 |
| F-DATA-002 | 이미지 보존 | 필수 | 확인 | D6 |
| F-DATA-003 | 부속 데이터와 관계 보존 | 인접 | 확인 | D6 · ⚠14 |
| F-DATA-004 | 초기 데이터 적재 명령 | 밖 | 코드만 | |
| F-PAGE-001 | 홈 머리 구역 | 필수 | 확인 | ⚠10 |
| F-PAGE-002 | 홈 추천 구역 | 필수 | 확인 | ⚠11 |
| F-PAGE-003 | 일반 페이지(About) | 밖 | 확인 | ⚠16 |
| F-PAGE-004 | 갤러리 | 밖 | 확인 | ⚠16 |
| F-PAGE-005 | 본문 블록 | 밖 | 일부 | |
| F-PAGE-006 | 제목 · 설명 · body 클래스 | 밖 | 확인 | ⚠5 |
| F-SITE-001 | 사이트맵 | 밖 | 확인 | ⚠9 |
| F-SITE-002 | 오류 화면 | 밖 | 일부 | |
| F-SITE-003 | 정적 · 미디어 파일 | 밖 | 일부 | |
| F-SITE-004 | 끝 슬래시 보정 | 밖 | 확인 | |
| F-SITE-005 | 리다이렉트 | 밖 | 확인 | |
| F-SITE-006 | 다국어 설정 | 밖 | 확인 | ⚠12 |
| F-SITE-007 | 발행 상태 연계 | 인접 | 확인 | ⚠10 |
| F-SITE-008 | 초안 비노출 | 인접 | 확인 | |
| F-SITE-009 | 위조 요청 차단(CSRF) | 밖 | 확인 | |
| F-SITE-010 | 보안 응답 헤더 | 밖 | 확인 | |
| F-SITE-011 | debug toolbar 비노출 | 밖 | 확인 | ⚠18 |
| F-AUTH-001 | 관리자 화면 로그인 필수 | 밖 | 확인 | |
| F-AUTH-002 | 로그인 성공과 세션 | 밖 | 확인 | |
| F-AUTH-003 | 로그인 실패 응답 | 밖 | 확인 | |
| F-AUTH-004 | 로그인 뒤 이동 주소 | 밖 | 확인 | |
| F-AUTH-005 | 로그아웃 | 밖 | 확인 | ⚠13 |
| F-AUTH-006 | 비밀번호 재설정 | 밖 | 확인 | |
| F-AUTH-007 | 관리자 권한 없는 사용자 | 밖 | 확인 | |
| F-AUTH-008 | 편집자 권한 | 밖 | 확인 | |
| F-AUTH-009 | 중재자 권한 | 밖 | 확인 | |
| F-AUTH-010 | 관리자 전용 영역 | 밖 | 확인 | |
| F-AUTH-011 | Django 관리자 접근 | 밖 | 확인 | |
| F-AUTH-012 | 초안 미리보기 | 밖 | 확인 | |
| F-AUTH-013 | 열람 제한 페이지 | 밖 | 확인 | ⚠4 |
| F-AUTH-014 | 열람 제한 문서 | 밖 | 확인 | ⚠4 |
| F-ADMIN-001 | 관리자 첫 화면 | 밖 | 확인 | |
| F-ADMIN-002 | 관리자 메뉴 구성 | 밖 | 확인 | |
| F-ADMIN-003 | 빵 분류 관리 | 밖 | 일부 | |
| F-ADMIN-004 | 사람 · 바닥글 관리 | 밖 | 일부 | |
| F-ADMIN-005 | 스니펫 메뉴 | 밖 | 확인 | |
| F-ADMIN-006 | 페이지 유형 배치 규칙 | 밖 | 확인 | ⚠11 |
| F-ADMIN-007 | 유형별 편집 폼 | 밖 | 일부 | |
| F-ADMIN-008 | Wagtail 기본 제공 화면 | 밖 | 일부 | |
| F-ADMIN-009 | 공개 화면 편집 도구 | 밖 | 확인 | |

## 4. 분류 — 화면 · 역할 · 데이터 흐름

| 화면(URL) | 역할 | 주 기능 | 읽는 데이터 | 쓰는 데이터 |
|---|---|---|---|---|
| 모든 화면의 머리 · 바닥 | V | F-NAV-001 · 003~007, F-SEARCH-001 | Page 트리, FooterText | — |
| `/` | V | F-PAGE-001 · 002 | HomePage, 색인 3개의 자식 | 렌디션 |
| `/blog/`, `/blog/tags/{slug}/`, `/blog/{slug}/` | V | F-BLOG-001~005 | BlogPage, People, Tag | 렌디션 |
| `/breads/`, `/breads/{slug}/` | V | F-BREAD-001~003 | BreadPage, Country, BreadType, BreadIngredient | 렌디션 |
| `/locations/`, `/locations/{slug}/` | V | F-LOC-001~004 | LocationPage, 영업시간, 현재 시각 | 렌디션 |
| `/search/` | V | F-SEARCH-002~007 | 검색 색인 | **검색 기록** |
| `/contact-us/` | V | F-FORM-001~003 · 005 | FormPage, FormField | **FormSubmission**, 메일 |
| `/about/`, `/gallery/` | V | F-PAGE-003 · 004 | StandardPage, GalleryPage, Collection, Image | 렌디션 |
| `/api/v2/…` | C | F-API-001~009 | Page, Image, Document, Site | — |
| `/sitemap.xml`, 오류 화면, `/static/`, `/media/` | V · 검색 로봇 | F-SITE-001~004 | Page, Site, 파일 | — |
| `/admin/login/`, `/_util/login/`, `/django-admin/` | E · M · A | F-AUTH-001~014 | User, Group, 권한, 열람 제한 | **세션**, `last_login` |
| `/admin/…` | E · M · A | F-ADMIN-001~009, F-FORM-004, F-LOC-005 | 전 모델 | 전 모델 |

## 5. 연계와 의존 관계

실행으로 확인한 것만 적었다. 기능 블록의 "상태" 예시가 이 표에 기대고 있다.

| 원인(데이터 · 상태) | 영향받는 기능 | 관측 |
|---|---|---|
| 페이지 발행 취소 | F-SITE-007 → 상세 · 목록 · 태그 · 홈 추천 · 메뉴 · 검색 · API · 사이트맵 | 글 1개 취소 → 블로그 목록 5, API 29, 사이트맵 29 |
| `show_in_menus` | F-NAV-001 · 005 | About 끔 → 메뉴 5개, `/about/`은 200 |
| 열람 제한(로그인 · 비밀번호 · 그룹) | F-AUTH-013 → 상세만 막힘. **목록 · 태그 · 홈 · 메뉴 · 검색에는 남고** API · 사이트맵에서는 빠짐 | ⚠4 |
| 홈의 추천 구역 지정(`featured_section_1~3`) | F-PAGE-002 ← Breads · Locations · Blog 색인의 발행 자식 | 트리순 4 · 3 · 6개 |
| People 스니펫 | F-BLOG-001(카드의 저자) · F-BLOG-005(사진 + 이름) · F-ADMIN-004 | 글 6 ↔ 사람 3명 사용 |
| Tag | F-BLOG-002 · 003 · 005 | 13개 중 8개 사용 |
| FooterText 스니펫 | F-NAV-007 | 첫 행만 출력 |
| Country · BreadType 삭제 | F-BREAD-001 · 002 | 빵은 남고 해당 줄만 사라짐(SET_NULL) |
| 영업시간 행 + 서버 현재 시각 | F-LOC-002 · 003 | ⚠1 |
| `lat_long` | F-LOC-001(Map 링크) · F-LOC-004(지도 중심) | — |
| 이미지 컬렉션 | F-PAGE-004 | Bakeries 11장 |
| FormPage의 폼 필드 | F-FORM-001(필드) · F-FORM-004(제출 표의 열 · CSV 머리줄) · F-FORM-005(메일 본문) | 5개 |
| 검색 색인 | F-SEARCH-002 · F-API-003(`?search=`) · 관리자 페이지 검색 | 세 곳 모두 같은 결과(같은 오탐) |
| Site 레코드(호스트 · 포트) | F-API-001 · 002 · 004, F-SITE-001 | 8041로 요청해도 값은 `:8000` |
| `DEBUG` 설정 | F-SITE-002 · 003 | 404 · 500 화면 종류, 정적 파일 제공 |
| 로그인 세션 | F-ADMIN-009, F-AUTH-013(API도 세션을 본다) | — |

## 6. 공통 데이터 구축

### 6.1 의존 그래프 (화살표 = 먼저 있어야 한다)

```
Locale(en) → Page Root(1) → HomePage(60) ← Site(127.0.0.1:8000 → API · 사이트맵 URL)
   ├→ BreadsIndex(3)     → BreadPage×11    → Country, BreadType, (BreadIngredient)
   ├→ LocationsIndex(63) → LocationPage×6  → 영업시간×7(매장마다)
   ├→ BlogIndex(61)      → BlogPage×6      → People(→ Image), Tag
   ├→ GalleryPage(70)    → Collection(Bakeries) → Image×11
   ├→ FormPage(69)       → FormField×5     → (제출) FormSubmission + 메일
   └→ StandardPage(76)
HomePage.featured_section_1/2/3 → 3 / 63 / 61,  hero_cta_link → 76
Collection Root → 하위 3개 → Image×37 → 원본 파일
Page · People · Image ─(저장 또는 update_index)→ 검색 색인
Group(Editors, Moderators) → 페이지 · 컬렉션 권한 → User
```

### 6.2 구축 흐름의 공통 틀

모든 기능의 데이터 구축은 네 단계다. 기능 블록의 "구축"은 이 틀에서 달라지는 부분만 적는다.

1. **초기 상태 설정** — `baseline_db`: 레거시 DB와 미디어의 복사본으로 돈다(원본은 읽기만). `site_record`로 Site 값을 고정한다.
2. **사전 데이터 생성** — 기준 데이터에 없는 상태 · 경계만 Factory로 더한다(예: 미발행 글, 13번째 빵, 역할별 사용자).
3. **입력 데이터 구성** — URL · 쿼리 문자열 · POST 본문 · (요일, 시각). Parameterized 행으로 둔다.
4. **기대 결과 정의** — 상태 코드, 보이는 글, JSON, DB 증가량. 판이 달라도 같은 관측점만 쓴다(6.5절).

### 6.3 재사용 단위 (이름과 책임만 — 코드는 아직 없다)

| Fixture 후보 | 책임 |
|---|---|
| `baseline_db` | 세션당 한 번 DB · 미디어를 임시 폴더로 복사해 그 복사본으로 돈다 |
| `site_record` | Site 호스트 · 포트를 기준값으로 확인 · 고정한다 |
| `client` | 테스트마다 새 클라이언트(메시지 쿠키가 남지 않게) |
| `role_users` | 편집자 · 중재자 · 그룹 없는 사용자 · 관리자로 로그인한 클라이언트 |
| `frozen_now` | (요일, 시각)을 받아 앱의 현재 시각을 고정한다 |
| `mail_outbox` | 메일 백엔드를 메모리로 두고 보낸 메일을 돌려준다 |
| `search_index_ready` | 색인이 DB와 맞는지 확인하고 아니면 다시 만든다 |
| `visible_text` | 응답 HTML에서 공백을 정규화한 글을 뽑는다 |
| `api_get` | JSON으로 요청하고 (상태, 본문)을 준다 |
| `baseline_store` | `tests/baseline/`의 기준값을 읽고 견준다(쓰기는 레거시 판에서만) |
| `db_snapshot` | 보존 대상 표의 행 수 · 값과 원본 파일 해시를 뽑는다 |

| Factory 후보 | 책임 · 주의 |
|---|---|
| `BlogPostFactory` | 블로그 색인 아래 글. 발행일 · 발행 시각을 **명시**(null이면 정렬이 DB마다 다르다) |
| `BreadFactory` | 빵. 원산지 · 종류 · 재료 선택, 발행 시각 명시 |
| `LocationFactory` · `OperatingHoursFactory` | 매장과 요일별 시간 행 |
| `PersonFactory` · `TagFactory` · `CountryFactory` · `BreadTypeFactory` · `IngredientFactory` | 스니펫 |
| `ImageFactory` · `CollectionFactory` · `DocumentFactory` | 작은 실제 파일을 붙인 이미지 · 문서 |
| `FormFieldFactory` | 문의 폼에 필드 추가(유형 13종) |
| `PageStateFactory` | 기존 페이지를 미발행 · 초안 · 열람 제한 · 메뉴 숨김 상태로 바꾼다(공개 메서드로) |
| `RedirectFactory` · `TranslationFactory` | 리다이렉트 · 번역본 |
| `StreamBodyBuilder` | 본문 블록 5종의 데이터를 만든다 |

기준 데이터는 **DB 복사본(읽기 전용 기준) + Factory(상태 · 경계 사례)** 두 층으로 잡는다. 픽스처 재적재(`load_initial_data`)는 멱등이 아니고, 목표 판에서 그대로 올라갈지 확인되지 않았다.

### 6.4 "DB가 그대로" 대조에서 빼야 하는 것 (D6)

방문 · 로그인만으로 바뀐다(실행으로 확인).

| 표 · 값 | 바뀌는 계기 |
|---|---|
| `wagtailimages_rendition` 행과 `media/images/` 파일 | 화면을 처음 열 때 |
| `wagtailsearch_query` · `querydailyhits` | 검색할 때마다(무결과 포함) |
| `django_session`, `auth_user.last_login`, 비밀번호 해시(재해시) | 로그인 |
| `wagtailforms_formsubmission` | 문의 제출 |
| 색인 표, 로그 표, `django_migrations`, content type · permission | 판 올림 · 관리 명령 |

원본 `bakerydemodb`도 이미 픽스처 적재 직후 상태가 아니다(렌디션 77행, 세션 1행, 검색 기록 3종이 더해져 있다).

### 6.5 결정성 위험과 안정적 관측점

| 위험 | 내용 | 대응 |
|---|---|---|
| 현재 시각 | 영업 상태가 서버 OS의 현지 시각을 쓴다(이 PC는 KST) | `frozen_now` |
| 정렬 null · 동률 | 발행일이 없거나 같으면 순서 규칙이 없다(SQLite는 null이 끝) | Factory가 값 명시, 동률은 집합으로 검증 |
| 순서 없는 조회 | 갤러리 이미지, 검색 결과 | 집합으로 검증 |
| 자동 생성 값 | 제출 시각, 새 행의 id, 블록 id, CSRF 토큰 | 증가량 · 키 집합으로 검증 |
| 렌디션 파일명 | 해시가 섞인다(`….2e16d0ba.fill-200x200-c100.jpg`) | `src` 문자열 비교 금지 |
| 메시지 누적 | 리다이렉트가 남긴 안내가 다음 화면까지 쌓인다 | 테스트마다 새 `client` |
| Site 레코드 | API · 사이트맵 URL의 호스트 · 포트 | `site_record` |
| `DEBUG` | 404 · 500 화면 내용이 달라진다 | 상태 코드로 검증 |

판이 달라도 안정적인 관측점: HTTP 상태 코드와 리다이렉트의 최종 도착지 / 프로젝트 소유 템플릿의 클래스로 고른 글(`.blog-list-title`, `ul.blog-tags a`, `.bread-meta li`, `time.location-time`, `.form-page-thanks`, `#main-navigation ul.nav > li > a`, `ol.breadcrumb li`) / JSON의 키 집합과 값 / DB는 파싱한 값 / 메일은 수 · 제목 · 받는 이 · 본문 줄.

### 6.6 커버리지 축

기능 블록의 예시 표 "구분" 칸은 아래 축 이름을 쓴다.

| 축 | 뜻 | 대표 예 |
|---|---|---|
| 정상 | 대표 입력 | 기준 데이터의 실제 값 |
| 경계 / 직전 / 직후 | 제약이 바뀌는 지점과 그 양옆 | 쪽당 12건 · 13건, 255자 · 256자, 여는 시각 정각 ± 1초 |
| 비정상 | 형식 · 범위 밖 | 없는 태그, `limit=abc`, 잘못된 이메일 |
| 누락 | 값이 없음 | `q` 없음, 필수 항목 빈 값, 원산지 null |
| 권한 | 역할에 따라 달라짐 | V · E · M · A |
| 상태 | 데이터 상태에 따라 달라짐 | 미발행, 초안, 열람 제한, 0건 |

## 7. 기능 체크리스트

### 7.1 NAV — 메뉴 · 빵부스러기 · 바닥글

#### F-NAV-001 위 메뉴 항목
`필수(메뉴)` `확인` — 역할 V · 모든 화면
- **목적**: 모든 화면에서 주요 구역으로 이동한다.
- **사전 조건**: 사이트 루트의 직계 자식 중 발행 + `show_in_menus`인 페이지가 있다(기준 데이터 6개).
- **입력과 행동**: 아무 화면이나 GET.
- **기대 결과**: 메뉴 6개가 트리순 — Breads `/breads/`, Locations `/locations/`, Blog `/blog/`, Gallery `/gallery/`, Contact Us `/contact-us/`, About `/about/`. 로고 "The Wagtail Bakery" → `/`.
- **데이터와 구축**: Page(`show_in_menus` · `live` 불리언, 트리 순서). `baseline_db` → (상태 사례만) `PageStateFactory` → URL → 메뉴 글 · href · 순서.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | GET `/` | 6개, 위 순서와 href | 요청서 문장 그대로 |
  | 정상 | GET `/breads/bolani/`, `/search/?q=x`, `/blog/tags/yeast/` | 같은 6개 | 메뉴는 모든 화면 공통 |
  | 상태 | About의 `show_in_menus`를 끔 | 5개, `/about/`은 200 | 표시 조건의 경계 |
  | 상태 | Blog 색인 미발행 | 메뉴에서 빠짐 | 발행분만 나온다 |
  | 상태 | About에 비밀번호 제한 | 메뉴에 남음 | 열람 제한은 메뉴와 무관(⚠4) |
- **근거**: `base/templatetags/navigation_tags.py:40-55`, `templates/includes/header.html:7,23-29`, `templates/tags/top_menu.html:4-14`

#### F-NAV-002 전 화면 도달
`필수(메뉴)` `확인` — 역할 V · `/`에서 시작
- **목적**: 홈과 메뉴의 링크만으로 모든 페이지에 닿는다.
- **사전 조건**: 기준 데이터(페이지 30개, 유형 10종).
- **입력과 행동**: `/`에서 내부 링크만 따라간다.
- **기대 결과**: 사이트맵의 30개 URL 전부 도달(홈 1 / 클릭 1번 19 / 클릭 2번 10), 모두 200.
- **데이터와 구축**: 페이지 트리 30행. `baseline_db` → 입력 = 사이트맵 URL 30개 → 기대 = 200 + 링크 그래프에 포함.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | 30개 URL 각각 GET | 200 | 전수(행 30개) |
  | 정상 | `/`, `/breads/`, `/breads/bolani/`, `/locations/`, `/locations/reykjavik/`, `/blog/`, `/blog/wild-yeast/`, `/gallery/`, `/contact-us/`, `/about/` | 200 + 유형별 h1 | 유형 10종의 대표 |
  | 비정상 | `/home/`, `/nope/`, `/blog/wild-yeast/extra/`, `/Breads/` | 404 | 없는 경로와 구분 |
- **근거**: 격리 서버 크롤 결과, `urls.py:51-53`

#### F-NAV-003 좁은 화면 ☰ 단추
`필수(메뉴)` `코드만` — 역할 V · 모든 화면 · D8
- **목적**: 좁은 화면에서 메뉴를 접었다 편다.
- **사전 조건**: 화면 폭 768px 미만. **브라우저가 있어야 관측된다.**
- **입력과 행동**: ☰(`button.navbar-toggle`, `data-target="#main-navigation"`)을 누른다.
- **기대 결과**(코드에서 읽은 것): 누르기 전 메뉴 숨김 → 누르면 메뉴 6개가 세로로 보임. 768px 이상에서는 단추가 숨고 메뉴가 항상 보인다. 좁은 화면에서는 헤더 검색창이 숨는다.
- **데이터와 구축**: 추가 데이터 없음. `baseline_db` → 입력 = 화면 폭 → 기대 = 메뉴 보임 여부.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 직전 | 폭 767px, 누르기 전 / 후 | 숨김 / 보임 | CSS 기준점 바로 아래 |
  | 경계 | 폭 768px | 단추 숨김, 메뉴 보임 | 기준점(`min-width: 768px`) |
  | 정상 | 폭 375px, 두 번 누름 | 보임 → 다시 숨김 | 휴대폰 대표 폭 |
  | 정상 | GET `/`(브라우저 없이) | 단추 마크업 존재(`aria-label="Mobile menu"`) | 서버 쪽에서 가능한 최소 검증 |
- **근거**: `templates/includes/header.html:8-13,23`, `static/css/main.css:262-273,290-303,395-410`, `templates/base.html:42-43`

#### F-NAV-004 현재 구역 표시
`밖` `확인` — 역할 V · 모든 화면
- **목적**: 지금 어느 구역에 있는지 메뉴에 표시한다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: 페이지 GET.
- **기대 결과**: 현재 페이지 경로가 메뉴 항목 경로로 시작하면 그 항목에 `active` 클래스.
- **데이터와 구축**: Page 경로. `baseline_db` → URL → active인 메뉴 글.
- **예시**: `/breads/anadama-bread/` → Breads(정상 — 하위 페이지에서도 유지) / `/locations/reykjavik/` → Locations(정상) / `/`, `/search/?q=x`, `/blog/tags/yeast/` → active 없음(경계 — 구역에 속하지 않는 화면).
- **근거**: `base/templatetags/navigation_tags.py:48-49`

#### F-NAV-005 하위 메뉴
`밖` `일부` — 역할 V · 모든 화면
- **목적**: 메뉴 항목 아래의 페이지를 펼쳐 보인다.
- **사전 조건**: 메뉴 항목의 자식 중 발행 + `show_in_menus`가 있다(기준 데이터 0건 → Factory 필요).
- **입력과 행동**: 페이지 GET, ▼ 누름.
- **기대 결과**: 항목에 `has-submenu`, `ul.dropdown-menu`에 자식 링크. 펼침은 JS 동작(미확인).
- **데이터와 구축**: `baseline_db` → `PageStateFactory`(자식의 `show_in_menus` 켬) → URL → 마크업.
- **예시**: Anadama의 `show_in_menus`를 켬 → Breads에 드롭다운 + Anadama 링크(상태) / 기준 데이터 → 드롭다운 0개(0건 상태).
- **근거**: `base/templatetags/navigation_tags.py:59-76`, `templates/tags/top_menu.html:6-9`

#### F-NAV-006 빵부스러기
`밖` `확인` — 역할 V · 깊이 3 이상 화면
- **목적**: 현재 위치의 상위 경로를 보여 준다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: 페이지 GET.
- **기대 결과**: `Home / 부모 / 현재`. 마지막 항목은 링크 없음.
- **데이터와 구축**: Page 트리의 조상. `baseline_db` → URL → `ol.breadcrumb li`의 글.
- **예시**: `/breads/anadama-bread/` → Home / Breads / Anadama(정상) / `/`, `/search/?q=x`, `/blog/tags/yeast/` → 빵부스러기 없음(깊이 경계).
- **근거**: `base/templatetags/navigation_tags.py:79-91`, `templates/tags/breadcrumbs.html:8-22`

#### F-NAV-007 바닥글
`밖` `확인` — 역할 V · 모든 화면
- **목적**: 저작권 문구와 외부 링크를 보여 준다.
- **사전 조건**: FooterText 스니펫(기준 1행).
- **입력과 행동**: 페이지 GET.
- **기대 결과**: 외부 링크 3개(github.com/wagtail/wagtail, twitter.com/wagtailcms, wagtail.org) + FooterText 첫 행 "Copyright The Wagtail Bakery, 2019. All rights reserved. …".
- **데이터와 구축**: FooterText(`body` 리치 텍스트, 필수). `baseline_db` → (상태 사례) 행 삭제 · 추가 → URL → 바닥글의 글.
- **예시**: 기준 → 위 문구(정상) / 0행 → 문구 자리가 비고 200(0건 상태) / 2행 → 첫 행만(코드가 첫 행만 읽는다).
- **근거**: `templates/includes/footer.html:8-32`, `base/templatetags/navigation_tags.py:94-102`

### 7.2 BLOG — 블로그

#### F-BLOG-001 글 목록과 순서
`필수(블로그)` `확인` — 역할 V · `/blog/`
- **목적**: 발행된 글을 최신순으로 보여 준다.
- **사전 조건**: 블로그 색인 아래 발행 글(기준 6건).
- **입력과 행동**: GET `/blog/`.
- **기대 결과**: h1 "Blog", 6건이 발행일 내림차순 — The Great Icelandic Baking Show(2019-03-21) → Desserts with Benefits(02-24) → Bread and Circuses(02-14) → The Joy of (Baking) Soda(02-08) → The Greatest Thing Since Sliced Bread(02-02) → Tracking Wild Yeast(01-12). 카드마다 이미지 · 제목 · 소개(15단어 + …) · "March 21, 2019 by Lightnin' Hopkins".
- **데이터와 구축**: BlogPage(`date_published` 날짜 · null 가능, 저자 0명 이상 · 순서 있음, 이미지 선택). `baseline_db` → (상태 · 경계) `BlogPostFactory` · `PageStateFactory` → URL → `.blog-list-title`의 순서.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | GET `/blog/` | 위 6건의 순서 | 요청서 "순서가 그대로" |
  | 정상 | 저자 2명인 글(Joy of Soda) | "Lightnin' Hopkins, Roberta Johnson" 순 | 저자 순서는 지정한 순서 |
  | 상태 | Desserts with Benefits 미발행 | 5건, 나머지 순서 유지 | 발행분만 나온다 |
  | 누락 | 발행일 없는 글 | 맨 끝, 날짜와 "by" 없이 저자만 | null 정렬(SQLite 한정 — 6.5절) |
  | 경계 | 발행일이 같은 글 2건 | 두 글이 인접(서로의 순서는 규칙 없음) | 동률은 집합으로만 검증 |
  | 상태 | 글 전부 미발행 | "Oh, snap. Looks like we were too busy baking to write any blog posts. Sorry." | 0건 |
  | 비정상 | `?page=2` | 같은 6건 | 페이지 나눔이 없다 |
- **근거**: `blog/models.py:170-175`, `templates/blog/blog_index_page.html:24-53`

#### F-BLOG-002 태그 목록
`필수(블로그)` `확인` — 역할 V · `/blog/`
- **목적**: 글에 달린 태그로 가는 링크를 보여 준다.
- **사전 조건**: 발행 글에 태그가 달려 있다(기준: 태그 13개 중 8개 사용).
- **입력과 행동**: GET `/blog/`.
- **기대 결과**: 이름순 8개 — baking, dessert, fermentation, fire, grain, sandwich, soda, yeast. 링크는 `/blog/tags/{slug}`.
- **데이터와 구축**: Tag(`name` · `slug`), 글-태그 연결 12행. `baseline_db` → (상태) `PageStateFactory` → URL → `ul.blog-tags a`의 글.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | GET `/blog/` | 위 8개, 이름순 | 요청서 "태그를 누르면" |
  | 상태 | 글 없는 태그 5개(pineapple, bike, economics, europe, pie) | 목록에 없음 | 발행 글의 태그만 나온다 |
  | 상태 | Desserts with Benefits 미발행 | dessert가 사라져 7개 | 그 글에만 있던 태그 |
- **근거**: `blog/models.py:109-123,213-219`, `templates/blog/blog_index_page.html:16-22`

#### F-BLOG-003 태그별 글
`필수(블로그)` `확인` — 역할 V · `/blog/tags/{slug}/` · ⚠6
- **목적**: 태그를 누르면 그 태그의 글만 남는다.
- **사전 조건**: 태그가 있고 발행 글에 달려 있다.
- **입력과 행동**: GET `/blog/tags/{slug}/`.
- **기대 결과**: 200, "Viewing all blog posts by {태그}", 그 태그의 발행 글만. ⚠6: 순서가 목록 화면(날짜순)과 달리 트리순이고, h1이 비어 있으며 태그 목록 · 빵부스러기가 없다.
- **데이터와 구축**: 글-태그 연결. `baseline_db` → 입력 = 태그 slug → 기대 = 글 제목 **집합**(순서는 ⚠6 결정 전까지 기준에서 뺀다).
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | `/blog/tags/yeast/` | 3건: Tracking Wild Yeast, Bread and Circuses, The Joy of (Baking) Soda | 글이 가장 많은 태그 |
  | 정상 | `fermentation` / `grain` | 2건씩 | 여러 건 |
  | 경계 | `dessert`, `fire`, `baking`, `soda`, `sandwich` | 1건씩 | 글 1건 태그 |
  | 상태 | `/blog/tags/pie/`(글 없는 태그) | 200 + "Oh, snap. …" | 0건 |
  | 상태 | yeast 글 중 1건 미발행 | 2건 | 발행분만 나온다 |
- **근거**: `blog/models.py:181-198,206-210`, `templates/blog/blog_index_page.html:8-14`

#### F-BLOG-004 태그 경로 예외 처리
`인접` `확인` — 역할 V · `/blog/tags/…`
- **목적**: 잘못된 태그 주소를 오류 없이 처리한다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: 여러 형태의 태그 경로를 GET.
- **기대 결과**: 아래 표.
- **데이터와 구축**: 입력만 다르다. `baseline_db` → 경로 문자열 → 상태 코드 · 도착지 · 안내 문구.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 경계 | `/blog/tags/yeast`(끝 슬래시 없음) | 301 → `/blog/tags/yeast/` | 화면의 태그 링크가 이 형태다 |
  | 누락 | `/blog/tags/` | 302 → `/blog/`, 안내 없음 | 태그 값 없음 |
  | 비정상 | `/blog/tags/nope/` | 302 → `/blog/` + "There are no blog posts tagged with "nope""(이스케이프됨) | 없는 태그 |
  | 비정상 | `/blog/tags/YEAST/` | 없는 태그로 처리(302) | slug는 대소문자를 가린다 |
  | 비정상 | `/blog/tags/a'b/`, `/blog/tags/<script>…/`, 공백 포함 | 404 | 경로 규칙 `[\w-]+` 밖 |
  | 비정상 | `/blog/tags/yeast/extra/` | 404 | 경로가 더 깊음 |
- **근거**: `blog/models.py:181-191`, `templates/includes/messages.html`

#### F-BLOG-005 글 상세
`인접` `확인` — 역할 V · `/blog/{slug}/`
- **목적**: 글 하나의 본문과 저자 · 날짜 · 태그를 보여 준다.
- **사전 조건**: 발행 글.
- **입력과 행동**: GET `/blog/{slug}/`.
- **기대 결과**: 200, h1 제목, 부제, 소개, 저자별 사진 + 이름, 날짜("Feb. 8, 2019"), 본문 블록, "Tagged with:" + 태그 단추.
- **데이터와 구축**: BlogPage + People + Tag + 본문 블록. `baseline_db` → slug → 제목 · 날짜 · 저자 · 태그.
- **예시**: `/blog/joy-baking-soda/` → 저자 2명 · 태그 grain, soda, yeast(정상 — 저자 여러 명) / 제목과 slug만 있는 글 → 200, 저자 · 날짜 · 태그 줄 없음(누락) / 미발행 글 → 404(상태).
- **근거**: `templates/blog/blog_page.html:12-40`, `blog/models.py:95-123`

### 7.3 BREAD — 빵

#### F-BREAD-001 빵 목록(원산지 · 종류)
`필수(빵)` `확인` — 역할 V · `/breads/`
- **목적**: 빵을 원산지 · 종류와 함께 나열한다.
- **사전 조건**: 빵 색인 아래 발행 빵(기준 11건, 모두 원산지 · 종류 있음).
- **입력과 행동**: GET `/breads/`.
- **기대 결과**: 11건이 첫 발행 시각 내림차순 — Bolani, Black bread, Bhakri, Bazin, Bammy, Baguette, Bagel, Arepa, Appam, Anpan, Anadama. 항목마다 이미지 · 이름 · "Origin {원산지}" · "Type {종류}".
- **데이터와 구축**: BreadPage(원산지 → Country, 종류 → BreadType, 둘 다 null 가능). `baseline_db` → (누락 · 상태) `BreadFactory` → URL → `.bread-meta li`의 글.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | GET `/breads/` | 위 11건의 순서 | 기준 데이터 전부 |
  | 정상 | Bolani 항목 | Origin Afghanistan · Type Flatbread | 요청서 "원산지와 종류가 보인다" |
  | 정상 | Appam 항목 | Origin "India (Kerala) Sri Lanka" | 값에 줄바꿈이 있다 — 공백 정규화 필요 |
  | 누락 | 원산지 · 종류 없는 빵 | Origin · Type 줄 자체가 없음, 200 | null 허용 |
  | 상태 | 쓰이는 Country 삭제 | 빵은 남고 Origin 줄만 사라짐 | 삭제 시 null로 바뀐다 |
  | 상태 | Bolani 미발행 | 10건 | 발행분만 나온다 |
- **근거**: `breads/models.py:182-184,208-216`, `templates/breads/breads_index_page.html:16-37`

#### F-BREAD-002 빵 상세(원산지 · 종류 · 재료)
`필수(빵)` `확인` — 역할 V · `/breads/{slug}/`
- **목적**: 빵 하나의 소개와 원산지 · 종류 · 재료를 보여 준다.
- **사전 조건**: 발행 빵.
- **입력과 행동**: GET `/breads/{slug}/`.
- **기대 결과**: 200, h1 이름, 이미지, 소개, "Origin" + 값, "Type" + 값. 재료가 연결돼 있으면 "Ingredients" 목록(기준 데이터는 연결 0건이라 안 나온다).
- **데이터와 구축**: BreadPage + Country + BreadType + BreadIngredient(다대다). `baseline_db` → (재료 · 누락) `BreadFactory` → slug → h1 · Origin · Type.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | 11개 slug 각각 | 아래 「빵별 값」과 일치(예: `/breads/anadama-bread/` → United States (New England) / Yeast bread) | 전수(행 11개) |
  | 상태 | 재료 2개를 연결한 빵 | "Ingredients" + 재료 이름 | 기준 데이터에 없는 상태 |
  | 누락 | 원산지 · 종류 없는 빵 | 해당 항목 숨김, 200 | null 허용 |
  | 상태 | 미발행 빵 | 404 | 발행분만 열린다 |
- **빵별 값**: Bolani — Afghanistan / Flatbread · Black bread — Scandinavia / Rye bread · Bhakri — India Pakistan / Unleavened Flatbread · Bazin — Libya / Unleavened bread · Bammy — Jamaica / Flatbread · Baguette — France / Yeast bread · Bagel — Polish/Ashkenazi Jewish / Yeast bread · Arepa — South America (Northern) / Cornbread · Appam — India (Kerala) Sri Lanka / Varies widely · Anpan — Japan / Sweet bun · Anadama — United States (New England) / Yeast bread.
- **근거**: `templates/breads/bread_page.html:10-57`, `breads/models.py:86-147`

#### F-BREAD-003 빵 목록 페이지 나눔
`인접` `확인` — 역할 V · `/breads/?page=` · ⚠8
- **목적**: 빵이 많으면 12건씩 나눠 보여 준다.
- **사전 조건**: 기준은 11건(1쪽). 경계는 Factory로 12 · 13건을 만든다.
- **입력과 행동**: GET `/breads/?page={값}`.
- **기대 결과**: 쪽당 12건. 범위를 넘는 값은 마지막 쪽, 숫자가 아닌 값은 1쪽. 모두 200.
- **데이터와 구축**: `baseline_db` → `BreadFactory`로 건수 조절 → `page` 값 → 건수와 쪽 번호.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 직전 | 11건, `page` 없음 | 11건 한 쪽 | 기준 데이터 |
  | 경계 | 12건 | 12건 한 쪽 | 쪽당 건수 정각 |
  | 직후 | 13건, `page=1` / `page=2` | 12건 / 1건 | 두 쪽이 되는 첫 건수 |
  | 비정상 | `page=0`, `-1`, `999` | 마지막 쪽 | 범위 밖 |
  | 비정상 | `page=abc`, 빈 값, `1.5` | 1쪽 | 숫자 아님 |
- **주의**: ⚠8 — 쪽 번호 링크가 `?page=&page=2` 형태이고, 1쪽뿐이어도 "previous 1 next"가 표시된다.
- **근거**: `breads/models.py:195-204`, `templates/includes/pagination.html:5-31`

### 7.4 LOC — 매장

#### F-LOC-001 매장 목록
`인접` `확인` — 역할 V · `/locations/`
- **목적**: 매장을 이름순으로 나열하고 지도 링크를 준다.
- **사전 조건**: 매장 색인 아래 발행 매장(기준 6건).
- **입력과 행동**: GET `/locations/`.
- **기대 결과**: 6건 이름순 — Akranes, Hof, Höfn, Reykjavik, Selfoss, Vik. 항목마다 이미지 · 이름 · 주소 · "Map" 단추(→ `https://google.com/maps/?q={lat_long}`).
- **데이터와 구축**: LocationPage(`address` 필수, `lat_long` 필수 · 36자). `baseline_db` → URL → 이름 순서 · Map 링크.
- **예시**: 기준 → 위 6건(정상) / 매장 전부 미발행 → 200, 항목 0(0건 상태) / Reykjavik의 Map 링크 → `…?q=64.144018, -21.950953`(값에 공백이 든 사례).
- **근거**: `locations/models.py:114-119`, `templates/locations/locations_index_page.html:16-30`

#### F-LOC-002 영업시간 표
`필수(매장)` `확인` — 역할 V · `/locations/{slug}/`
- **목적**: 요일별 영업시간을 보여 준다.
- **사전 조건**: 매장에 영업시간 행이 있다(기준: 매장 6 × 요일 7 = 42행).
- **입력과 행동**: GET `/locations/{slug}/`.
- **기대 결과**: "Opening hours" 아래 7줄. 요일은 `MON TUES WED THUR FRI SAT SUN`, 시간은 "9 a.m. - 6 p.m.", 12시는 "noon", 휴무는 "Closed".
- **데이터와 구축**: 영업시간(`day` 선택지 7개, 여는 · 닫는 시각 null 가능, `closed` 불리언). `baseline_db` → (매장, 요일) → `time.location-time`의 글.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | Akranes · Höfn · Reykjavik | MON 9–18 / TUES 9–20 / WED 6–18 / THUR 9–22 / FRI 9–18 / SAT 9–13 / SUN Closed | 세 매장이 같은 값 |
  | 정상 | Hof | MON 8–18 / TUES 8–20 / WED 8–20 / THUR 8–17 / FRI 8–17 / SAT · SUN Closed | 휴무 이틀 |
  | 정상 | Selfoss | MON 8–18 / TUES Closed / WED~FRI 9–18 / SAT 7–13 / SUN Closed | 주중 휴무 |
  | 경계 | Vik SUN | "9 a.m. - noon" | 12시 표기 |
  | 누락 | 시간 행이 없는 매장 | "Opening hours" 구역 없음, 200 | 0건 상태 |
- **근거**: `templates/locations/location_page.html:41-61`, `locations/models.py:19-83`, `locations/choices.py`

#### F-LOC-003 영업 상태 문구
`필수(매장)` `확인` — 역할 V · `/locations/{slug}/` · ⚠1 · D3
- **목적**: 지금 영업 중인지 알려 준다.
- **사전 조건**: 영업시간 행 + **고정한 현재 시각**(서버 OS의 현지 시각을 쓴다).
- **입력과 행동**: GET `/locations/{slug}/`.
- **기대 결과**: 그 요일의 여는 시각 ≤ 지금 ≤ 닫는 시각이면 "This location is currently open", 아니면 "Sorry, this location is currently closed". 양 끝 시각 포함.
- **데이터와 구축**: `baseline_db` → `frozen_now`(요일, 시각) → 매장 slug → 상태 문구.
- **예시**(Reykjavik 기준)

  | 구분 | 입력(요일 시각) | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 직전 | MON 08:59:59 | closed | 여는 시각 1초 전 |
  | 경계 | MON 09:00:00 | open | 여는 시각 정각(포함) |
  | 정상 | MON 12:00 | open | 영업 중 |
  | 경계 | MON 18:00:00 | open | 닫는 시각 정각(포함) |
  | 직후 | MON 18:00:01 | closed | 닫는 시각 1초 뒤 |
  | 상태 | SUN 12:00 | closed | 휴무일 |
  | 경계 | WED 05:59:59 / 06:00:00 | closed / open | 요일마다 다른 시각 |
  | **⚠1** | TUE 12:00, THU 12:00 | **closed**(시간표로는 영업 중) | 요일 코드 불일치 — D3 결정 전까지 기준에서 분리 |
  | 누락 | 시간 행이 없는 매장 | closed | 0건 상태 |
- **주의**: ⚠1 — 코드는 요일을 `TUE` · `THU`로 찾는데 데이터는 `TUES` · `THUR`다. ⚠15 — 같은 요일 행이 겹치면 500, `closed` 표시는 판정에 쓰이지 않는다.
- **근거**: `locations/models.py:185-197`, `locations/choices.py`, `templates/locations/location_page.html:22-26`

#### F-LOC-004 주소와 지도
`인접` `일부` — 역할 V · `/locations/{slug}/` · ⚠15
- **목적**: 매장의 주소와 위치를 보여 준다.
- **사전 조건**: 발행 매장.
- **입력과 행동**: GET `/locations/{slug}/`.
- **기대 결과**: "Address" + 줄바꿈이 유지된 주소, 소개, 본문. 지도 스크립트에 위도 · 경도 값과 매장명. 지도 그림 자체는 외부 서비스(미확인).
- **데이터와 구축**: `address`, `lat_long`. `baseline_db` → slug → 주소 글 · 스크립트의 좌표 값.
- **예시**: `/locations/reykjavik/` → `lat: 64.144018`(정상) / `/locations/new-york/` → 매장명 Hof(slug와 이름이 다른 데이터 — ⚠14) / 쉼표 없는 좌표를 가진 매장 → 상세 500(⚠15, 비정상).
- **근거**: `templates/locations/location_page.html:68-109`, `locations/models.py:201-206`

#### F-LOC-005 위경도 입력 규칙
`밖` `일부` — 역할 E · M · A · 관리자 편집 폼
- **목적**: 지도에 쓸 수 없는 좌표가 저장되지 않게 한다.
- **사전 조건**: 매장 편집 권한.
- **입력과 행동**: `lat_long` 값을 넣고 저장한다(필드 검증만 확인했고 관리자 폼 제출은 미확인).
- **기대 결과**: "위도,경도" 형식만 통과. 아니면 "Lat Long must be a comma-separated numeric lat and long".
- **데이터와 구축**: `lat_long`(36자, 정규식). 입력 문자열 → 통과 여부.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | `64.1,-21.9`, `64.144367, -21.939182`, `64,-21` | 통과 | 소수 · 공백 · 정수 |
  | 비정상 | `64.1 -21.9`, `abc`, `64.1,-21.9,5`, `+64.1,21.9` | 거부 | 쉼표 없음 · 글자 · 값 3개 · 부호 |
  | 누락 | 빈 값 | 필수 오류 | 필수 항목 |
  | 경계 / 직후 | 36자 / 37자 | 통과 / 거부 | 최대 길이 |
- **근거**: `locations/models.py:146-157`

### 7.5 SEARCH — 검색

#### F-SEARCH-001 헤더 검색창
`인접` `일부` — 역할 V · 모든 화면(폭 768px 이상)
- **목적**: 어느 화면에서든 검색을 시작한다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: 헤더 입력란(`name="q"`)에 검색어를 넣고 Enter.
- **기대 결과**: 폼이 `/search`로 GET → 301 → `/search/?q=…`(검색어 보존). 돋보기 아이콘은 제출 기능이 없다(코드만).
- **데이터와 구축**: 입력 = 검색어. `baseline_db` → `/search?q=bread` → 최종 도착지.
- **예시**: `/search?q=bread` → 301 → `/search/?q=bread`(정상) / 아무 화면 GET → `form[action="/search"] input[name="q"]` 존재(정상 — 마크업) / 빈 값으로 제출 → `/search/?q=` → 안내 문구(누락 — F-SEARCH-004).
- **근거**: `templates/includes/header.html:15-20`, `urls.py:20`

#### F-SEARCH-002 검색 결과
`필수(검색)` `확인` — 역할 V · `/search/?q=` · ⚠2 · D4
- **목적**: 검색하면 맞는 글 · 빵 · 매장이 나온다.
- **사전 조건**: 색인이 DB와 맞는다(`search_index_ready`).
- **입력과 행동**: GET `/search/?q={검색어}`.
- **기대 결과**: h1 "Search results", "You searched for "{검색어}"", 결과마다 유형 표지("Blog post:" / "Location:" / "Bread") + 제목 링크. 대소문자 무시.
- **데이터와 구축**: 색인 대상 = 제목 + 본문(+ 매장 주소). `baseline_db` → `search_index_ready` → 검색어 → **반드시 포함될 제목 집합**(D4 결정 전까지 전체 일치로 잠그지 않는다).
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상(글) | `q=sourdough` | Blog post: The Greatest Thing Since Sliced Bread, 1건 | 본문에서 찾는다 |
  | 정상(빵) | `q=Anadama` | Bread Anadama, 1건 | 제목에서 찾는다 |
  | 정상(매장) | `q=Reykjavik`, `q=Laugavegur` | Location: Reykjavik, 1건 | 제목 · 주소에서 찾는다 |
  | 정상(섞임) | `q=Iceland` | 매장 6 + 글 1 | 유형이 섞인 결과 |
  | 정상 | `q=BREAD` | `bread`와 같은 결과, 문구는 입력 그대로 | 대소문자 무시 |
  | 정상 | `q=Höfn`, `q=hofn` | Location: Höfn | 발음 부호 |
  | **⚠2** | `q=bread` | 6건: Black bread + 글 4건 + **Bagel(오탐)** | 이미지 39번 "Rye Bread"와 페이지 39번의 ID 충돌 |
  | 상태 | 글 미발행 뒤 그 제목으로 검색 | 결과에 없음 | 발행분만 나온다 |
- **근거**: `search/views.py:13-59`, `templates/search/search_results.html:14-37`

#### F-SEARCH-003 검색 범위
`필수(검색)` `확인` — 역할 V · `/search/?q=`
- **목적**: 무엇이 검색되고 무엇이 안 되는지를 고정한다.
- **사전 조건**: 색인이 DB와 맞는다.
- **입력과 행동**: GET `/search/?q={검색어}`.
- **기대 결과**: 대상 유형은 글 · 빵 · 매장뿐. 색인 필드는 제목 + 본문(+ 매장 주소)뿐.
- **데이터와 구축**: `baseline_db` → `search_index_ready` → 검색어 → 건수 0 또는 제목.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | `q=Skagabraut`(주소) | Location: Akranes | 매장은 주소도 색인된다 |
  | 범위 밖 | `q=about`, `q=gallery` | 해당 페이지 없음 | 대상 유형이 아니다 |
  | 범위 밖 | `q=Japan`, `q=Flatbread` | 0건 | 원산지 · 종류는 색인 안 됨 |
  | 범위 밖 | `q=Johnson` | 0건 | 저자 이름은 색인 안 됨 |
  | 경계 | `q=brea`, `q=circus` | 0건 | 부분 단어 · 어간 일치 없음 |
- **근거**: `search/views.py:26-36`, `blog/models.py:91-93`, `breads/models.py:143-145`, `locations/models.py:160-163`

#### F-SEARCH-004 빈 검색 · 무결과
`인접` `확인` — 역할 V · `/search/`
- **목적**: 검색어가 없거나 결과가 없을 때 안내한다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: GET `/search/`에 검색어 없이 또는 맞는 것이 없는 검색어로.
- **기대 결과**: 200 + 안내 문구.
- **데이터와 구축**: 입력만 다르다. 검색어 → 문구.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 누락 | `q` 없음, `q=` | "You didn't search for anything!" | 값 없음 |
  | 누락 | `query=bread` | 같은 문구 | 파라미터 이름이 다름 |
  | 비정상 | `q=zzzznotfound` | "No results found" | 맞는 것 없음 |
  | 정상 | `q=bread&q=hof` | 마지막 값 `hof`로 검색 | 값이 둘일 때 |
- **근거**: `templates/search/search_results.html:33-37`, `search/views.py:15-16`

#### F-SEARCH-005 검색어 이스케이프와 이상 입력
`인접` `확인` — 역할 V · `/search/?q=` · ⚠3 · D5
- **목적**: 특수문자가 든 검색어를 안전하게 처리한다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: GET `/search/?q={특수문자가 든 값}`.
- **기대 결과**: 검색어가 이스케이프되어 출력된다. ⚠3: 일부 입력은 500을 낸다.
- **데이터와 구축**: 입력만 다르다. 검색어 → 상태 코드 · 응답 본문의 이스케이프 여부.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 비정상 | `q=<bread>` | 200, 본문에 `&lt;bread&gt;`, 원문 없음 | 출력 이스케이프 |
  | 비정상 | `q=bread'` | 200, `&#x27;`로 출력 | 따옴표 |
  | 비정상 | `q=<script>alert(1)</script>` | 200, 결과 없음, 원문 없음 | 스크립트 문자 |
  | 비정상 | `q=' OR 1=1 --`, `%`, `_` | 200, 결과 없음 | SQL 메타문자 |
  | 경계 | 255자 / 256자 / 5000자 | 200, 결과 없음 | 길이 |
  | 정상 | `q=빵`, `q=🍞` | 200, 결과 없음 | 유니코드 |
  | **⚠3** | `q=%20`(공백만) | **500** | D5 결정 전까지 기대값으로 잠그지 않는다 |
  | **⚠3** | `q=%22bread`(큰따옴표), `q=bread%00` | **500** | 같음 |
  | 비정상 | POST `/search/` | 403 | CSRF(F-SITE-009) |
- **근거**: `search/views.py:13-41`, `templates/search/search_results.html:14-37`

#### F-SEARCH-006 결과 쪽 나눔
`인접` `일부` — 역할 V · `/search/?q=&page=` · ⚠8
- **목적**: 결과를 10건씩 나눈다.
- **사전 조건**: 기준 데이터는 어떤 검색어도 7건 이하 → 2쪽은 Factory가 있어야 만든다(10건 초과 상태는 코드만).
- **입력과 행동**: GET `/search/?q={검색어}&page={값}`.
- **기대 결과**: 쪽당 10건. 범위 밖은 마지막 쪽, 숫자가 아니면 1쪽. ⚠8: 화면에 쪽 이동 링크가 없다.
- **데이터와 구축**: `baseline_db` → `BlogPostFactory`로 같은 단어가 든 글을 늘림 → `page` 값 → 건수.
- **예시**: 기준 데이터 `q=bread&page=2`, `99`, `abc` → 모두 같은 6건(범위 밖 · 비정상) / 일치 13건일 때 `page=1` → 10건, `page=2` → 3건(직후).
- **근거**: `search/views.py:47-54`

#### F-SEARCH-007 검색어 기록
`밖` `확인` — 역할 V(기록) · A(열람)
- **목적**: 검색어별 조회수를 쌓아 관리자가 추천 결과를 정할 수 있게 한다.
- **사전 조건**: 기준 데이터(기록 6종).
- **입력과 행동**: 검색을 한 번 한다.
- **기대 결과**: 검색 기록에 그 검색어의 조회수 +1(무결과여도). 관리자 Settings → Promoted search results의 재료.
- **데이터와 구축**: 검색 기록(검색어 255자로 잘림 · 소문자). `baseline_db` → 검색 1회 → 기록 행의 증가량.
- **예시**: `q=bread` 1회 → 그 검색어 조회수 +1(정상) / `q=zzzznotfound` → 기록됨(무결과) / 256자 검색어 → 255자로 잘려 같은 행(경계). 방문자의 GET이 DB를 바꾸는 지점이다(6.4절).
- **근거**: `search/views.py:38-41`

### 7.6 FORM — 문의

#### F-FORM-001 문의 화면
`필수(문의)` `확인` — 역할 V · `/contact-us/`
- **목적**: 문의를 입력할 폼을 보여 준다.
- **사전 조건**: 문의 페이지 발행, 폼 필드 5개.
- **입력과 행동**: GET `/contact-us/`.
- **기대 결과**: 200, h1 "Contact Us", POST 폼(CSRF 토큰 포함), 필드 5개 모두 필수 — Subject(한 줄, 최대 255) · Your Name(한 줄, 255) · Your Email(이메일, 기본값 `you@example.com`) · Purpose(선택: Comment / Question / Feedback) · Body(여러 줄, 도움말 "What's on your mind?").
- **데이터와 구축**: FormField(`label`, 유형 13종 중 4종 사용, `required`, 선택지, 기본값, 도움말). `baseline_db` → URL → 필드 이름 · 유형 · 필수 표시.
- **예시**: GET → 필드 이름 `subject`, `your_name`, `your_email`, `purpose`, `body` 5개(정상) / `?subject=prefill` → 미리 채워지지 않음(비정상) / 필드를 하나 더한 폼 → 6개(상태 — `FormFieldFactory`).
- **근거**: `templates/base/form_page.html:27-51`, `base/models.py:330-367`

#### F-FORM-002 문의 제출 → 감사 화면
`필수(문의)` `확인` — 역할 V · POST `/contact-us/` · ⚠7
- **목적**: 문의를 보내면 감사 화면이 뜬다.
- **사전 조건**: F-FORM-001. CSRF 토큰.
- **입력과 행동**: 5개 필드를 채워 POST.
- **기대 결과**: **200(리다이렉트 아님), 같은 URL**에서 폼이 사라지고 "Thanks! We've received your message and will get back to you shortly." 제출 +1행, 메일 1통(F-FORM-005).
- **데이터와 구축**: POST 본문(필드 5개). `baseline_db` → `mail_outbox` → 본문 → 감사 문구 + 제출 증가량 1.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | subject Hello · your_name Kim · your_email kim@example.com · purpose Question · body 본문 | 200 + 감사 문구, 제출 +1 | 요청서 문장 그대로 |
  | 경계 | subject 255자 | 통과 | 최대 길이 정각 |
  | 정상 | 한글 · 이모지 · 줄바꿈이 든 값 | 통과 | 유니코드 |
  | 정상 | 정의 안 된 필드(`extra=1`)를 더함 | 통과, 저장 데이터에 없음 | 여분 필드 무시 |
  | 경계 | body 10,000자 | 통과 | 여러 줄은 길이 제한 없음 |
- **주의**: ⚠7 — 성공 응답이 200이라 새로 고침하면 다시 제출된다(재제출 자체는 미확인).
- **근거**: `templates/base/form_page_landing.html:10`, `base/models.py:342-367`

#### F-FORM-003 입력 검증
`인접` `확인` — 역할 V · POST `/contact-us/` · ⚠7
- **목적**: 잘못된 문의는 저장하지 않는다.
- **사전 조건**: F-FORM-001. CSRF 토큰.
- **입력과 행동**: 한 필드를 빼거나 잘못 채워 POST.
- **기대 결과**: 200 + 폼 재표시(입력값 유지 · 이스케이프), 감사 화면 없음, 제출 +0, 메일 0. ⚠7: 오류 문구는 Subject 것만 화면에 나온다.
- **데이터와 구축**: 정상 본문에서 한 필드만 바꾼 행. `baseline_db` → `mail_outbox` → (바꿀 필드, 값) → 제출 증가량 0.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 누락 | subject 빈 값 | "This field is required." 보임, 제출 +0 | 필수 항목 |
  | 누락 | your_name · your_email · purpose · body 중 하나 빈 값 | 폼 재표시, 제출 +0, **오류 문구 없음** | ⚠7 |
  | 누락 | subject 공백만 | 필수 오류 | 공백은 빈 값 |
  | 비정상 | your_email `not-an-email`, `a@b` | 제출 +0 | 이메일 형식 |
  | 비정상 | purpose `Other`, `question`(소문자) | 제출 +0 | 선택지 밖 |
  | 직후 | subject 256자 | "Ensure this value has at most 255 characters (it has 256)." | 최대 길이 + 1 |
  | 비정상 | 빈 POST | 폼 재표시, 제출 +0 | 전부 누락 |
- **근거**: `templates/base/form_page.html:29-35`, `base/models.py:330-340`

#### F-FORM-004 제출 저장 · 열람 · 내보내기
`인접` `일부` — 역할 V(저장) · E · M · A(열람)
- **목적**: 받은 문의를 관리자에서 보고 내려받는다.
- **사전 조건**: 제출이 있다(기준 1건, 2019-02-15). 열람은 로그인.
- **입력과 행동**: 관리자 Forms → "Contact Us" → 제출 목록, CSV · XLSX 내보내기.
- **기대 결과**: 열 — Submission date, Subject, Your Name, Your Email, Purpose, Body. 날짜 필터, 선택 삭제(미실행), CSV 머리줄이 같은 6개. HTML이 든 값은 목록에서 이스케이프되어 보인다. CSV에는 `=`로 시작하는 값이 그대로 들어간다(⚠17).
- **데이터와 구축**: FormSubmission(`form_data` 키 5개, `submit_time`). `baseline_db` → 정상 제출 1건 → `role_users` → 목록 · CSV의 열과 값.
- **예시**: 제출 뒤 목록 → 새 행 1개, 열 6개(정상) / `<script>`가 든 제출 → 목록에 `&lt;script&gt;…`(비정상) / 비로그인으로 목록 → 302 → 로그인(권한) / 편집자 → 200(권한).
- **근거**: `base/models.py:342`(Wagtail 폼 기본 기능)

#### F-FORM-005 문의 알림 메일
`인접` `일부` — 역할 V
- **목적**: 문의가 오면 담당자에게 메일을 보낸다.
- **사전 조건**: 문의 페이지의 받는 주소 · 보내는 주소 · 제목 설정.
- **입력과 행동**: 유효한 문의 제출.
- **기대 결과**: 메일 1통 — 제목 "Contact message from Wagtail Demo site", From `you@example.com`, To `us@example.com`, 본문이 "Subject: … / Your Name: … / Your Email: … / Purpose: … / Body: …". 개발 설정은 콘솔 출력(실제 발송 미확인).
- **데이터와 구축**: `baseline_db` → `mail_outbox` → 정상 제출 → 메일 수 · 제목 · 받는 이 · 본문 줄.
- **예시**: 정상 제출 → 메일 1통(정상) / 검증 실패 제출 → 메일 0(비정상) / 받는 주소가 빈 문의 페이지 → 메일 0(누락 — 코드만).
- **근거**: `base/models.py:360-366`, `settings/dev.py:5`

### 7.7 API — 외부 연동

#### F-API-001 페이지 목록
`필수(API)` `확인` — 역할 C · `/api/v2/pages/` · ⚠9 · D7
- **목적**: 외부 시스템에 페이지 목록을 JSON으로 준다.
- **사전 조건**: 기준 데이터, Site 레코드 `127.0.0.1:8000`.
- **입력과 행동**: GET `/api/v2/pages/`.
- **기대 결과**: 200 `application/json`, `meta.total_count` 30, 기본 20건(트리순). 항목 키 `id`, `meta`, `title`. meta 키 `type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale`.
- **데이터와 구축**: Page 30행 + Site. `baseline_db` → `site_record` → URL → 키 집합 + 값 전체를 기준값 파일과 대조.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | GET `/api/v2/pages/` | `total_count` 30, id 20개 = 60, 3, 34, 35, 36, 37, 39, 40, 42, 49, 53, 57, 59, 63, 64, 65, 66, 67, 78, 79 | 요청서 "항목 이름과 값이 그대로" |
  | 정상 | 첫 항목 | id 60, type `base.HomePage`, slug `home`, title "Welcome to the Wagtail Bakery!", first_published_at `2019-02-10T16:24:31.388000Z`, locale `en` | 값 대조의 표본 |
  | **⚠9** | 포트 8041로 요청 | `detail_url`은 `http://127.0.0.1:8000/api/v2/pages/60/` | URL 값은 Site 레코드에서 나온다 — D7 |
  | 경계 | `?offset=20` | 나머지 10건: 61, 62, 68, 72, 73, 74, 77, 70, 69, 76 | 기본 쪽 크기 20의 바로 다음 — 전체 30건 확인 |
  | 상태 | 글 1개 미발행 뒤 목록 | `total_count` 29, 그 id가 없음 | 발행분만 나온다(F-API-007) |
- **근거**: `api.py:13`, `urls.py:23`

#### F-API-002 페이지 상세
`필수(API)` `확인` — 역할 C · `/api/v2/pages/{id}/` · ⚠9
- **목적**: 페이지 하나의 정보를 준다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: GET `/api/v2/pages/{id}/`.
- **기대 결과**: 200, 목록의 키 + meta에 `show_in_menus`, `seo_title`, `search_description`, `alias_of`, `parent{id, meta{type, detail_url, html_url}, title}`. 유형 고유 항목(본문 · 원산지 등)은 없다(`api_fields` 선언 0개).
- **데이터와 구축**: `baseline_db` → `site_record` → id 30개 → 응답 전체를 기준값 파일과 대조.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | 30개 id 각각 | 기준값과 일치 | 전수(행 30개) |
  | 경계 | `/api/v2/pages/60/`(홈) | `parent`가 null | 부모 없는 페이지 |
  | 비정상 | `/api/v2/pages/1/`(Root), `/99999/` | 404 `{"message": "No Page matches the given query."}` | 사이트 밖 · 없는 id |
  | 비정상 | `/api/v2/pages/abc/` | 404 | 숫자 아님 |
  | 경계 | `/api/v2/pages/60`(끝 슬래시 없음) | 301 | F-SITE-004 |
- **근거**: `api.py:13`

#### F-API-003 거르기 · 정렬 · 쪽 나눔
`인접` `확인` — 역할 C · `/api/v2/pages/?…`
- **목적**: 목록을 조건으로 좁히고 나눠 받는다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: 쿼리 문자열을 붙여 GET.
- **기대 결과**: 아래 표.
- **데이터와 구축**: `baseline_db` → 쿼리 문자열 → `total_count` · id 목록.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 경계 | `limit=0` / `1` / `20` | 0건 / 1건 / 20건 | 최소 · 최대 |
  | 직후 | `limit=21` | 400 "limit cannot be higher than 20" | 최대 + 1 |
  | 경계 | `offset=29` / `30` | 1건 / 0건 | 마지막 항목과 그 다음 |
  | 정상 | `type=blog.BlogPage` / `blog.BlogPage,breads.BreadPage` | 6건 / 17건 | 유형 거르기 |
  | 정상 | `child_of=61` / `descendant_of=3` / `ancestor_of=62` | 6 / 11 / 2(60, 61) | 트리 거르기 |
  | 정상 | `slug=bolani` / `show_in_menus=true` | 1건 / 6건 | 필드 거르기 |
  | 정상 | `order=title` | About, Akranes, Anadama … | 정렬 |
  | 정상 | `fields=_,title` / `fields=*` | title만 / meta에 4개 항목 추가 | 항목 고르기 |
  | ⚠2 | `search=bread` | 6건(39, 57, 68, 72, 73, 74 — 오탐 포함) | 사이트 검색과 같은 색인 |
- **근거**: `api.py:13`(Wagtail API 기본 기능)

#### F-API-004 경로로 찾기
`인접` `확인` — 역할 C · `/api/v2/pages/find/` · ⚠9
- **목적**: 화면 경로로 페이지의 API 주소를 찾는다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: GET `/api/v2/pages/find/?html_path={경로}`.
- **기대 결과**: 302 → 그 페이지의 상세 주소. ⚠9: 도착지 호스트가 `127.0.0.1:8000`으로 고정이다.
- **데이터와 구축**: `baseline_db` → `site_record` → 경로 → 도착지의 페이지 id.
- **예시**: `?html_path=/blog/wild-yeast/` → 302 → `…/api/v2/pages/62/`(정상) / `?id=72` → 302(정상) / `?html_path=/nope/`, 인자 없음 → 404 `{"message": "not found"}`(비정상 · 누락) / `?html_path=http://evil.example/` → 404(비정상).
- **근거**: `api.py:13`

#### F-API-005 파라미터 검증과 오류 응답
`인접` `확인` — 역할 C · `/api/v2/pages/?…` · ⚠3
- **목적**: 잘못된 요청에 이유를 담아 거절한다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: 잘못된 쿼리로 GET.
- **기대 결과**: 400 또는 404 + `message`. 내부 필드는 노출되지 않는다.
- **데이터와 구축**: 입력만 다르다. 쿼리 문자열 → 상태 코드 · 메시지.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 비정상 | `limit=-1`, `abc`, `1.5` | 400 "limit must be a positive integer" | 형식 |
  | 비정상 | `offset=-1`, `abc` | 400 "offset must be a positive integer" | 형식 |
  | 비정상 | `fields=nope`, `owner`, `password`, `body` | 400 "unknown fields: …" | 없는 · 내부 필드 |
  | 비정상 | `type=nope.nope`, `auth.User` | 400 "type doesn't exist" | 페이지가 아닌 유형 |
  | 비정상 | `order=nope` | 400 "cannot order by 'nope' (unknown field)" | 없는 정렬 기준 |
  | 비정상 | `nope=1`, `live=false`, `owner=3` | 400 "query parameter is not an operation or a recognised field: …" | 허용 안 된 필터 |
  | 비정상 | `child_of=99999` / `child_of=abc` | 400 "parent page doesn't exist" / "child_of must be a positive integer" | 없는 부모 |
  | 비정상 | `locale=de` | 404 | 없는 로케일 |
  | 비정상 | `order=random&offset=1` | 400 | 조합 제한 |
  | **⚠3** | `search=%22bread`, `search=%20%20` | **500** | 사이트 검색과 같은 원인 — D5 |
- **근거**: `api.py:13`

#### F-API-006 읽기 전용
`인접` `확인` — 역할 C · `/api/v2/…`
- **목적**: API로는 데이터를 바꿀 수 없다.
- **사전 조건**: 없음.
- **입력과 행동**: POST · PUT · PATCH · DELETE.
- **기대 결과**: 405 `Method "…" not allowed.`, `Allow: GET, HEAD, OPTIONS`. 인증 없이 읽을 수 있다.
- **데이터와 구축**: 입력 = 메서드. 메서드 → 상태 코드.
- **예시**: POST `/api/v2/pages/` → 405(비정상) / OPTIONS → 200 + Allow 헤더(정상) / `Accept: application/xml` → 406(비정상) / `?format=api` → HTML 탐색 화면 200(정상).
- **근거**: `api.py:13-15`

#### F-API-007 노출 범위
`인접` `확인` — 역할 C · `/api/v2/pages/…`
- **목적**: 발행되고 공개된 페이지만 내보낸다.
- **사전 조건**: 상태를 바꾼 페이지(`PageStateFactory`).
- **입력과 행동**: 목록 · 상세 · 찾기 · 검색을 비로그인으로 GET.
- **기대 결과**: 미발행 · 열람 제한 페이지는 목록에서 빠지고 상세 · 찾기는 404.
- **데이터와 구축**: `baseline_db` → `PageStateFactory` → 쿼리 → `total_count` 감소량 · 상세 상태 코드.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 상태 | 글 1개 미발행 | `total_count` 29, 그 상세 404 | 미발행 |
  | 상태 | About에 비밀번호 제한 | 29, 상세 404 | 열람 제한 |
  | 상태 | Blog 색인에 로그인 제한 | 23(색인 + 글 6 빠짐) | 제한은 자식에게 상속 |
  | 상태 | 공개 글에 초안만 추가 | 공개본 제목 그대로 | 초안은 안 나온다(F-SITE-008) |
  | 권한 | 로그인 제한 페이지를 로그인한 채 요청 | 포함된다 | API가 요청 세션을 본다 |
- **근거**: `api.py:13`

#### F-API-008 이미지 목록 · 상세
`밖` `확인` — 역할 C · `/api/v2/images/`
- **목적**: 이미지 정보를 준다.
- **사전 조건**: 기준 데이터(이미지 37).
- **입력과 행동**: GET `/api/v2/images/`, `/api/v2/images/{id}/`.
- **기대 결과**: `total_count` 37. 항목 `id`, `meta{type, detail_url, tags, download_url}`, `title`. 상세에 `width`, `height` 추가.
- **데이터와 구축**: Image 37행. `baseline_db` → URL → 건수 · 키 집합.
- **예시**: 목록 → 37(정상) / `limit=21` → 400(직후) / `fields=file,uploaded_by_user` → 400 "unknown fields"(비정상) / `/99999/` → 404(비정상). ⚠4: 컬렉션에 열람 제한을 걸어도 37 그대로다.
- **근거**: `api.py:14`

#### F-API-009 문서 목록
`밖` `일부` — 역할 C · `/api/v2/documents/`
- **목적**: 문서 정보를 준다.
- **사전 조건**: 기준 데이터(문서 0건).
- **입력과 행동**: GET `/api/v2/documents/`.
- **기대 결과**: `{"meta": {"total_count": 0}, "items": []}`. 문서가 있을 때의 항목 구조는 미확인.
- **데이터와 구축**: `baseline_db` → (상태) `DocumentFactory` → URL → 건수.
- **예시**: 기준 → 0건(0건 상태) / 상세 `/1/` → 404(비정상) / 문서 1건 추가 → 1건(상태 — 구조 확인 필요).
- **근거**: `api.py:15`

### 7.8 DATA — 데이터 보존

#### F-DATA-001 페이지 보존
`필수(데이터)` `확인` — 역할 운영자 · D6
- **목적**: 판을 올린 뒤에도 페이지가 그대로다.
- **사전 조건**: 올리기 전 기준값을 저장해 두었다(`baseline_store`).
- **입력과 행동**: 올리기 전후에 같은 조회를 한다.
- **기대 결과**: 페이지 31행(Root 1 + 사이트 30), 전부 발행, 로케일 en. 유형별 — 홈 1, 빵 색인 1, 빵 11, 매장 색인 1, 매장 6, 블로그 색인 1, 글 6, 갤러리 1, 문의 1, 일반 1.
- **데이터와 구축**: 행별 값 묶음(id, 트리 경로, 유형, 제목, slug, url 경로, 발행 여부, 메뉴 표시, 첫 발행 시각, SEO 제목). `baseline_db` → `db_snapshot`(전) → 판 올림 → `db_snapshot`(후) → 대조.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | 행 수 | 31 | 요청서 "페이지가 그대로" |
  | 정상 | 행별 값 묶음 31행 | 전후 같음 | 수만 같고 내용이 다른 경우를 잡는다 |
  | 정상 | 본문(StreamField) | **파싱한 값**(블록 유형 · 값)이 같음 | 저장 형식은 올리면 바뀐다(D6) |
  | 정상 | 트리 무결성 | 자식 수 기록 = 실제 자식 수 | 트리 손상 감지 |
  | 상태 | 모든 화면을 한 번씩 연 뒤 대조 | 페이지 값은 여전히 같음 | 방문만으로 바뀌는 표(6.4절)가 대조를 흔들지 않는다 |
  | 비정상 | 복사본에서 한 행의 제목만 바꾸고 대조 | 그 행이 **불일치로 보고된다** | 대조가 차이를 실제로 잡는지(수만 세면 놓친다) |
  | 누락 | 복사본에서 페이지 1개를 지우고 대조 | 30행 + 빠진 id 보고 | 사라진 행을 잡는지 |
- **근거**: `base/fixtures/bakerydemo.json`, 격리 DB 조회

#### F-DATA-002 이미지 보존
`필수(데이터)` `확인` — 역할 운영자 · D6
- **목적**: 판을 올린 뒤에도 이미지가 그대로다.
- **사전 조건**: F-DATA-001과 같음.
- **입력과 행동**: 올리기 전후에 같은 조회를 한다.
- **기대 결과**: 이미지 37행, 컬렉션 4개(Root 6장 · Bakeries 11 · BreadPage Images 13 · Other 7), 원본 파일이 모두 있다.
- **데이터와 구축**: 행별 값(id, 제목, 파일 경로, 너비, 높이, 컬렉션) + 원본 파일의 바이트 해시. `db_snapshot` 전후 대조.
- **예시**: 행 수 37(정상) / 행별 값 37행 같음(정상) / `media/original_images/` 파일 해시 같음(정상) / 화면을 연 뒤 대조 → 이미지 37행 그대로, 렌디션 행 · 파일만 늘어난다(상태 — 6.4절에 따라 대조에서 뺀다) / 복사본에서 원본 파일 1개를 지우고 대조 → 그 파일이 없다고 보고(누락 — 행은 있는데 파일이 없는 경우).
- **근거**: 격리 DB 조회, `/api/v2/images/`

#### F-DATA-003 부속 데이터와 관계 보존
`인접` `확인` — 역할 운영자 · D6 · ⚠14
- **목적**: 페이지에 딸린 데이터와 연결이 그대로다.
- **사전 조건**: F-DATA-001과 같음.
- **입력과 행동**: 올리기 전후에 같은 조회를 한다.
- **기대 결과**: People 4, FooterText 1, Country 25, BreadType 18, BreadIngredient 5, 태그 13, 글-태그 12, 글-저자 8, 영업시간 42, 폼 필드 5, 폼 제출 1, 사용자 1, 그룹 2, Site 1, 리다이렉트 0, 문서 0.
- **데이터와 구축**: 표별 행 수 + 행별 값. `db_snapshot` 전후 대조. 폼 제출은 파싱한 값으로 견준다(저장 형식이 바뀔 수 있다).
- **예시**: 표 16개의 행 수(정상) / 글 → 저자 · 태그 연결 집합(관계) / 매장 → 영업시간 7행씩(관계) / 사용자 표의 `last_login` · 비밀번호 해시는 대조에서 뺀다(상태 — 로그인하면 바뀐다, 6.4절) / 재료 연결 0건 · 문서 0건 · 리다이렉트 0건이 전후 모두 0(0건 상태).
- **주의**: ⚠14 — 기준 데이터에 어긋난 값이 있다. "그대로"에는 이것도 포함된다.
- **근거**: `base/fixtures/bakerydemo.json`, 격리 DB 조회

#### F-DATA-004 초기 데이터 적재 명령
`밖` `코드만` — 역할 운영자 · `manage.py load_initial_data`
- **목적**: 빈 DB에 데모 데이터를 넣는다.
- **사전 조건**: 마이그레이션이 끝난 빈 DB.
- **입력과 행동**: `manage.py load_initial_data`(실행하지 않았다).
- **기대 결과**(코드): 픽스처 미디어 복사 → 기본 Site · 환영 페이지 삭제 → 픽스처 적재 → 검색 색인 갱신.
- **데이터와 구축**: 픽스처 252개 객체, 미디어 39개 파일. 빈 DB → 명령 → F-DATA-001~003의 행 수.
- **예시**: 빈 DB에 1회 실행 → 페이지 31 · 이미지 37(정상) / 2회 실행 → 미디어 사본이 이름을 바꿔 다시 생긴다(상태 — 멱등 아님, 코드만) / 목표 판에서 실행 → 미확인.
- **근거**: `base/management/commands/load_initial_data.py`

### 7.9 PAGE — 홈 · 일반 페이지 · 갤러리 · 본문 블록 (제안 DOMAIN)

#### F-PAGE-001 홈 머리 구역
`필수(메뉴 — 홈)` `확인` — 역할 V · `/` · ⚠10
- **목적**: 사이트를 소개하고 첫 이동을 유도한다.
- **사전 조건**: 홈 발행, 유도 링크 지정(기준: About).
- **입력과 행동**: GET `/`.
- **기대 결과**: 200, `<title>` "Wagtail demo bakery Home", h1 "Welcome to the Wagtail Bakery!", 링크 "Learn more about Wagtail" → `/about/`, 프로모 구역 제목 "Our most excellent bread" + 본문 + 이미지. 프로모 본문은 편집자가 넣은 HTML 그대로 출력된다(⚠17).
- **데이터와 구축**: HomePage(`hero_text` · `hero_cta` 필수 255자, 유도 링크 · 프로모는 선택). `baseline_db` → (누락) `PageStateFactory` → URL → h1 · 링크.
- **예시**: 기준 → 위 값(정상) / 유도 링크 미지정 → 링크 없이 글자만(누락) / About 미발행 → 링크는 남고 누르면 404(상태 — ⚠10).
- **근거**: `templates/base/home_page.html:7-37,65-75`, `base/models.py:134-283`

#### F-PAGE-002 홈 추천 구역
`필수(메뉴 — 홈)` `확인` — 역할 V · `/` · ⚠11
- **목적**: 빵 · 매장 · 블로그의 하위 페이지를 홈에 내보여 이동시킨다.
- **사전 조건**: 추천 구역 3개 지정(기준: 빵 색인 · 매장 색인 · 블로그 색인).
- **입력과 행동**: GET `/`.
- **기대 결과**: 구역 1 "Breads" 4개(Anadama, Anpan, Appam, Arepa) · 구역 2 "Locations" 3개(Hof, Reykjavik, Vik) · 구역 3 "Blog" 6개. 트리순(날짜순 아님), 발행분만.
- **데이터와 구축**: 구역마다 페이지 참조(선택) + 제목(선택). `baseline_db` → (상태) `PageStateFactory` → URL → 구역별 링크 집합과 수.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | GET `/` | 4 · 3 · 6개, 위 이름 | 요청서 "홈으로 모든 화면에 간다" |
  | 경계 | 빵 11개 중 | 앞 4개만 | 구역 1의 자르는 수(⚠11: 도움말은 3개) |
  | 경계 | 매장 6개 중 / 글 6개 중 | 3개 / 6개 | 구역 2 · 3의 자르는 수 |
  | 상태 | 빵을 2개만 남기고 미발행 | 남은 2개만 | 발행분만 나온다 |
  | 누락 | 구역 1 미지정 | 그 구역이 없음 | 선택 항목 |
- **근거**: `templates/base/home_page.html:39-61,79-97,104-119`

#### F-PAGE-003 일반 페이지(About)
`밖` `확인` — 역할 V · `/about/` · ⚠16
- **목적**: 자유 형식의 본문 페이지를 보여 준다.
- **사전 조건**: 일반 페이지 발행.
- **입력과 행동**: GET `/about/`.
- **기대 결과**: 200, 이미지(alt "Sprint Crew"), h1 "About", 본문 블록. 소개 필드는 화면에 나오지 않는다(⚠16).
- **데이터와 구축**: StandardPage(소개 · 본문 · 이미지 모두 선택). `baseline_db` → URL → h1 · 본문 글.
- **예시**: 기준 → h1 "About"(정상) / 본문이 빈 페이지 → 200, h1만(누락).
- **근거**: `templates/base/standard_page.html`, `base/models.py:106-131`

#### F-PAGE-004 갤러리
`밖` `확인` — 역할 V · `/gallery/` · ⚠16
- **목적**: 지정한 컬렉션의 이미지를 모아 보여 준다.
- **사전 조건**: 갤러리에 컬렉션 지정(기준: Bakeries).
- **입력과 행동**: GET `/gallery/`.
- **기대 결과**: 200, 소개 "Some of our best-baked images, from around the world.", 이미지 11장 + 제목 캡션(Breads 1~6, Yeast, Bedouins, Ølandshvedebrød, Soda Bread, Sandwich Bread). 본문 필드는 화면에 나오지 않는다(⚠16).
- **데이터와 구축**: GalleryPage → Collection → Image. `baseline_db` → (상태) `ImageFactory` · `CollectionFactory` → URL → 캡션 **집합**(순서 지정 없음).
- **예시**: 기준 → 11장(정상) / 컬렉션 미지정 → 이미지 0(누락) / 컬렉션에 이미지 1장 추가 → 12장(상태).
- **근거**: `templates/base/gallery_page.html:11-17`, `base/templatetags/gallery_tags.py:9-16`

#### F-PAGE-005 본문 블록
`밖` `일부` — 역할 V · 본문이 있는 모든 페이지
- **목적**: 편집자가 쌓은 블록을 화면에 그린다.
- **사전 조건**: 본문에 블록이 있다(기준: 문단 · 이미지 · 제목 · 인용 사용, 임베드 0건).
- **입력과 행동**: 페이지 GET.
- **기대 결과**: 제목(h2 · h3 · h4) / 문단(리치 텍스트) / 이미지(+ "캡션 - 출처") / 인용(본문 + 출처) / 임베드.
- **데이터와 구축**: 블록 5종(제목: 글 필수 · 크기 선택 / 이미지: 이미지 필수 / 인용: 글 필수). `baseline_db` → (임베드 등) `StreamBodyBuilder` → URL → 블록별 보이는 글.
- **예시**: 인용 블록이 든 글(`/blog/sliced-bread/`) → 인용문 + 출처(정상) / 크기를 고르지 않은 제목 블록 → 아무것도 안 나옴(누락 — 코드만) / 임베드 블록 → 미확인(외부 요청 필요). 판을 올리면 저장 형식이 바뀌는 자리다 — 화면의 글이 같은지로 검증한다.
- **근거**: `base/blocks.py:8-67`, `templates/blocks/*.html`

#### F-PAGE-006 제목 · 설명 · body 클래스
`밖` `확인` — 역할 V · 모든 화면 · ⚠5
- **목적**: 브라우저 제목과 검색 엔진용 설명을 넣는다.
- **사전 조건**: 기준 데이터.
- **입력과 행동**: 페이지 GET.
- **기대 결과**: `<title>` = "Wagtail demo bakery " + (SEO 제목 또는 제목). `<meta name="description">` = 검색 설명. body 클래스 `template-{유형}`.
- **데이터와 구축**: Page(`seo_title` · `search_description` 선택). `baseline_db` → URL → title · body 클래스.
- **예시**: `/` → "Wagtail demo bakery Home"(SEO 제목 있음) / `/about/` → "Wagtail demo bakery About"(SEO 제목 없음 → 제목) / `/blog/wild-yeast/` → body `template-blog-page`(정상) / `/search/?q=x`, 404 화면 → "Wagtail demo bakery"만(경계 — 페이지가 아닌 화면, ⚠5).
- **근거**: `templates/includes/head.html:11-23`, `templates/base.html:7`

### 7.10 SITE — 사이트 공통 (제안 DOMAIN)

#### F-SITE-001 사이트맵
`밖` `확인` — 역할 V · 검색 로봇 · `/sitemap.xml` · ⚠9
- **목적**: 검색 엔진에 공개 페이지 목록을 준다.
- **사전 조건**: 기준 데이터, Site 레코드.
- **입력과 행동**: GET `/sitemap.xml`.
- **기대 결과**: 200 `application/xml`, `<url>` 30개(`<loc>` + `<lastmod>`). 주소는 `http://127.0.0.1:8000/…`(⚠9).
- **데이터와 구축**: `baseline_db` → `site_record` → (상태) `PageStateFactory` → `<loc>` 집합.
- **예시**: 기준 → 30개(정상) / 글 1개 미발행 → 29개(상태) / 페이지 1개에 열람 제한 → 그 `<loc>` 없음(상태). 목표 판에서는 모든 로케일의 페이지가 포함되도록 바뀐다(Wagtail 8.1 릴리스 노트) — 지금은 로케일이 en 하나다.
- **근거**: `urls.py:22`

#### F-SITE-002 오류 화면
`밖` `일부` — 역할 V
- **목적**: 없는 주소와 서버 오류에 안내 화면을 보여 준다.
- **사전 조건**: `DEBUG` 값에 따라 달라진다.
- **입력과 행동**: 없는 주소 GET.
- **기대 결과**: `DEBUG=False`면 404 + "Page not found / Sorry, this page could not be found."(메뉴 포함), 서버 오류는 500 + "Internal server error". `DEBUG=True`(지금)면 Django 기술 화면.
- **데이터와 구축**: 설정 값. URL → 상태 코드(내용은 `DEBUG`에 묶여 있어 상태 코드로 검증한다).
- **예시**: `/nope-not-here/` → 404(비정상) / `/test404/`, `/test500/` → 200, 오류 화면 미리보기(`DEBUG`일 때만 있는 경로) / `DEBUG=False`에서의 화면 → 코드만.
- **근거**: `templates/404.html`, `templates/500.html`, `urls.py:46-49`

#### F-SITE-003 정적 · 미디어 파일
`밖` `일부` — 역할 V · `/static/…`, `/media/…`
- **목적**: CSS · JS · 이미지를 내려 준다.
- **사전 조건**: `DEBUG=True`일 때만 Django가 제공한다(운영 경로는 미확인).
- **입력과 행동**: 파일 주소 GET.
- **기대 결과**: 있는 파일 200, 없는 파일 404. 폴더 목록은 나오지 않는다.
- **데이터와 구축**: 정적 파일 58개, 미디어 파일. URL → 상태 코드 · 콘텐츠 유형.
- **예시**: `/static/css/main.css` → 200(정상) / `/media/images/{있는 파일}` → 200 `image/jpeg`(정상) / `/media/`, `/static/` → 404(비정상 — 폴더 목록 없음) / `/static/nope.css` → 404(비정상 — 없는 파일) / `/favicon.ico` → 302 → `/static/img/bread-favicon.ico`(정상) / `/media/../bakerydemodb` → 400(비정상 — 경로 벗어남 차단).
- **근거**: `urls.py:28-43`, `settings/base.py:160-173`

#### F-SITE-004 끝 슬래시 보정
`밖` `확인` — 역할 V
- **목적**: 끝 슬래시가 빠진 주소를 바른 주소로 보낸다.
- **사전 조건**: 없음.
- **입력과 행동**: 끝 슬래시 없이 GET.
- **기대 결과**: 301 → 슬래시가 붙은 주소(쿼리 보존).
- **데이터와 구축**: 입력 = URL. URL → 최종 도착지.
- **예시**: `/breads` → `/breads/` / `/search?q=bread` → `/search/?q=bread` / `/api/v2/pages/72` → 슬래시 붙은 주소(정상) / `/Breads/` → 404(비정상 — 대소문자는 보정하지 않는다) / `/breads/` → 200, 리다이렉트 없음(경계 — 이미 슬래시가 있음).
- **근거**: Django 기본 동작(`settings/base.py:81` CommonMiddleware)

#### F-SITE-005 리다이렉트
`밖` `확인` — 역할 E · M · A(등록) · V(이동)
- **목적**: 옛 주소를 새 주소로 보낸다.
- **사전 조건**: 관리자에서 리다이렉트 등록(기준 0건 → `RedirectFactory`).
- **입력과 행동**: 옛 주소 GET.
- **기대 결과**: 영구면 301, 임시면 302로 지정한 곳으로.
- **데이터와 구축**: Redirect(옛 경로, 대상 페이지 또는 주소, 영구 여부). `baseline_db` → `RedirectFactory` → 옛 경로 → 상태 코드 · 도착지.
- **예시**: `/old-about` → 페이지 지정 · 영구 → 301 `/about/`(정상) / 외부 주소 · 임시 → 302(정상) / 등록 안 된 경로 → 404(0건 상태).
- **근거**: `settings/base.py:87`

#### F-SITE-006 다국어 설정
`밖` `확인` — 역할 V · A · ⚠12
- **목적**: 여러 언어의 콘텐츠를 다룰 준비를 한다.
- **사전 조건**: 언어 3개 선언(en · de · ar), 로케일 행은 en 하나.
- **입력과 행동**: 언어 접두가 붙은 주소 GET.
- **기대 결과**: URL에 언어 접두가 없어 `/de/` · `/en/`은 404. 관리자 Locales에서 추가는 가능.
- **데이터와 구축**: Locale 1행. `baseline_db` → (상태) `TranslationFactory` → URL → 상태 코드.
- **예시**: `/de/`, `/en/` → 404(⚠12) / API `?locale=en` → 30건, `?locale=de` → 404(상태).
- **근거**: `settings/base.py:189-195`, `urls.py`

#### F-SITE-007 발행 상태 연계
`인접` `확인` — 역할 V · C · 여러 화면 · ⚠10
- **목적**: 발행을 취소한 페이지는 사이트 어디에도 나오지 않는다.
- **사전 조건**: 페이지 하나를 미발행으로 바꾼다(`PageStateFactory`).
- **입력과 행동**: 상세 · 목록 · 태그 · 홈 · 메뉴 · 검색 · API · 사이트맵을 GET.
- **기대 결과**: 상세 404, 나머지 모든 곳에서 빠진다.
- **데이터와 구축**: `baseline_db` → `PageStateFactory`(대상: 글 · 빵 · 매장 · 색인) → 노출 지점 8곳 → 포함 여부.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 상태 | 글(Desserts with Benefits) 미발행 | 상세 404 · 목록 5건 · 태그 목록에서 dessert 사라짐 · 검색 0건 · API 29 · 사이트맵 29 | 한 변경이 8곳에 미친다 |
  | 상태 | 빵(Bolani) 미발행 | 상세 404 · 빵 목록 10건 | 다른 유형도 같은 규칙 |
  | 상태 | About 미발행 | 메뉴 5개 · 상세 404 | 메뉴 연계 |
  | **⚠10** | Blog 색인 미발행 | `/blog/` 404인데 **자식 글은 200**이고 홈 추천 · 검색 · API에 남는다 | 부모 상태가 자식에게 미치지 않는다 |
  | **⚠10** | 만료 시각이 지났는데 발행 상태인 페이지 | 그대로 공개 | 예약 명령이 돌기 전 |
- **근거**: `blog/models.py:165,172,207`, `breads/models.py:183,190`, `locations/models.py:109,116`, `base/templatetags/navigation_tags.py:42,62,70`, `search/views.py:26-36`

#### F-SITE-008 초안 비노출
`인접` `확인` — 역할 V · C
- **목적**: 발행하지 않은 수정 내용은 방문자에게 보이지 않는다.
- **사전 조건**: 공개 페이지에 초안 수정만 저장해 둔다.
- **입력과 행동**: 상세 · 목록 · 홈 · 검색 · API · 사이트맵을 GET.
- **기대 결과**: 어디에도 초안 내용이 없고 공개본이 그대로 나온다.
- **데이터와 구축**: `baseline_db` → `PageStateFactory`(초안 수정: 제목에 표식) → 노출 지점 → 표식 문자열 없음.
- **예시**: 글 제목을 초안에서만 바꿈 → 상세 · 목록 · 검색 · API 모두 옛 제목(상태) / 같은 글을 편집자가 미리보기 → 새 제목(권한 — F-AUTH-012).
- **근거**: `settings/base.py:37-75`(설치된 Wagtail · Django 앱 — 프로젝트 고유 코드 없음, 격리 서버에서 실행으로 확인)

#### F-SITE-009 위조 요청 차단(CSRF)
`밖` `확인` — 역할 V · E · M · A
- **목적**: 다른 사이트가 사용자를 대신해 보내는 요청을 막는다.
- **사전 조건**: 없음.
- **입력과 행동**: 토큰 없이 · 틀린 토큰으로 POST.
- **기대 결과**: 403, 상태 변화 없음.
- **데이터와 구축**: 입력 = (경로, 토큰 상태). `baseline_db` → POST → 403 + 증가량 0.
- **예시**: 문의 폼을 토큰 없이 POST → 403, 제출 +0(누락) / 틀린 토큰 → 403(비정상) / `Origin: http://evil.example` → 403(비정상) / 관리자 로그인 · 비밀번호 재설정 · 암호 폼을 토큰 없이 → 403(같은 규칙) / POST `/search/` → 403.
- **근거**: `settings/base.py:82`

#### F-SITE-010 보안 응답 헤더
`밖` `확인` — 역할 V · C
- **목적**: 브라우저의 보호 기능을 켠다.
- **사전 조건**: 없음.
- **입력과 행동**: 화면 · API · 404를 GET.
- **기대 결과**: `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`, `Cross-Origin-Opener-Policy: same-origin`.
- **데이터와 구축**: 입력 = URL. URL → 응답 헤더.
- **예시**: `/` → 4개 헤더(정상) / `/api/v2/pages/` → 같음(JSON) / 없는 주소 404 → 같음(비정상 — 오류 응답에도 붙는다) / `/static/…` → 헤더 없음(경계 — 개발 서버의 정적 처리, 기준에서 뺀다).
- **근거**: `settings/base.py:77-89`

#### F-SITE-011 debug toolbar 비노출
`밖` `확인` — 역할 V · A
- **목적**: 개발 도구가 화면에 드러나지 않는다.
- **사전 조건**: 기본 설정(`INTERNAL_IPS` 미설정).
- **입력과 행동**: 홈과 `/__debug__/…`을 GET.
- **기대 결과**: 홈에 도구 마크업 없음, 패널 경로는 404(관리자로 로그인해도).
- **데이터와 구축**: 설정 값. URL → 상태 코드 · 마크업 유무.
- **예시**: `/` → 마크업 없음(정상) / `/__debug__/render_panel/` → 404(비정상) / 관리자 로그인 뒤 같은 경로 → 404(권한). 등록 자체는 조건 없이 돼 있다(⚠18).
- **근거**: `settings/base.py:31-33,66,78`, `urls.py:24`

### 7.11 AUTH — 로그인 · 권한 · 열람 제한 (제안 DOMAIN)

공통 구축: `baseline_db` → `role_users`(그룹만 넣은 일반 사용자: 편집자 = Editors, 중재자 = Moderators, 그룹 없음) → 요청 → 상태 코드 · 도착지. 기준 데이터의 사용자는 `admin` 한 명뿐이다.

#### F-AUTH-001 관리자 화면 로그인 필수
`밖` `확인` — 역할 V · `/admin/…`
- **목적**: 로그인하지 않으면 관리자 화면을 볼 수 없다.
- **사전 조건**: 비로그인.
- **입력과 행동**: `/admin/` 아래 경로를 GET.
- **기대 결과**: 302 → `/admin/login/?next={원래 경로}`.
- **데이터와 구축**: 공통 구축. 경로 → 도착지.
- **예시**: `/admin/`, `/admin/pages/`, `/admin/users/`, `/admin/images/`, `/admin/forms/submissions/69/`, `/admin/base/people/` → 모두 로그인 화면으로(권한 — 영역별 대표) / `/admin/login/` → 200(정상).
- **근거**: `urls.py:17`

#### F-AUTH-002 로그인 성공과 세션
`밖` `확인` — 역할 E · M · A · `/admin/login/`
- **목적**: 맞는 계정으로 관리자에 들어간다.
- **사전 조건**: 관리자 접근 권한이 있는 계정.
- **입력과 행동**: 사용자 이름 · 비밀번호 + CSRF 토큰을 POST.
- **기대 결과**: 302 → `/admin/`. 세션 쿠키는 `HttpOnly; SameSite=Lax`. 이후 `/admin/` 200.
- **데이터와 구축**: 공통 구축. 자격 → 도착지 · 쿠키 속성.
- **예시**: 맞는 자격 → 302 `/admin/`(정상) / 빈 값 → 200, 폼 재표시(누락) / 비로그인 방문 → 세션 쿠키 없음(상태).
- **근거**: `settings/base.py:80-83`(Wagtail 관리자 기본 기능)

#### F-AUTH-003 로그인 실패 응답
`밖` `확인` — 역할 V · `/admin/login/`
- **목적**: 계정이 있는지 없는지를 실패 응답으로 알 수 없게 한다.
- **사전 조건**: 없음.
- **입력과 행동**: 틀린 비밀번호 / 없는 사용자로 POST.
- **기대 결과**: 둘 다 200 + 같은 문구 "Your username and password didn't match. Please try again." 세션 쿠키 없음.
- **데이터와 구축**: 공통 구축. 자격 → 상태 코드 · 문구.
- **예시**: 있는 사용자 + 틀린 비밀번호 → 위 문구(비정상) / 없는 사용자 → 같은 문구(비정상 — 두 응답이 같아야 한다).
- **근거**: `settings/base.py:37-75`(설치된 Wagtail · Django 앱 — 프로젝트 고유 코드 없음, 격리 서버에서 실행으로 확인)

#### F-AUTH-004 로그인 뒤 이동 주소
`밖` `확인` — 역할 E · M · A · `/admin/login/?next=`
- **목적**: 로그인 뒤 원래 가려던 곳으로 보내되 외부로는 보내지 않는다.
- **사전 조건**: 맞는 자격.
- **입력과 행동**: `next` 값을 붙여 로그인.
- **기대 결과**: 내부 경로면 그 경로로, 외부 주소면 `/admin/`으로.
- **데이터와 구축**: 공통 구축. `next` 값 → 도착지.
- **예시**: `next=/admin/pages/60/` → 그 경로(정상) / `next=http://evil.example/x`, `//evil.example/x`, `javascript:alert(1)` → `/admin/`(비정상 — 외부 · 스킴).
- **근거**: `settings/base.py:37-75`(설치된 Wagtail · Django 앱 — 프로젝트 고유 코드 없음, 격리 서버에서 실행으로 확인)

#### F-AUTH-005 로그아웃
`밖` `확인` — 역할 E · M · A · `/admin/logout/` · ⚠13
- **목적**: 세션을 끝낸다.
- **사전 조건**: 로그인 상태.
- **입력과 행동**: **POST** `/admin/logout/`.
- **기대 결과**: 302 → `/admin/login/`. 이후 `/admin/`은 로그인 화면으로. 옛 세션 쿠키를 다시 써도 로그인 화면으로.
- **데이터와 구축**: 공통 구축. 로그인 → 로그아웃 → `/admin/` 도착지.
- **예시**: POST 로그아웃 뒤 `/admin/` → 302 로그인(정상) / 로그아웃한 세션 쿠키 재사용 → 302(비정상) / 위조한 세션 쿠키 → 302(비정상). ⚠13: 지금은 GET으로도 로그아웃된다 — 검증은 POST로 쓴다.
- **근거**: `settings/base.py:37-75`(설치된 Wagtail · Django 앱 — 프로젝트 고유 코드 없음, 격리 서버에서 실행으로 확인)

#### F-AUTH-006 비밀번호 재설정
`밖` `확인` — 역할 V · `/admin/password_reset/`
- **목적**: 비밀번호를 잊은 사용자가 다시 정하게 하되 계정 유무는 드러내지 않는다.
- **사전 조건**: 없음.
- **입력과 행동**: 이메일을 POST.
- **기대 결과**: 있는 이메일이든 없는 이메일이든 302 → `/admin/password_reset/done/`.
- **데이터와 구축**: 공통 구축 + `mail_outbox`. 이메일 → 도착지.
- **예시**: 있는 이메일(`admin@example.com`) → 완료 화면(정상) / 없는 이메일 → 같은 완료 화면(비정상) / 형식이 틀린 이메일 → 200 재표시(비정상) / 틀린 확인 토큰 → "invalid" 안내(비정상).
- **근거**: `settings/base.py:37-75`(설치된 Wagtail · Django 앱 — 프로젝트 고유 코드 없음, 격리 서버에서 실행으로 확인)

#### F-AUTH-007 관리자 권한 없는 사용자
`밖` `확인` — 역할 그룹 없는 로그인 사용자
- **목적**: 계정이 있어도 권한이 없으면 관리자에 들어갈 수 없다.
- **사전 조건**: 그룹이 없는 활성 사용자.
- **입력과 행동**: 로그인한 뒤 `/admin/` GET.
- **기대 결과**: 302 → 로그인 화면 + "You do not have permission to access the admin".
- **데이터와 구축**: 공통 구축. 역할 → 도착지 · 문구.
- **예시**: 그룹 없는 사용자 → 위 문구(권한 — 경계: 계정은 있으나 권한 없음) / 편집자 → 200(권한 — 대조).
- **근거**: `settings/base.py:37-75`(설치된 Wagtail · Django 앱 — 프로젝트 고유 코드 없음, 격리 서버에서 실행으로 확인)

#### F-AUTH-008 편집자 권한
`밖` `확인` — 역할 E
- **목적**: 편집자는 페이지를 쓰고 고칠 수 있지만 발행할 수 없다.
- **사전 조건**: Editors 그룹 사용자, 공개 페이지.
- **입력과 행동**: 편집 화면 GET, 발행 취소 · 잠금 POST.
- **기대 결과**: 편집 화면 200이고 발행 단추가 없다("승인 요청"만). 발행 취소 · 잠금 POST는 302 → `/admin/`, 페이지 상태 불변.
- **데이터와 구축**: 그룹의 페이지 권한(Editors = 추가 · 수정). 공통 구축 → 동작 → 페이지의 발행 · 잠금 상태.
- **예시**: 편집 화면 → 발행 단추 없음(권한) / POST `/admin/pages/68/unpublish/` → 발행 상태 유지(권한) / 삭제 · 이동 화면 → 302 `/admin/`(권한) / 이미지 · 문서 · 문의 제출 목록 → 200(권한 — 허용된 것).
- **근거**: `base/fixtures/bakerydemo.json`(그룹 · 페이지 권한)

#### F-AUTH-009 중재자 권한
`밖` `확인` — 역할 M
- **목적**: 중재자는 발행 · 발행 취소 · 잠금까지 할 수 있다.
- **사전 조건**: Moderators 그룹 사용자.
- **입력과 행동**: 편집 화면 GET, 발행 취소 · 잠금 POST.
- **기대 결과**: 발행 단추가 있다. 발행 취소 POST 뒤 페이지가 미발행이 된다. 잠금도 된다.
- **데이터와 구축**: 그룹의 페이지 권한(Moderators = 추가 · 수정 · 발행 · 잠금). 공통 구축 → 동작 → 페이지 상태.
- **예시**: 편집 화면 → 발행 단추 있음(권한) / 발행 취소 POST → 미발행으로 바뀜(권한 — 편집자와 대조) / 보고서 "Locked Pages" → 200(편집자는 302).
- **근거**: `base/fixtures/bakerydemo.json`

#### F-AUTH-010 관리자 전용 영역
`밖` `확인` — 역할 E · M · A
- **목적**: 분류 · 스니펫 · 사용자 · 설정은 관리자만 다룬다.
- **사전 조건**: 세 역할의 사용자.
- **입력과 행동**: 전용 영역을 GET · POST.
- **기대 결과**: 편집자 · 중재자는 302 → `/admin/` + "Sorry, you do not have permission to access this area.", 생성 0건. 관리자는 200.
- **데이터와 구축**: 공통 구축. (역할, 경로) → 상태 코드 · 생성 증가량.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 권한 | 편집자 · 중재자가 `/admin/base/people/`, `/admin/breads/country/` | 302 `/admin/` | 프로젝트 고유 메뉴 |
  | 권한 | 같은 역할이 `/admin/snippets/` | 302 `/admin/` | 스니펫 |
  | 권한 | 같은 역할이 `/admin/users/`, groups, sites, collections, redirects, locales | 302 + 거부 문구 | 설정 |
  | 권한 | 편집자가 사용자 추가를 POST | 사용자 +0 | 화면만이 아니라 쓰기도 막힌다 |
  | 권한 | 관리자가 위 전부 | 200 | 대조 |
- **주의**: 판을 올리면 ModelAdmin이 빠진다 — 옮긴 뒤 이 권한이 유지되는지가 검증 대상이다.
- **근거**: `base/wagtail_hooks.py:24-72`, `base/fixtures/bakerydemo.json`

#### F-AUTH-011 Django 관리자 접근
`밖` `확인` — 역할 V · E · M · A · `/django-admin/`
- **목적**: Django 기본 관리자는 최고 권한 사용자만 쓴다.
- **사전 조건**: 네 역할.
- **입력과 행동**: GET `/django-admin/`.
- **기대 결과**: 비로그인 · 편집자 · 중재자는 302 → `/django-admin/login/?next=/django-admin/`. 관리자는 200.
- **데이터와 구축**: 공통 구축. 역할 → 상태 코드.
- **예시**: 비로그인 → 302(권한) / 편집자 → 302(권한 — 관리자 화면에는 들어가지만 여기는 안 된다) / 관리자 → 200, 항목 Authentication and Authorization · Taggit · Wagtail documents · Wagtail images.
- **근거**: `urls.py:15`

#### F-AUTH-012 초안 미리보기
`밖` `확인` — 역할 V · E · `/admin/pages/{id}/view_draft/`
- **목적**: 발행 전 내용을 편집자만 본다.
- **사전 조건**: 초안 수정이 있는 페이지.
- **입력과 행동**: GET `/admin/pages/{id}/view_draft/`.
- **기대 결과**: 비로그인 302 → 로그인. 편집자 200에 초안 내용.
- **데이터와 구축**: 공통 구축 + `PageStateFactory`(초안 수정). 역할 → 상태 코드 · 초안 표식 유무.
- **예시**: 비로그인 → 302(권한) / 편집자 → 초안 제목이 보임(권한) / 방문자 화면 → 초안 없음(F-SITE-008과 짝).
- **근거**: `settings/base.py:37-75`(설치된 Wagtail · Django 앱 — 프로젝트 고유 코드 없음, 격리 서버에서 실행으로 확인)

#### F-AUTH-013 열람 제한 페이지
`밖` `확인` — 역할 V · 로그인 사용자 · E · M · A · ⚠4
- **목적**: 지정한 페이지를 로그인 · 비밀번호 · 그룹으로 가린다.
- **사전 조건**: 페이지에 열람 제한(기준 0건 → `PageStateFactory`).
- **입력과 행동**: 제한 페이지 GET, 암호 폼 POST.
- **기대 결과**: 아래 표. ⚠4: 제한 페이지의 제목 · 링크는 목록 · 태그 · 홈 · 메뉴 · 사이트 검색에 그대로 나온다(API · 사이트맵에서는 빠진다).
- **데이터와 구축**: 열람 제한(종류: 로그인 / 비밀번호 / 그룹). 공통 구축 → `PageStateFactory` → (역할, 암호) → 상태 코드 · 도착지.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 권한 | 로그인 제한 · 비로그인 | 302 → `/_util/login/?next={경로}` | 제한 종류 1 |
  | 권한 | 로그인 제한 · 로그인 사용자 | 200 | 대조 |
  | 권한 | 비밀번호 제한 · GET | 200 "Password required" 폼(본문 없음) | 제한 종류 2 |
  | 비정상 / 정상 | 틀린 암호 / 맞는 암호 | 200 + 오류 / 302 → 페이지 200 | 암호 경계 |
  | 권한 | 그룹 제한(Moderators) · 편집자 / 중재자 | 302 / 200 | 제한 종류 3 |
  | 상태 | 부모에 로그인 제한 → 자식 글 | 302(상속) | 제한은 자식에게 내려간다 |
  | **⚠4** | 제한 페이지가 목록 · 검색 · 메뉴에 | 제목이 그대로 나옴 | 기존 위험 — 기대값으로 잠글지 결정 필요 |
- **근거**: `settings/base.py:37-75`(설치된 Wagtail · Django 앱 — 프로젝트 고유 코드 없음, 격리 서버에서 실행으로 확인)

#### F-AUTH-014 열람 제한 문서
`밖` `확인` — 역할 V · 로그인 사용자 · `/documents/{id}/{이름}` · ⚠4
- **목적**: 제한한 컬렉션의 문서는 권한이 있어야 내려받는다.
- **사전 조건**: 문서 1건 + 컬렉션 열람 제한(기준 문서 0건 → `DocumentFactory`).
- **입력과 행동**: GET `/documents/{id}/{파일 이름}`.
- **기대 결과**: 제한 없음 → 200 첨부. 로그인 제한 → 비로그인 302 → `/_util/login/`, 로그인 200. 틀린 파일 이름 → 404.
- **데이터와 구축**: 공통 구축 → `CollectionFactory` · `DocumentFactory` → 역할 → 상태 코드.
- **예시**: 제한 없는 문서 → 200 `Content-Disposition: attachment`(정상) / 로그인 제한 · 비로그인 → 302(권한) / 비밀번호 제한 → 암호 폼(권한) / 틀린 파일 이름 → 404(비정상) / 문서 0건에서 `/documents/999/x.pdf` → 404(0건 상태). ⚠4: 같은 문서가 API와 `/media/` 직접 주소로는 제한 없이 열린다.
- **근거**: `urls.py:18`

### 7.12 ADMIN — 편집자 화면 (제안 DOMAIN)

공통 구축: `baseline_db` → `role_users` → 관리자 화면 요청 → 상태 코드 · 화면의 글. 쓰기 동작(저장 · 발행 · 삭제)은 이번 조사에서 실행하지 않은 것이 많다(8절).

#### F-ADMIN-001 관리자 첫 화면
`밖` `확인` — 역할 E · M · A · `/admin/`
- **목적**: 로그인 뒤 사이트 현황을 보여 준다.
- **사전 조건**: 로그인.
- **입력과 행동**: GET `/admin/`.
- **기대 결과**: "Welcome to the bakerydemo Wagtail CMS", 요약 "30 Pages / 37 Images / 0 Documents".
- **데이터와 구축**: 공통 구축. 역할 → 환영 문구 · 요약 수.
- **예시**: 관리자 → 위 문구와 수(정상) / 페이지 1개 추가 뒤 → 31 Pages(상태) / 비로그인 → 로그인 화면(권한 — F-AUTH-001).
- **근거**: `urls.py:17`, `settings/base.py:187`

#### F-ADMIN-002 관리자 메뉴 구성
`밖` `확인` — 역할 E · M · A · `/admin/`
- **목적**: 역할에 맞는 메뉴만 보여 준다.
- **사전 조건**: 세 역할의 사용자.
- **입력과 행동**: GET `/admin/`의 옆 메뉴.
- **기대 결과**: 아래 표. 프로젝트 고유 메뉴는 "Bread Categories"와 "Bakery Misc" 둘이다.
- **데이터와 구축**: 공통 구축. 역할 → 메뉴 항목 목록.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 권한 | 편집자 | Pages, Images, Documents, Forms, Reports(Workflows, Workflow tasks, Site history, Aging pages), Account, Log out | 가장 좁은 역할 |
  | 권한 | 중재자 | 편집자 + Reports › Locked Pages | 한 항목 차이 |
  | 권한 | 관리자 | 위 + Bread Categories(Bread Ingredients · Bread Types · Countries Of Origin), Bakery Misc(People · Footer Text), Snippets, Settings(Workflows · Workflow tasks · Users · Groups · Sites · Locales · Collections · Redirects · Promoted search results) | 전체 |
- **근거**: `base/wagtail_hooks.py:41-72`

#### F-ADMIN-003 빵 분류 관리
`밖` `일부` — 역할 A · `/admin/breads/{breadingredient|breadtype|country}/`
- **목적**: 빵의 재료 · 종류 · 원산지 목록을 관리한다.
- **사전 조건**: 관리자 로그인.
- **입력과 행동**: 목록 GET, 검색. 추가 · 수정 · 삭제는 화면만 확인했다.
- **기대 결과**: 목록 5 · 18 · 25행, 검색창, 추가 · 수정 · 삭제 단추. 입력 필드는 이름 하나(필수).
- **데이터와 구축**: BreadIngredient(`name` 255) · BreadType(`title` 255) · Country(`title` 100). 공통 구축 → (경계) Factory → 목록 · 검색 결과 수.
- **예시**: Countries 목록 → 25행(정상) / `?q=Japan` → 1건, `?q=flat` → 2건, `?q=zzz` → 0건(정상 · 0건) / Country 이름 100자 · 101자 → 미확인(경계 — 폼 제출 안 함).
- **근거**: `base/wagtail_hooks.py:24-45`, `breads/models.py:20-83`

#### F-ADMIN-004 사람 · 바닥글 관리
`밖` `일부` — 역할 A · `/admin/base/people/`, `/admin/base/footertext/`
- **목적**: 글의 저자와 바닥글 문구를 관리한다.
- **사전 조건**: 관리자 로그인.
- **입력과 행동**: 목록 GET, 검색, 직함 필터.
- **기대 결과**: People 열 — First name · Last name · Job title · Thumb image. 직함 필터 4종(Assistant Editor, Designer, Director, Editorial Manager). Footer Text 1행.
- **데이터와 구축**: People(이름 · 성 · 직함 각 254자 필수, 이미지 선택). 공통 구축 → 목록 · 필터 결과 수.
- **예시**: People 목록 → 4행(정상) / `?q=Roberta` → 1건, `?q=Director` → 1건(정상) / 이름 254자 · 255자 → 미확인(경계).
- **근거**: `base/wagtail_hooks.py:48-66`, `base/models.py:26-103`

#### F-ADMIN-005 스니펫 메뉴
`밖` `확인` — 역할 A · `/admin/snippets/`
- **목적**: 같은 5개 모델을 스니펫으로도 관리한다(두 번째 입구).
- **사전 조건**: 관리자 로그인.
- **입력과 행동**: GET `/admin/snippets/`와 모델별 목록.
- **기대 결과**: Bread ingredients, Bread types, Countries of Origin, Footer Text, People 5종. 목록은 20건씩.
- **데이터와 구축**: 공통 구축. 모델 → 목록 건수.
- **예시**: 스니펫 첫 화면 → 5종(정상) / Countries → 25건 중 20건(경계 — 쪽당 20) / 편집자 → 302(권한 — F-AUTH-010). 5개 모델이 스니펫과 ModelAdmin 양쪽에 등록돼 있다 — 판을 올릴 때 ModelAdmin 제거의 영향 지점이다.
- **근거**: `base/models.py:26,85`, `breads/models.py:19,40,62`

#### F-ADMIN-006 페이지 유형 배치 규칙
`밖` `확인` — 역할 E · M · A · 페이지 추가 화면 · ⚠11
- **목적**: 페이지 유형을 정해진 자리에만 만들게 한다.
- **사전 조건**: 로그인.
- **입력과 행동**: 부모 페이지에서 "하위 페이지 추가"를 연다.
- **기대 결과**: 아래 표.
- **데이터와 구축**: 유형별 부모 · 자식 제한. 공통 구축 → 부모 페이지 → 고를 수 있는 유형 목록.
- **예시**

  | 구분 | 입력 | 기대 결과 | 선정 근거 |
  |---|---|---|---|
  | 정상 | 블로그 색인 아래 추가 | 글 작성 화면으로 바로 | 허용 유형이 하나 |
  | 정상 | 빵 색인 · 매장 색인 아래 | 각각 빵 · 매장만 | 같은 규칙 |
  | 비정상 | 글 · 갤러리 아래 추가 | "Sorry, you do not have permission to access this area." | 하위 금지 |
  | 정상 | 홈 · About · 문의 아래 | 7종 선택(Blog index, Breads index, Form, Gallery, Home, Locations index, Standard) | 제한 없는 부모 |
  | **⚠11** | 빵 상세 · 매장 상세 아래 | 같은 7종이 선택된다 | 하위 제한이 빠져 있다 |
- **근거**: `blog/models.py:126,130,160`, `breads/models.py:147,178`, `locations/models.py:103,209`, `base/models.py:327`

#### F-ADMIN-007 유형별 편집 폼
`밖` `일부` — 역할 E · M · A · `/admin/pages/{id}/edit/`
- **목적**: 페이지 유형마다 맞는 입력란을 준다.
- **사전 조건**: 로그인. 화면만 확인했고 저장 · 발행은 실행하지 않았다.
- **입력과 행동**: 편집 화면 GET.
- **기대 결과**: 탭 Content / Promote / Settings. 유형별 입력란 — 글: 부제 · 소개 · 이미지 · 본문 · 발행일 · 저자(최소 1명) · 태그 / 빵: 소개 · 이미지 · 본문 · 원산지(25개 중 선택) · 종류(18개 중 선택) · 재료(5개 체크) / 매장: 소개 · 이미지 · 본문 · 주소 · 위경도 · 영업시간 줄 / 갤러리: 소개 · 본문 · 이미지 · 컬렉션 / 문의: 이미지 · 본문 · 폼 필드 줄(유형 13종) · 감사 문구 · 주소 · 제목.
- **데이터와 구축**: 공통 구축. 유형 → 입력란 이름 집합.
- **예시**: 글 편집 화면 → 위 입력란(정상) / 저자 0명으로 저장 → 미확인(경계 — 최소 1명 규칙) / 본문 블록 선택 → 5종(정상). 판을 올리면 편집 폼 구성 방식이 바뀐다 — 입력란 이름이 같은지가 검증 대상이다.
- **근거**: `blog/models.py:79`, `breads/models.py:125`, `locations/models.py:166`, `base/models.py:251,318,355`(각 유형의 편집 폼 구성)

#### F-ADMIN-008 Wagtail 기본 제공 화면
`밖` `일부` — 역할 E · M · A · `/admin/…`
- **목적**: Wagtail이 기본으로 주는 관리 화면이 열린다.
- **사전 조건**: 로그인. 열리는 것만 확인했고 쓰기 동작은 실행하지 않았다.
- **입력과 행동**: 각 화면 GET.
- **기대 결과**: 200 — 페이지 탐색 · 검색 · 이력 · 이동 · 복사 · 삭제, 이미지(목록 · 검색 · 올리기), 문서, 컬렉션, 사용자, 그룹, 사이트, 리다이렉트, 추천 검색어, 워크플로("Moderators approval"), 보고서 5종, 계정.
- **데이터와 구축**: 공통 구축. (역할, 화면 경로) → 상태 코드.
- **예시**: 관리자가 각 화면 → 200(정상 — 화면당 한 행) / 태그 자동완성 `?term=ye` → `["yeast"]`(정상) / 편집자가 설정 화면 → 302(권한 — F-AUTH-010). 굵은 단위로만 잡았다 — 판마다 화면이 크게 달라지므로 "열린다"까지만 본다.
- **근거**: `settings/base.py:44-60`

#### F-ADMIN-009 공개 화면 편집 도구
`밖` `확인` — 역할 E · M · A · 공개 화면
- **목적**: 로그인한 편집자가 공개 화면에서 바로 편집으로 간다.
- **사전 조건**: 로그인.
- **입력과 행동**: 로그인한 채 공개 페이지 GET.
- **기대 결과**: 편집 도구(userbar)가 붙는다. 비로그인에는 없다.
- **데이터와 구축**: 공통 구축. 역할 → 도구 마크업 유무.
- **예시**: 편집자가 `/` → 도구 있음(권한) / 비로그인 `/` → 없음(권한) / 그룹 없는 로그인 사용자 → 없음(권한 — 경계).
- **근거**: `templates/base.html:8`

## 8. 확인하지 못한 것

| 무엇 | 왜 | 걸린 기능 |
|---|---|---|
| ☰ 단추의 실제 펼침, 드롭다운 펼침, 좁은 화면 배치 | 브라우저 없음 | F-NAV-003 · 005 |
| 목표 판(Wagtail 8.1 · Django 6)에서의 모든 동작 | 아직 올리지 않았다 | 전부 |
| 관리자의 쓰기 동작(페이지 생성 · 수정 · 발행 · 삭제, 스니펫 저장, 이미지 · 문서 올리기, 제출 삭제) | 화면 열림까지만 확인 | F-ADMIN-003 · 004 · 007 · 008, F-LOC-005 |
| 워크플로 승인 흐름, 예약 발행 · 만료 처리 | 실행 안 함 | F-AUTH-008 · 009, F-SITE-007 |
| Google 지도 표시, 임베드 블록 | 외부 서비스 | F-LOC-004, F-PAGE-005 |
| 문서가 있을 때의 API 항목 구조 | 문서 0건 | F-API-009 |
| 검색 결과 10건 초과 상태 | 기준 데이터 최대 7건 | F-SEARCH-006 |
| 운영 설정(`production.py`)으로 띄운 동작: 오류 화면, 정적 파일, 환경변수 | 의존 패키지 미설치 | F-SITE-002 · 003 |
| 메일의 실제 발송, 받는 주소가 비었을 때 | 콘솔 출력만 확인 | F-FORM-005 |
| 문의 성공 뒤 새로 고침 재제출 | 실행 안 함 | F-FORM-002 |
| `load_initial_data` 실행 | 실행 안 함 | F-DATA-004 |
| PostgreSQL · Linux에서의 동작(정렬의 null 위치, 영업 상태의 시각 기준) | SQLite · Windows에서만 실행 | F-BLOG-001, F-BREAD-001, F-LOC-003 |
| 원본 `bakerydemodb`의 값 | 격리 복사본으로 조사(행 수 일부만 원본을 읽기 전용으로 확인) | F-DATA-001~003 |

## 9. 의심 동작과 기존 위험

고치지 않았다. "올린 뒤에도 그대로"가 목표이므로 고칠지는 사용자가 정한다. 실행으로 재현한 것은 `확인`이다.

| ⚠ | 내용 | 근거 | 수준 | 걸린 기능 |
|---|---|---|---|---|
| 1 | 매장 영업 상태가 화 · 목요일에 항상 closed. 코드는 `TUE` · `THU`로 찾고 데이터는 `TUES` · `THUR`다. 시각도 서버 OS의 현지 시각이다 | `locations/models.py:185-197`, `locations/choices.py` | 확인 | F-LOC-003 |
| 2 | 검색 오탐. 다른 모델의 색인 항목과 번호가 같은 페이지가 결과에 섞인다(`bread` → Bagel, `bolani` → Appam, `baking soda` → Bammy) | 페이지 39 "Bagel" = 이미지 39 "Rye Bread" | 확인 | F-SEARCH-002, F-API-003 |
| 3 | 검색 500. 공백만 · 큰따옴표 · NUL 문자가 든 검색어. `/api/v2/pages/?search=`도 같다 | `q=%20` → 500, `q=%22bread` → 500 | 확인 | F-SEARCH-005, F-API-005 |
| 4 | 열람 제한 페이지의 제목 · 링크가 목록 · 태그 · 홈 · 메뉴 · 검색에 나온다. 컬렉션 제한은 API · `/media/` · 갤러리에 적용되지 않는다 | 목록 조회에 공개 여부 조건이 없다 | 확인 | F-AUTH-013 · 014, F-API-008 |
| 5 | 검색 화면과 404 화면의 `<title>` 지정이 무시된다 | `templates/search/search_results.html:4`, `templates/404.html:3` | 확인 | F-PAGE-006 |
| 6 | 태그 화면: 순서가 트리순(목록 화면은 날짜순), h1이 비고 태그 목록 · 빵부스러기 · 현재 구역 표시가 없다 | `blog/models.py:194-198,206-210` | 확인 | F-BLOG-003 |
| 7 | 문의 폼의 오류 문구가 Subject 것만 나온다. 성공 응답이 200이라 새로 고침하면 재제출된다 | `templates/base/form_page.html:29-35` | 확인(재제출은 미확인) | F-FORM-002 · 003 |
| 8 | 쪽 번호 링크가 `?page=&page=2`. 1쪽뿐이어도 쪽 나눔이 표시된다. 검색은 10건 초과분으로 갈 링크가 없다 | `templates/includes/pagination.html:19`, `search/views.py:47-54` | 확인 | F-BREAD-003, F-SEARCH-006 |
| 9 | API · 사이트맵 · 찾기 리다이렉트의 호스트가 Site 레코드(`127.0.0.1:8000`)로 고정이다 | 8041로 요청해도 `:8000` | 확인 | F-API-001 · 002 · 004, F-SITE-001 |
| 10 | 상태 불일치: 미발행 부모의 자식은 계속 열리고 홈 · 검색 · API에 남는다. 미발행 페이지로 가는 홈 링크가 남는다. 만료 시각이 지나도 공개 | `templates/base/home_page.html:16,108` | 확인 | F-SITE-007, F-PAGE-001 |
| 11 | 홈 추천 구역 1이 4개를 보여 준다(도움말은 3개). 빵 · 매장 상세 아래에 아무 유형이나 추가된다 | `templates/base/home_page.html:43`, `base/models.py:214-215` | 확인 | F-PAGE-002, F-ADMIN-006 |
| 12 | 언어 3개를 선언했지만 로케일은 en뿐이고 언어별 URL이 없다 | `settings/base.py:189-195` | 확인 | F-SITE-006 |
| 13 | GET 요청으로 로그아웃된다 | `/admin/logout/` GET → 302 | 확인 | F-AUTH-005 |
| 14 | 데이터 어긋남: 매장 slug가 이름과 다르다(Hof = `new-york`, Vik = `london`, Selfoss = `wellington`), 종류에 "asdf", 원산지 값 2개에 줄바꿈, 안 쓰는 태그 5개, 재료 연결 0건, 참조 없는 미디어 파일 2개 | 격리 DB 조회 | 확인 | F-DATA-003, F-LOC-004 |
| 15 | 이상 데이터에서 500: 같은 요일 영업시간이 겹칠 때, 좌표에 쉼표가 없을 때. 휴무 표시가 있어도 시각이 있으면 open | `locations/models.py:190,203-204` | 확인 | F-LOC-003 · 004 |
| 16 | 쓰이지 않는 것: 템플릿 3개(`search/search_box.html` 등), 편집은 되지만 화면에 안 나오는 필드(일반 페이지의 소개, 갤러리의 본문, 색인 3개의 이미지) | 템플릿 대조 | 코드만 | F-PAGE-003 · 004 |
| 17 | 편집자가 넣은 HTML이 그대로 출력되는 곳(검색 결과의 설명, 홈 프로모 본문). 제출 CSV가 `=`로 시작하는 값을 그대로 쓴다. 문의 · 검색에 크기 · 빈도 제한이 없다 | `templates/search/search_results.html:29`, `templates/base/home_page.html:34` | 확인 | F-SEARCH-002, F-PAGE-001, F-FORM-004 |
| 18 | 설정 위험: `DEBUG=True`, 코드에 박힌 `SECRET_KEY`와 지도 키, `ALLOWED_HOSTS=['*']`, 공개된 기본 계정 `admin` / `changeme`, debug toolbar 상시 등록 | `settings/base.py:23,26,176`, `settings/dev.py:10` | 확인 | F-SITE-002 · 011 |

## 10. 최종 검토

스크립트로 이 파일을 읽어 검사했다(검사 도구는 저장소에 넣지 않았다 — 하네스의 ID 검증 도구는 S0에서 따로 만든다).

| 검토 항목 | 방법 | 결과 |
|---|---|---|
| 누락 — 요청서 8개 | 요청서 기능마다 `필수` 기능이 있는지 | 메뉴 5 · 블로그 3 · 빵 2 · 매장 2 · 검색 2 · 문의 2 · API 2 · 데이터 2 = 20개, 빠진 것 없음 |
| 누락 — 경로와 화면 | `urls.py`의 경로 패턴 11개, 페이지 유형 10종, 템플릿 36개를 기능에 대조 | 경로 · 유형은 모두 기능이 있다. 쓰이지 않는 템플릿 3개는 기능이 아니라 ⚠16으로 뺐다 |
| 누락 — 세 관점 | 기능 · 확장성(데이터) · 보안 세 보고의 항목을 합침 | 겹치는 것을 합쳐 85개. 보안 · 데이터 관점의 "기존 위험"은 기능이 아니라 9절(18건)로 보냈다 |
| 중복 | 한눈에 보기 표와 기능 블록의 ID 집합 · 순서 · 이름 대조 | 85 = 85, 중복 0, 이름 불일치 0 |
| ID 규칙 | `F-{DOMAIN}-{NNN}` 형식, 영문 대문자, 3자리 숫자, DOMAIN별 001부터 연속 | 형식 위반 0, 번호 건너뜀 0 |
| 끊어진 참조 | 본문의 기능 ID · ⚠ 번호 · D 번호가 정의돼 있는지 | 끊어진 참조 0. ⚠ 18개 · D 9개 모두 본문에서 쓰인다 |
| 구조 일관성 | 기능 블록마다 7개 항목(목적 · 사전 조건 · 입력과 행동 · 기대 결과 · 데이터와 구축 · 예시 · 근거)이 있는지 | 85개 모두 있음 |
| 근거의 실재 | 근거에 적은 코드 경로가 있고 줄 번호가 파일 길이 안인지 | 경로와 줄 범위 모두 유효. Wagtail 기본 기능 9개는 프로젝트 고유 코드가 없어 설치 앱 목록을 근거로 적었다 |
| 데이터 구축 가능성 | 기능마다 필요한 데이터가 기준 DB 또는 6.3절의 Factory로 만들어지는지 | 만들 수 없는 것 4건: F-NAV-003(브라우저 필요), F-LOC-004의 지도 표시 · F-PAGE-005의 임베드(외부 서비스), F-SITE-002 · 003의 운영 설정 경로 |
| 커버리지 | 기능마다 예시에 정상 외의 축(경계 · 직전 · 직후 · 비정상 · 누락 · 권한 · 상태)이 있는지 | 85개 모두 하나 이상. `필수` 20개 중 15개는 둘 이상, 5개(F-NAV-002, F-BLOG-002, F-SEARCH-002, F-SEARCH-003, F-FORM-002)는 하나다 — 이 5개의 나머지 축은 짝 기능(F-NAV-004 · 005, F-BLOG-004, F-SEARCH-004 · 005, F-FORM-003)에 있다. 기준 데이터에 0건인 상태(재료 연결, 문서, 리다이렉트, 열람 제한, 하위 메뉴)는 Factory 사례로 잡았다 |

범위별: 필수 20 · 인접 20 · 밖 45. 확인 수준별: 확인 68 · 일부 15 · 코드만 2.

### 검토에서 남은 약점

- 기대 결과의 대부분은 격리 복사본에서 **한 번** 관측한 값이다. 기준값으로 굳히기 전에 S2에서 다시 뽑아야 한다.
- 관리자 쪽(ADMIN · AUTH) 23개 중 쓰기 동작은 대부분 실행하지 않았다. 범위 결정(D2)에서 넣기로 하면 추가 조사가 필요하다.
- ⚠ 표시가 붙은 기대 결과는 결정(D3 · D4 · D5 · D7) 전까지 합격 기준이 아니다.
