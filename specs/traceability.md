# traceability — 기능 ↔ 소스 ↔ 테스트 매핑

도구가 만든 파일이다. **손으로 고치지 않는다** — `tools/trace.py build` 가 다시 쓴다.
원본은 `specs/FEATURE_CHECKLIST.md`(기능), `specs/trace-map.json`(기능 → 소스), `tests/` 의 테스트 코드(테스트 → 기능)이고, 구조는 `specs/MAPPING.md` 에 있다.
간접 소스는 코드에서 계산한 것이다(import · 템플릿 extends/include/load/static · 템플릿 이름 문자열).

## 1. 요약

| 항목 | 수 |
|---|---|
| 기능 | 85 |
| 테스트 사례 | 130 |
| 테스트가 있는 기능 | 18 |
| 프로젝트 소스가 있는 기능 | 70 |
| 프레임워크가 제공하는 기능(프로젝트 소스 없음) | 15 |
| 기능에 걸린 소스 파일 | 145 |

## 2. 기능 → 소스 → 테스트

소스 경로는 `bakerydemo/` 를 뺀 것이다. `파일::이름` 은 그 파일의 클래스 · 함수 하나를 뜻한다.

| 기능 | 이름 | 범위 | 직접 소스 | 간접 | 테스트 |
|---|---|---|---|---|---|
| F-NAV-001 | 위 메뉴 항목 | 필수 | `base/templatetags/navigation_tags.py::top_menu`, `base/templatetags/navigation_tags.py::get_site_root`, `templates/tags/top_menu.html`, `templates/includes/header.html` | 4 | 8 |
| F-NAV-002 | 전 화면 도달 | 필수 | `templates/base.html`, `templates/includes/header.html`, `templates/tags/top_menu.html`, `base/templatetags/navigation_tags.py::top_menu` | 17 | 15 |
| F-NAV-003 | 좁은 화면 ☰ 단추 | 필수 | `templates/includes/header.html`, `static/js/bootstrap.min.js`, `static/js/jquery-1.12.4.min.js`, `static/css/bootstrap.min.css`, `static/css/main.css` | 6 | 1 |
| F-NAV-004 | 현재 구역 표시 | 밖 | `base/templatetags/navigation_tags.py::top_menu`, `templates/tags/top_menu.html` | 4 | 0 |
| F-NAV-005 | 하위 메뉴 | 밖 | `base/templatetags/navigation_tags.py::top_menu_children`, `base/templatetags/navigation_tags.py::has_menu_children`, `templates/tags/top_menu_children.html`, `templates/tags/top_menu.html`, `static/js/bootstrap.min.js` | 3 | 0 |
| F-NAV-006 | 빵부스러기 | 밖 | `base/templatetags/navigation_tags.py::breadcrumbs`, `templates/tags/breadcrumbs.html`, `templates/base.html` | 18 | 0 |
| F-NAV-007 | 바닥글 | 밖 | `base/templatetags/navigation_tags.py::get_footer_text`, `templates/base/include/footer_text.html`, `templates/includes/footer.html`, `base/models.py::FooterText` | 3 | 0 |
| F-BLOG-001 | 글 목록과 순서 | 필수 | `blog/models.py::BlogIndexPage`, `blog/models.py::BlogPage`, `templates/blog/blog_index_page.html` | 30 | 10 |
| F-BLOG-002 | 태그 목록 | 필수 | `blog/models.py::BlogIndexPage`, `blog/models.py::BlogPageTag`, `templates/blog/blog_index_page.html` | 30 | 2 |
| F-BLOG-003 | 태그별 글 | 필수 | `blog/models.py::BlogIndexPage`, `blog/models.py::BlogPageTag`, `templates/blog/blog_index_page.html` | 30 | 11 |
| F-BLOG-004 | 태그 경로 예외 처리 | 인접 | `blog/models.py::BlogIndexPage`, `templates/includes/messages.html` | 30 | 0 |
| F-BLOG-005 | 글 상세 | 인접 | `blog/models.py::BlogPage`, `blog/models.py::BlogPeopleRelationship`, `blog/models.py::BlogPageTag`, `base/models.py::People`, `templates/blog/blog_page.html` | 29 | 0 |
| F-BREAD-001 | 빵 목록(원산지 · 종류) | 필수 | `breads/models.py::BreadsIndexPage`, `breads/models.py::BreadPage`, `breads/models.py::Country`, `breads/models.py::BreadType`, `templates/breads/breads_index_page.html` | 29 | 7 |
| F-BREAD-002 | 빵 상세(원산지 · 종류 · 재료) | 필수 | `breads/models.py::BreadPage`, `breads/models.py::Country`, `breads/models.py::BreadType`, `breads/models.py::BreadIngredient`, `templates/breads/bread_page.html` | 29 | 14 |
| F-BREAD-003 | 빵 목록 페이지 나눔 | 인접 | `breads/models.py::BreadsIndexPage`, `templates/includes/pagination.html`, `templates/breads/breads_index_page.html` | 28 | 0 |
| F-LOC-001 | 매장 목록 | 인접 | `locations/models.py::LocationsIndexPage`, `locations/models.py::LocationPage`, `templates/locations/locations_index_page.html` | 29 | 0 |
| F-LOC-002 | 영업시간 표 | 필수 | `locations/models.py::OperatingHours`, `locations/models.py::LocationOperatingHours`, `locations/models.py::LocationPage`, `locations/choices.py`, `templates/locations/location_page.html` | 28 | 7 |
| F-LOC-003 | 영업 상태 문구 | 필수 | `locations/models.py::LocationPage`, `locations/models.py::OperatingHours`, `locations/choices.py`, `templates/locations/location_page.html` | 28 | 9 |
| F-LOC-004 | 주소와 지도 | 인접 | `locations/models.py::LocationPage`, `templates/locations/location_page.html` | 29 | 0 |
| F-LOC-005 | 위경도 입력 규칙 | 밖 | `locations/models.py::LocationPage` | 30 | 0 |
| F-SEARCH-001 | 헤더 검색창 | 인접 | `templates/includes/header.html` | 6 | 0 |
| F-SEARCH-002 | 검색 결과 | 필수 | `search/views.py::search`, `templates/search/search_results.html` | 40 | 10 |
| F-SEARCH-003 | 검색 범위 | 필수 | `search/views.py::search`, `blog/models.py::BlogPage`, `breads/models.py::BreadPage`, `locations/models.py::LocationPage` | 38 | 8 |
| F-SEARCH-004 | 빈 검색 · 무결과 | 인접 | `search/views.py::search`, `templates/search/search_results.html` | 40 | 0 |
| F-SEARCH-005 | 검색어 이스케이프와 이상 입력 | 인접 | `search/views.py::search`, `templates/search/search_results.html` | 40 | 0 |
| F-SEARCH-006 | 결과 쪽 나눔 | 인접 | `search/views.py::search`, `templates/search/search_results.html` | 40 | 0 |
| F-SEARCH-007 | 검색어 기록 | 밖 | `search/views.py::search` | 41 | 0 |
| F-FORM-001 | 문의 화면 | 필수 | `base/models.py::FormPage`, `base/models.py::FormField`, `templates/base/form_page.html` | 28 | 2 |
| F-FORM-002 | 문의 제출 → 감사 화면 | 필수 | `base/models.py::FormPage`, `base/models.py::FormField`, `templates/base/form_page.html`, `templates/base/form_page_landing.html` | 27 | 5 |
| F-FORM-003 | 입력 검증 | 인접 | `base/models.py::FormPage`, `base/models.py::FormField`, `templates/base/form_page.html` | 28 | 0 |
| F-FORM-004 | 제출 저장 · 열람 · 내보내기 | 인접 | `base/models.py::FormPage`, `base/models.py::FormField` + (Wagtail 제공) | 29 | 0 |
| F-FORM-005 | 문의 알림 메일 | 인접 | `base/models.py::FormPage` + (Wagtail 제공) | 29 | 0 |
| F-API-001 | 페이지 목록 | 필수 | `api.py` + (Wagtail 제공) | 0 | 5 |
| F-API-002 | 페이지 상세 | 필수 | `api.py` + (Wagtail 제공) | 0 | 7 |
| F-API-003 | 거르기 · 정렬 · 쪽 나눔 | 인접 | `api.py` + (Wagtail 제공) | 0 | 0 |
| F-API-004 | 경로로 찾기 | 인접 | `api.py` + (Wagtail 제공) | 0 | 0 |
| F-API-005 | 파라미터 검증과 오류 응답 | 인접 | `api.py` + (Wagtail 제공) | 0 | 0 |
| F-API-006 | 읽기 전용 | 인접 | `api.py` + (Wagtail 제공) | 0 | 0 |
| F-API-007 | 노출 범위 | 인접 | `api.py` + (Wagtail 제공) | 0 | 0 |
| F-API-008 | 이미지 목록 · 상세 | 밖 | `api.py` + (Wagtail 제공) | 0 | 0 |
| F-API-009 | 문서 목록 | 밖 | `api.py` + (Wagtail 제공) | 0 | 0 |
| F-DATA-001 | 페이지 보존 | 필수 | `base/models.py`, `blog/models.py`, `breads/models.py`, `locations/models.py` | 44 | 6 |
| F-DATA-002 | 이미지 보존 | 필수 | (Wagtail 제공) | 0 | 4 |
| F-DATA-003 | 부속 데이터와 관계 보존 | 인접 | `base/models.py`, `blog/models.py`, `breads/models.py`, `locations/models.py` | 44 | 0 |
| F-DATA-004 | 초기 데이터 적재 명령 | 밖 | `base/management/commands/load_initial_data.py`, `base/fixtures/**` | 0 | 0 |
| F-PAGE-001 | 홈 머리 구역 | 필수 | `base/models.py::HomePage`, `templates/base/home_page.html` | 26 | 0 |
| F-PAGE-002 | 홈 추천 구역 | 필수 | `base/models.py::HomePage`, `templates/base/home_page.html` | 26 | 0 |
| F-PAGE-003 | 일반 페이지(About) | 밖 | `base/models.py::StandardPage`, `templates/base/standard_page.html`, `templates/base/include/header.html` | 26 | 0 |
| F-PAGE-004 | 갤러리 | 밖 | `base/models.py::GalleryPage`, `templates/base/gallery_page.html`, `base/templatetags/gallery_tags.py::gallery`, `templates/tags/gallery.html` | 27 | 0 |
| F-PAGE-005 | 본문 블록 | 밖 | `base/blocks.py`, `templates/blocks/*.html` | 0 | 0 |
| F-PAGE-006 | 제목 · 설명 · body 클래스 | 밖 | `templates/includes/head.html`, `templates/base.html` | 19 | 0 |
| F-SITE-001 | 사이트맵 | 밖 | `urls.py` + (Wagtail 제공) | 0 | 0 |
| F-SITE-002 | 오류 화면 | 밖 | `templates/404.html`, `templates/500.html`, `urls.py` | 21 | 0 |
| F-SITE-003 | 정적 · 미디어 파일 | 밖 | `static/**`, `urls.py` | 0 | 0 |
| F-SITE-004 | 끝 슬래시 보정 | 밖 | (Django 제공) | 0 | 0 |
| F-SITE-005 | 리다이렉트 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-SITE-006 | 다국어 설정 | 밖 | `settings/base.py` + (Wagtail 제공) | 0 | 0 |
| F-SITE-007 | 발행 상태 연계 | 인접 | `blog/models.py::BlogIndexPage`, `breads/models.py::BreadsIndexPage`, `locations/models.py::LocationsIndexPage`, `base/templatetags/navigation_tags.py::top_menu`, `base/templatetags/navigation_tags.py::top_menu_children`, `search/views.py::search`, `base/models.py::HomePage`, `templates/base/home_page.html` + (Wagtail 제공) | 36 | 0 |
| F-SITE-008 | 초안 비노출 | 인접 | (Wagtail 제공) | 0 | 0 |
| F-SITE-009 | 위조 요청 차단(CSRF) | 밖 | `settings/base.py`, `templates/base/form_page.html` + (Django 제공) | 22 | 0 |
| F-SITE-010 | 보안 응답 헤더 | 밖 | `settings/base.py` + (Django 제공) | 0 | 0 |
| F-SITE-011 | debug toolbar 비노출 | 밖 | `settings/base.py`, `urls.py` | 0 | 0 |
| F-AUTH-001 | 관리자 화면 로그인 필수 | 밖 | `urls.py` + (Wagtail 제공) | 0 | 0 |
| F-AUTH-002 | 로그인 성공과 세션 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-003 | 로그인 실패 응답 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-004 | 로그인 뒤 이동 주소 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-005 | 로그아웃 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-006 | 비밀번호 재설정 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-007 | 관리자 권한 없는 사용자 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-008 | 편집자 권한 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-009 | 중재자 권한 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-010 | 관리자 전용 영역 | 밖 | `base/wagtail_hooks.py`, `base/models.py::People`, `base/models.py::FooterText`, `breads/models.py::Country`, `breads/models.py::BreadIngredient`, `breads/models.py::BreadType` + (Wagtail 제공) | 0 | 0 |
| F-AUTH-011 | Django 관리자 접근 | 밖 | `urls.py` + (Django 제공) | 0 | 0 |
| F-AUTH-012 | 초안 미리보기 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-013 | 열람 제한 페이지 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-AUTH-014 | 열람 제한 문서 | 밖 | `urls.py` + (Wagtail 제공) | 0 | 0 |
| F-ADMIN-001 | 관리자 첫 화면 | 밖 | `settings/base.py` + (Wagtail 제공) | 0 | 0 |
| F-ADMIN-002 | 관리자 메뉴 구성 | 밖 | `base/wagtail_hooks.py` + (Wagtail 제공) | 2 | 0 |
| F-ADMIN-003 | 빵 분류 관리 | 밖 | `base/wagtail_hooks.py::BreadIngredientAdmin`, `base/wagtail_hooks.py::BreadTypeAdmin`, `base/wagtail_hooks.py::BreadCountryAdmin`, `base/wagtail_hooks.py::BreadModelAdminGroup`, `breads/models.py::Country`, `breads/models.py::BreadIngredient`, `breads/models.py::BreadType` | 1 | 0 |
| F-ADMIN-004 | 사람 · 바닥글 관리 | 밖 | `base/wagtail_hooks.py::PeopleModelAdmin`, `base/wagtail_hooks.py::FooterTextAdmin`, `base/wagtail_hooks.py::BakeryModelAdminGroup`, `base/models.py::People`, `base/models.py::FooterText` | 1 | 0 |
| F-ADMIN-005 | 스니펫 메뉴 | 밖 | `base/models.py::People`, `base/models.py::FooterText`, `breads/models.py::Country`, `breads/models.py::BreadIngredient`, `breads/models.py::BreadType` + (Wagtail 제공) | 0 | 0 |
| F-ADMIN-006 | 페이지 유형 배치 규칙 | 밖 | `blog/models.py::BlogPage`, `blog/models.py::BlogIndexPage`, `breads/models.py::BreadPage`, `breads/models.py::BreadsIndexPage`, `locations/models.py::LocationPage`, `locations/models.py::LocationsIndexPage`, `base/models.py::HomePage`, `base/models.py::StandardPage`, `base/models.py::GalleryPage`, `base/models.py::FormPage` | 44 | 0 |
| F-ADMIN-007 | 유형별 편집 폼 | 밖 | `blog/models.py::BlogPage`, `blog/models.py::BlogIndexPage`, `breads/models.py::BreadPage`, `breads/models.py::BreadsIndexPage`, `locations/models.py::LocationPage`, `locations/models.py::LocationsIndexPage`, `base/models.py::HomePage`, `base/models.py::StandardPage`, `base/models.py::GalleryPage`, `base/models.py::FormPage`, `base/blocks.py` | 43 | 0 |
| F-ADMIN-008 | Wagtail 기본 제공 화면 | 밖 | (Wagtail 제공) | 0 | 0 |
| F-ADMIN-009 | 공개 화면 편집 도구 | 밖 | `templates/base.html` + (Wagtail 제공) | 20 | 0 |

## 3. 소스 → 기능

이 파일이 바뀌면 영향받는 기능이다. 직접 = 매핑에 적힌 것, 간접 = 그 소스를 거쳐 닿는 것.

| 소스 | 직접 | 간접 |
|---|---|---|
| `bakerydemo/api.py` | API 001 · 002 · 003 · 004 · 005 · 006 · 007 · 008 · 009 | — |
| `bakerydemo/base/blocks.py` | ADMIN 007 / PAGE 005 | ADMIN 006 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / PAGE 001 · 002 · 003 · 004 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/base/fixtures/bakerydemo.json` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Akranes.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Anadama_bread_1.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Appam_served_with_Coconut_Milk_in_Tamil_Nadu.JPG` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Arepa_asada.JPG` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Bagel.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Baguette_de_pain_WikiCheese_Lausanne.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Bammies.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Bazin.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Bean-jam-bunanpankatori-cityjapan.JPG` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Bedouins_making_bread.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Belgische_waffeln.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Bhakri_1.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Bolani_Afghan_bread_01.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Breads_1.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Capture_decran_2017-03-23_a_15.16.46.png` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Hofn.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Olandshvedebrod_6082070226.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/Sourdough_rye_with_walnuts.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/aevar-gudmundsson-selfoss.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/bakingsoda.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/bostoncream.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/bread5.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/bread6.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/breads1.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/breads2.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/breads3.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/breads4.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/hof-cornell-university-filter.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/lightnin_hopkins.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/muddy_waters.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/muddy_waters_hUPkmSW.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/olivia_ava.jpeg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/reykjavik-sverrir-thorolfsson.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/roberta_johnson.jpeg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/sliced.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/soda_bread.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/sprint_crew.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/vik.jpg` | DATA 004 | — |
| `bakerydemo/base/fixtures/media/original_images/yeast.jpg` | DATA 004 | — |
| `bakerydemo/base/management/commands/load_initial_data.py` | DATA 004 | — |
| `bakerydemo/base/models.py` | ADMIN 004 · 005 · 006 · 007 / AUTH 010 / BLOG 005 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / NAV 007 / PAGE 001 · 002 · 003 · 004 / SITE 007 | ADMIN 002 · 003 · 009 / BLOG 001 · 002 · 003 · 004 / BREAD 001 · 002 · 003 / LOC 001 · 002 · 003 · 004 · 005 / NAV 001 · 002 · 003 · 004 · 005 · 006 / PAGE 006 / SEARCH 001 · 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 009 |
| `bakerydemo/base/templatetags/gallery_tags.py` | PAGE 004 | ADMIN 006 · 007 / DATA 001 · 003 |
| `bakerydemo/base/templatetags/navigation_tags.py` | NAV 001 · 002 · 004 · 005 · 006 · 007 / SITE 007 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 003 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 001 · 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 009 |
| `bakerydemo/base/wagtail_hooks.py` | ADMIN 002 · 003 · 004 / AUTH 010 | — |
| `bakerydemo/blog/models.py` | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 · 005 / DATA 001 · 003 / SEARCH 003 / SITE 007 | SEARCH 002 · 004 · 005 · 006 · 007 |
| `bakerydemo/breads/models.py` | ADMIN 003 · 005 · 006 · 007 / AUTH 010 / BREAD 001 · 002 · 003 / DATA 001 · 003 / SEARCH 003 / SITE 007 | ADMIN 002 · 004 / SEARCH 002 · 004 · 005 · 006 · 007 |
| `bakerydemo/locations/choices.py` | LOC 002 · 003 | ADMIN 006 · 007 / DATA 001 · 003 / LOC 001 · 004 · 005 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/locations/models.py` | ADMIN 006 · 007 / DATA 001 · 003 / LOC 001 · 002 · 003 · 004 · 005 / SEARCH 003 / SITE 007 | SEARCH 002 · 004 · 005 · 006 · 007 |
| `bakerydemo/search/views.py` | SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 | — |
| `bakerydemo/settings/base.py` | ADMIN 001 / SITE 006 · 009 · 010 · 011 | — |
| `bakerydemo/static/css/bootstrap.min.css` | NAV 003 / SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/static/css/bootstrap.min.css.map` | SITE 003 | — |
| `bakerydemo/static/css/font-alegreya.css` | SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/static/css/font-lato.css` | SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/static/css/font-lora.css` | SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/static/css/font-open-sans.css` | SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/static/css/main.css` | NAV 003 / SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/static/fonts/alegreya-v13-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-700.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/alegreya-v13-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-700.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/alegreya-v13-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-regular.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/alegreya-v13-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-regular.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/glyphicons-halflings-regular.eot` | SITE 003 | — |
| `bakerydemo/static/fonts/glyphicons-halflings-regular.svg` | SITE 003 | — |
| `bakerydemo/static/fonts/glyphicons-halflings-regular.ttf` | SITE 003 | — |
| `bakerydemo/static/fonts/glyphicons-halflings-regular.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/glyphicons-halflings-regular.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/lato-v16-latin_latin-ext-300.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/lato-v16-latin_latin-ext-300.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/lato-v16-latin_latin-ext-700.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/lato-v16-latin_latin-ext-700.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/lato-v16-latin_latin-ext-900.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/lato-v16-latin_latin-ext-900.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/lato-v16-latin_latin-ext-regular.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/lato-v16-latin_latin-ext-regular.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/lora-v14-vietnamese_cyrillic-ext_cyrillic_latin_latin-ext-700.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/lora-v14-vietnamese_cyrillic-ext_cyrillic_latin_latin-ext-700.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/lora-v14-vietnamese_cyrillic-ext_cyrillic_latin_latin-ext-700italic.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/lora-v14-vietnamese_cyrillic-ext_cyrillic_latin_latin-ext-700italic.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/lora-v14-vietnamese_cyrillic-ext_cyrillic_latin_latin-ext-italic.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/lora-v14-vietnamese_cyrillic-ext_cyrillic_latin_latin-ext-italic.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/lora-v14-vietnamese_cyrillic-ext_cyrillic_latin_latin-ext-regular.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/lora-v14-vietnamese_cyrillic-ext_cyrillic_latin_latin-ext-regular.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-300.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-300.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-300italic.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-300italic.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-600.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-600.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-600italic.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-600italic.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-700.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-700.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-700italic.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-700italic.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-800.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-800.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-800italic.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-800italic.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-italic.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-italic.woff2` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-regular.woff` | SITE 003 | — |
| `bakerydemo/static/fonts/open-sans-v17-vietnamese_greek_cyrillic-ext_cyrillic_latin_greek-ext_latin-ext-regular.woff2` | SITE 003 | — |
| `bakerydemo/static/img/bread-favicon.ico` | SITE 003 | — |
| `bakerydemo/static/img/favicon.ico` | SITE 003 | — |
| `bakerydemo/static/js/bootstrap.min.js` | NAV 003 · 005 / SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/static/js/html5shiv.min.js` | SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/static/js/jquery-1.12.4.min.js` | NAV 003 / SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/static/js/respond.min.js` | SITE 003 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/templates/404.html` | SITE 002 | — |
| `bakerydemo/templates/500.html` | SITE 002 | — |
| `bakerydemo/templates/base.html` | ADMIN 009 / NAV 002 · 006 / PAGE 006 | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / PAGE 001 · 002 · 003 · 004 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/templates/base/form_page.html` | FORM 001 · 002 · 003 / SITE 009 | ADMIN 006 · 007 / DATA 001 · 003 / FORM 004 · 005 |
| `bakerydemo/templates/base/form_page_landing.html` | FORM 002 | ADMIN 006 · 007 / DATA 001 · 003 / FORM 001 · 003 · 004 · 005 |
| `bakerydemo/templates/base/gallery_page.html` | PAGE 004 | ADMIN 006 · 007 / DATA 001 · 003 |
| `bakerydemo/templates/base/home_page.html` | PAGE 001 · 002 / SITE 007 | ADMIN 006 · 007 / DATA 001 · 003 |
| `bakerydemo/templates/base/include/footer_text.html` | NAV 007 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 001 · 002 · 003 · 004 · 005 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 001 · 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/templates/base/include/header-hero.html` | — | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 · 005 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / PAGE 004 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 · 009 |
| `bakerydemo/templates/base/include/header-index.html` | — | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 · 005 / DATA 001 · 003 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/base/include/header.html` | PAGE 003 | ADMIN 006 · 007 / DATA 001 · 003 |
| `bakerydemo/templates/base/standard_page.html` | PAGE 003 | ADMIN 006 · 007 / DATA 001 · 003 |
| `bakerydemo/templates/blocks/blockquote.html` | PAGE 005 | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / PAGE 001 · 002 · 003 · 004 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/blocks/embed_block.html` | PAGE 005 | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / PAGE 001 · 002 · 003 · 004 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/blocks/heading_block.html` | PAGE 005 | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / PAGE 001 · 002 · 003 · 004 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/blocks/image_block.html` | PAGE 005 | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / PAGE 001 · 002 · 003 · 004 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/blocks/paragraph_block.html` | PAGE 005 | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / PAGE 001 · 002 · 003 · 004 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/blog/blog_index_page.html` | BLOG 001 · 002 · 003 | ADMIN 006 · 007 / BLOG 004 · 005 / DATA 001 · 003 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/blog/blog_page.html` | BLOG 005 | ADMIN 006 · 007 / BLOG 001 · 002 · 003 · 004 / DATA 001 · 003 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/breads/bread_page.html` | BREAD 002 | ADMIN 006 · 007 / BREAD 001 · 003 / DATA 001 · 003 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/breads/breads_index_page.html` | BREAD 001 · 003 | ADMIN 006 · 007 / BREAD 002 / DATA 001 · 003 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/includes/footer.html` | NAV 007 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/templates/includes/head.html` | PAGE 006 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/templates/includes/header.html` | NAV 001 · 002 · 003 / SEARCH 001 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/templates/includes/messages.html` | BLOG 004 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 002 · 006 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/templates/includes/pagination.html` | BREAD 003 | ADMIN 006 · 007 / BREAD 001 · 002 / DATA 001 · 003 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/locations/location_page.html` | LOC 002 · 003 · 004 | ADMIN 006 · 007 / DATA 001 · 003 / LOC 001 · 005 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/locations/locations_index_page.html` | LOC 001 | ADMIN 006 · 007 / DATA 001 · 003 / LOC 002 · 003 · 004 · 005 / SEARCH 002 · 003 · 004 · 005 · 006 · 007 / SITE 007 |
| `bakerydemo/templates/search/search_results.html` | SEARCH 002 · 004 · 005 · 006 | SEARCH 003 · 007 / SITE 007 |
| `bakerydemo/templates/tags/breadcrumbs.html` | NAV 006 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 001 · 002 · 003 · 004 · 005 · 007 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 001 · 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/templates/tags/gallery.html` | PAGE 004 | ADMIN 006 · 007 / DATA 001 · 003 |
| `bakerydemo/templates/tags/top_menu.html` | NAV 001 · 002 · 004 · 005 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 003 · 006 · 007 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 001 · 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/templates/tags/top_menu_children.html` | NAV 005 | ADMIN 006 · 007 · 009 / BLOG 001 · 002 · 003 · 004 · 005 / BREAD 001 · 002 · 003 / DATA 001 · 003 / FORM 001 · 002 · 003 · 004 · 005 / LOC 001 · 002 · 003 · 004 · 005 / NAV 001 · 002 · 003 · 004 · 006 · 007 / PAGE 001 · 002 · 003 · 004 · 006 / SEARCH 001 · 002 · 003 · 004 · 005 · 006 · 007 / SITE 002 · 007 · 009 |
| `bakerydemo/urls.py` | AUTH 001 · 011 · 014 / SITE 001 · 002 · 003 · 011 | — |

## 4. 테스트 → 기능

| 테스트 | 기능 | 축 | 자리 | 상태 |
|---|---|---|---|---|
| T-API-001-FUNC-001 | F-API-001 | 정상 | `tests/api/test_pages.py::test_page_list_returns_published_pages` | active |
| T-API-001-FUNC-002 | F-API-001 | 경계 | `tests/api/test_pages.py::test_page_list_returns_published_pages` | active |
| T-API-001-FUNC-003 | F-API-001 | 상태 | `tests/api/test_pages.py::test_page_list_returns_published_pages` | active |
| T-API-001-FUNC-004 | F-API-001 | 정상 | `tests/api/test_pages.py::test_page_list_item_has_names_and_values` | active |
| T-API-001-REG-001 | F-API-001 | 정상 | `tests/api/test_pages.py::test_page_list_matches_baseline` | active |
| T-API-002-FUNC-001 | F-API-002 | 경계 | `tests/api/test_pages.py::test_page_detail_names_its_parent` | active |
| T-API-002-FUNC-002 | F-API-002 | 정상 | `tests/api/test_pages.py::test_page_detail_names_its_parent` | active |
| T-API-002-FUNC-003 | F-API-002 | 비정상 | `tests/api/test_pages.py::test_page_detail_rejects_unknown_ids` | active |
| T-API-002-FUNC-004 | F-API-002 | 비정상 | `tests/api/test_pages.py::test_page_detail_rejects_unknown_ids` | active |
| T-API-002-FUNC-005 | F-API-002 | 비정상 | `tests/api/test_pages.py::test_page_detail_rejects_unknown_ids` | active |
| T-API-002-FUNC-006 | F-API-002 | 경계 | `tests/api/test_pages.py::test_page_detail_without_slash_redirects` | active |
| T-API-002-REG-001 | F-API-002 | 정상 | `tests/api/test_pages.py::test_page_details_match_baseline` | active |
| T-BLOG-001-FUNC-001 | F-BLOG-001 | 정상 | `tests/blog/test_list.py::test_blog_list_is_newest_first` | active |
| T-BLOG-001-FUNC-002 | F-BLOG-001 | 비정상 | `tests/blog/test_list.py::test_blog_list_is_newest_first` | active |
| T-BLOG-001-FUNC-003 | F-BLOG-001 | 상태 | `tests/blog/test_list.py::test_blog_list_is_newest_first` | active |
| T-BLOG-001-FUNC-004 | F-BLOG-001 | 누락 | `tests/blog/test_list.py::test_blog_list_is_newest_first` | active |
| T-BLOG-001-FUNC-005 | F-BLOG-001 | 정상 | `tests/blog/test_list.py::test_blog_card_shows_date_and_authors` | active |
| T-BLOG-001-FUNC-006 | F-BLOG-001 | 정상 | `tests/blog/test_list.py::test_blog_card_shows_date_and_authors` | active |
| T-BLOG-001-FUNC-007 | F-BLOG-001 | 누락 | `tests/blog/test_list.py::test_blog_card_shows_date_and_authors` | active |
| T-BLOG-001-FUNC-008 | F-BLOG-001 | 경계 | `tests/blog/test_list.py::test_same_day_posts_sit_together` | active |
| T-BLOG-001-FUNC-009 | F-BLOG-001 | 상태 | `tests/blog/test_list.py::test_blog_list_without_posts_says_so` | active |
| T-BLOG-001-REG-001 | F-BLOG-001 | 정상 | `tests/blog/test_list.py::test_blog_cards_match_baseline` | active |
| T-BLOG-002-FUNC-001 | F-BLOG-002 | 정상 | `tests/blog/test_tags.py::test_tag_list_shows_tags_in_use` | active |
| T-BLOG-002-FUNC-002 | F-BLOG-002 | 상태 | `tests/blog/test_tags.py::test_tag_list_shows_tags_in_use` | active |
| T-BLOG-003-FUNC-001 | F-BLOG-003 | 정상 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-002 | F-BLOG-003 | 정상 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-003 | F-BLOG-003 | 정상 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-004 | F-BLOG-003 | 경계 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-005 | F-BLOG-003 | 경계 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-006 | F-BLOG-003 | 경계 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-007 | F-BLOG-003 | 경계 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-008 | F-BLOG-003 | 경계 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-009 | F-BLOG-003 | 상태 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-010 | F-BLOG-003 | 상태 | `tests/blog/test_tags.py::test_tag_page_shows_only_tagged_posts` | active |
| T-BLOG-003-FUNC-011 | F-BLOG-003 | 상태 | `tests/blog/test_tags.py::test_tag_page_without_posts_says_so` | active |
| T-BREAD-001-FUNC-001 | F-BREAD-001 | 정상 | `tests/bread/test_list.py::test_bread_list_is_newest_first` | active |
| T-BREAD-001-FUNC-002 | F-BREAD-001 | 상태 | `tests/bread/test_list.py::test_bread_list_is_newest_first` | active |
| T-BREAD-001-FUNC-003 | F-BREAD-001 | 정상 | `tests/bread/test_list.py::test_bread_item_shows_origin_and_type` | active |
| T-BREAD-001-FUNC-004 | F-BREAD-001 | 정상 | `tests/bread/test_list.py::test_bread_item_shows_origin_and_type` | active |
| T-BREAD-001-FUNC-005 | F-BREAD-001 | 누락 | `tests/bread/test_list.py::test_bread_item_shows_origin_and_type` | active |
| T-BREAD-001-FUNC-006 | F-BREAD-001 | 상태 | `tests/bread/test_list.py::test_bread_item_shows_origin_and_type` | active |
| T-BREAD-001-REG-001 | F-BREAD-001 | 정상 | `tests/bread/test_list.py::test_bread_items_match_baseline` | active |
| T-BREAD-002-FUNC-001 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-002 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-003 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-004 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-005 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-006 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-007 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-008 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-009 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-010 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-011 | F-BREAD-002 | 정상 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-012 | F-BREAD-002 | 누락 | `tests/bread/test_detail.py::test_bread_detail_shows_origin_and_type` | active |
| T-BREAD-002-FUNC-013 | F-BREAD-002 | 상태 | `tests/bread/test_detail.py::test_bread_detail_lists_ingredients` | active |
| T-BREAD-002-FUNC-014 | F-BREAD-002 | 상태 | `tests/bread/test_detail.py::test_unpublished_bread_is_not_served` | active |
| T-DATA-001-FUNC-001 | F-DATA-001 | 정상 | `tests/data/test_preserved.py::test_page_counts_by_type` | active |
| T-DATA-001-FUNC-002 | F-DATA-001 | 정상 | `tests/data/test_preserved.py::test_page_tree_is_consistent` | active |
| T-DATA-001-FUNC-003 | F-DATA-001 | 비정상 | `tests/data/test_preserved.py::test_differences_from_baseline_are_reported` | active |
| T-DATA-001-FUNC-004 | F-DATA-001 | 누락 | `tests/data/test_preserved.py::test_differences_from_baseline_are_reported` | active |
| T-DATA-001-REG-001 | F-DATA-001 | 정상 | `tests/data/test_preserved.py::test_stored_data_matches_baseline` | active |
| T-DATA-001-REG-002 | F-DATA-001 | 상태 | `tests/data/test_preserved.py::test_stored_data_matches_baseline` | active |
| T-DATA-002-FUNC-001 | F-DATA-002 | 정상 | `tests/data/test_preserved.py::test_image_counts_by_collection` | active |
| T-DATA-002-FUNC-002 | F-DATA-002 | 누락 | `tests/data/test_preserved.py::test_differences_from_baseline_are_reported` | active |
| T-DATA-002-REG-001 | F-DATA-002 | 정상 | `tests/data/test_preserved.py::test_stored_data_matches_baseline` | active |
| T-DATA-002-REG-002 | F-DATA-002 | 상태 | `tests/data/test_preserved.py::test_stored_data_matches_baseline` | active |
| T-FORM-001-FUNC-001 | F-FORM-001 | 정상 | `tests/form/test_contact.py::test_contact_screen_shows_the_form` | active |
| T-FORM-001-FUNC-002 | F-FORM-001 | 비정상 | `tests/form/test_contact.py::test_contact_screen_shows_the_form` | active |
| T-FORM-002-FUNC-001 | F-FORM-002 | 정상 | `tests/form/test_contact.py::test_valid_contact_shows_thanks` | active |
| T-FORM-002-FUNC-002 | F-FORM-002 | 경계 | `tests/form/test_contact.py::test_valid_contact_shows_thanks` | active |
| T-FORM-002-FUNC-003 | F-FORM-002 | 정상 | `tests/form/test_contact.py::test_valid_contact_shows_thanks` | active |
| T-FORM-002-FUNC-004 | F-FORM-002 | 정상 | `tests/form/test_contact.py::test_valid_contact_shows_thanks` | active |
| T-FORM-002-FUNC-005 | F-FORM-002 | 경계 | `tests/form/test_contact.py::test_valid_contact_shows_thanks` | active |
| T-LOC-002-FUNC-001 | F-LOC-002 | 정상 | `tests/loc/test_hours.py::test_location_shows_opening_hours` | active |
| T-LOC-002-FUNC-002 | F-LOC-002 | 정상 | `tests/loc/test_hours.py::test_location_shows_opening_hours` | active |
| T-LOC-002-FUNC-003 | F-LOC-002 | 정상 | `tests/loc/test_hours.py::test_location_shows_opening_hours` | active |
| T-LOC-002-FUNC-004 | F-LOC-002 | 정상 | `tests/loc/test_hours.py::test_location_shows_opening_hours` | active |
| T-LOC-002-FUNC-005 | F-LOC-002 | 정상 | `tests/loc/test_hours.py::test_location_shows_opening_hours` | active |
| T-LOC-002-FUNC-006 | F-LOC-002 | 경계 | `tests/loc/test_hours.py::test_location_shows_opening_hours` | active |
| T-LOC-002-FUNC-007 | F-LOC-002 | 누락 | `tests/loc/test_hours.py::test_location_shows_opening_hours` | active |
| T-LOC-003-FUNC-001 | F-LOC-003 | 직전 | `tests/loc/test_open_state.py::test_location_says_open_or_closed` | active |
| T-LOC-003-FUNC-002 | F-LOC-003 | 경계 | `tests/loc/test_open_state.py::test_location_says_open_or_closed` | active |
| T-LOC-003-FUNC-003 | F-LOC-003 | 정상 | `tests/loc/test_open_state.py::test_location_says_open_or_closed` | active |
| T-LOC-003-FUNC-004 | F-LOC-003 | 경계 | `tests/loc/test_open_state.py::test_location_says_open_or_closed` | active |
| T-LOC-003-FUNC-005 | F-LOC-003 | 직후 | `tests/loc/test_open_state.py::test_location_says_open_or_closed` | active |
| T-LOC-003-FUNC-006 | F-LOC-003 | 상태 | `tests/loc/test_open_state.py::test_location_says_open_or_closed` | active |
| T-LOC-003-FUNC-007 | F-LOC-003 | 직전 | `tests/loc/test_open_state.py::test_location_says_open_or_closed` | active |
| T-LOC-003-FUNC-008 | F-LOC-003 | 경계 | `tests/loc/test_open_state.py::test_location_says_open_or_closed` | active |
| T-LOC-003-FUNC-009 | F-LOC-003 | 누락 | `tests/loc/test_open_state.py::test_location_says_open_or_closed` | active |
| T-NAV-001-FUNC-001 | F-NAV-001 | 정상 | `tests/nav/test_menu.py::test_menu_shows_sections_in_order` | active |
| T-NAV-001-FUNC-002 | F-NAV-001 | 정상 | `tests/nav/test_menu.py::test_menu_shows_sections_in_order` | active |
| T-NAV-001-FUNC-003 | F-NAV-001 | 정상 | `tests/nav/test_menu.py::test_menu_shows_sections_in_order` | active |
| T-NAV-001-FUNC-004 | F-NAV-001 | 정상 | `tests/nav/test_menu.py::test_menu_shows_sections_in_order` | active |
| T-NAV-001-FUNC-005 | F-NAV-001 | 상태 | `tests/nav/test_menu.py::test_menu_shows_sections_in_order` | active |
| T-NAV-001-FUNC-006 | F-NAV-001 | 상태 | `tests/nav/test_menu.py::test_menu_shows_sections_in_order` | active |
| T-NAV-001-FUNC-007 | F-NAV-001 | 정상 | `tests/nav/test_menu.py::test_logo_links_home` | active |
| T-NAV-001-FUNC-008 | F-NAV-001 | 상태 | `tests/nav/test_menu.py::test_menu_shows_sections_in_order` | active |
| T-NAV-002-FUNC-001 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-002 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-003 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-004 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-005 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-006 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-007 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-008 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-009 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-010 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_screen_opens_with_its_heading` | active |
| T-NAV-002-FUNC-011 | F-NAV-002 | 비정상 | `tests/nav/test_reach.py::test_unknown_path_is_not_found` | active |
| T-NAV-002-FUNC-012 | F-NAV-002 | 비정상 | `tests/nav/test_reach.py::test_unknown_path_is_not_found` | active |
| T-NAV-002-FUNC-013 | F-NAV-002 | 비정상 | `tests/nav/test_reach.py::test_unknown_path_is_not_found` | active |
| T-NAV-002-FUNC-014 | F-NAV-002 | 비정상 | `tests/nav/test_reach.py::test_unknown_path_is_not_found` | active |
| T-NAV-002-REG-001 | F-NAV-002 | 정상 | `tests/nav/test_reach.py::test_every_screen_is_reachable_from_home` | active |
| T-NAV-003-FUNC-001 | F-NAV-003 | 정상 | `tests/nav/test_toggle.py::test_toggle_button_points_at_menu` | active |
| T-SEARCH-002-FUNC-001 | F-SEARCH-002 | 정상 | `tests/search/test_results.py::test_search_finds_matching_pages` | active |
| T-SEARCH-002-FUNC-002 | F-SEARCH-002 | 정상 | `tests/search/test_results.py::test_search_finds_matching_pages` | active |
| T-SEARCH-002-FUNC-003 | F-SEARCH-002 | 정상 | `tests/search/test_results.py::test_search_finds_matching_pages` | active |
| T-SEARCH-002-FUNC-004 | F-SEARCH-002 | 정상 | `tests/search/test_results.py::test_search_finds_matching_pages` | active |
| T-SEARCH-002-FUNC-005 | F-SEARCH-002 | 정상 | `tests/search/test_results.py::test_search_finds_matching_pages` | active |
| T-SEARCH-002-FUNC-006 | F-SEARCH-002 | 정상 | `tests/search/test_results.py::test_search_finds_matching_pages` | active |
| T-SEARCH-002-FUNC-007 | F-SEARCH-002 | 정상 | `tests/search/test_results.py::test_search_finds_matching_pages` | active |
| T-SEARCH-002-FUNC-008 | F-SEARCH-002 | 정상 | `tests/search/test_results.py::test_search_finds_matching_pages` | active |
| T-SEARCH-002-FUNC-009 | F-SEARCH-002, F-SEARCH-003 | 정상 | `tests/search/test_results.py::test_search_finds_matching_pages` | active |
| T-SEARCH-002-FUNC-010 | F-SEARCH-002 | 상태 | `tests/search/test_results.py::test_unpublished_page_is_not_in_results` | active |
| T-SEARCH-003-FUNC-001 | F-SEARCH-003 | 비정상 | `tests/search/test_results.py::test_terms_outside_the_index_find_nothing` | active |
| T-SEARCH-003-FUNC-002 | F-SEARCH-003 | 비정상 | `tests/search/test_results.py::test_terms_outside_the_index_find_nothing` | active |
| T-SEARCH-003-FUNC-003 | F-SEARCH-003 | 비정상 | `tests/search/test_results.py::test_terms_outside_the_index_find_nothing` | active |
| T-SEARCH-003-FUNC-004 | F-SEARCH-003 | 경계 | `tests/search/test_results.py::test_terms_outside_the_index_find_nothing` | active |
| T-SEARCH-003-FUNC-005 | F-SEARCH-003 | 경계 | `tests/search/test_results.py::test_terms_outside_the_index_find_nothing` | active |
| T-SEARCH-003-FUNC-006 | F-SEARCH-003 | 비정상 | `tests/search/test_results.py::test_other_page_types_are_not_searched` | active |
| T-SEARCH-003-FUNC-007 | F-SEARCH-003 | 비정상 | `tests/search/test_results.py::test_other_page_types_are_not_searched` | active |

## 5. 파일 규칙

기능에 매핑하지 않고 규칙으로 다루는 경로다. 위에서부터 먼저 맞는 규칙이 쓰인다.

| 경로 | 바뀌면 | 이유 |
|---|---|---|
| `tests/**/test_*.py` | 그 파일의 테스트만 | 테스트 파일이 바뀌면 그 파일의 테스트를 돌린다 |
| `tests/**` | 전체 실행 | 공통 Fixture · Factory · 검증 도우미 · 기준값은 모든 테스트에 걸린다 |
| `pytest.ini` | 전체 실행 | 테스트 실행 설정이다 |
| `bakerydemo/settings/**` | 전체 실행 | 설정은 모든 기능에 걸린다 |
| `bakerydemo/urls.py` | 전체 실행 | URL 구성은 모든 화면에 걸린다 |
| `bakerydemo/**/migrations/**` | 전체 실행 | DB 구조가 바뀌면 모든 기능에 걸린다 |
| `bakerydemo/**/__init__.py` | 전체 실행 | 패키지 초기화는 범위를 좁힐 수 없다 |
| `requirements/**` | 전체 실행 | 패키지 판이 바뀌면 모든 기능에 걸린다 |
| `requirements.txt` | 전체 실행 | 패키지 판이 바뀌면 모든 기능에 걸린다 |
| `runtime.txt` | 전체 실행 | Python 판이 바뀌면 모든 기능에 걸린다 |
| `bakerydemo/wsgi.py` | 테스트 없음(검증 수단 없음) | 테스트는 WSGI 진입점을 거치지 않는다 |
| `manage.py` | 테스트 없음(검증 수단 없음) | 테스트는 manage.py 를 거치지 않는다 |
| `Dockerfile` | 테스트 없음(검증 수단 없음) | 이 PC에 Docker 가 없어 배포 경로를 검증할 수 없다 |
| `docker-compose.yml` | 테스트 없음(검증 수단 없음) | 이 PC에 Docker 가 없어 배포 경로를 검증할 수 없다 |
| `docker-entrypoint.sh` | 테스트 없음(검증 수단 없음) | 이 PC에 Docker 가 없어 배포 경로를 검증할 수 없다 |
| `.dockerignore` | 테스트 없음(검증 수단 없음) | 이 PC에 Docker 가 없어 배포 경로를 검증할 수 없다 |
| `.gitpod*` | 테스트 없음(검증 수단 없음) | 외부 개발 환경 설정이다 |
| `.travis.yml` | 테스트 없음(검증 수단 없음) | 외부 CI 설정이다 |
| `Procfile` | 테스트 없음(검증 수단 없음) | 외부 배포 설정이다 |
| `app.json` | 테스트 없음(검증 수단 없음) | 외부 배포 설정이다 |
| `stellar.yaml` | 테스트 없음(검증 수단 없음) | 외부 도구 설정이다 |
| `Vagrantfile` | 테스트 없음(검증 수단 없음) | 가상 머신 설정이다 |
| `vagrant/**` | 테스트 없음(검증 수단 없음) | 가상 머신 설정이다 |
| `bakerydemo/templates/search/search_box.html` | 테스트 없음 | 어디서도 쓰이지 않는 템플릿이다(체크리스트 ⚠16) |
| `bakerydemo/templates/tags/sidebar_menu.html` | 테스트 없음 | 어디서도 쓰이지 않는 템플릿이다(체크리스트 ⚠16) |
| `bakerydemo/templates/tags/table_of_contents_menu.html` | 테스트 없음 | 어디서도 쓰이지 않는 템플릿이다(체크리스트 ⚠16) |
| `bakerydemo/base/templatetags/navigation_tags.py::has_children` | 테스트 없음 | 쓰이지 않는 템플릿에서만 부르는 함수다 |
| `bakerydemo/base/templatetags/navigation_tags.py::is_active` | 테스트 없음 | 쓰이지 않는 템플릿에서만 부르는 함수다 |
| `bakerydemo/media/**` | 테스트 없음 | 업로드 폴더의 자리 표시 파일이다 |
| `setup.cfg` | 테스트 없음 | flake8 설정뿐이다(테스트 설정을 여기에 두면 이 규칙을 all 로 바꾼다) |
| `notes/**` | 테스트 없음 | 문서 |
| `specs/**` | 테스트 없음 | 명세 · 매핑 문서(바뀌면 trace.py check 로 검증한다) |
| `tools/**` | 테스트 없음 | 하네스 도구(앱 동작을 바꾸지 않는다) |
| `.claude/**` | 테스트 없음 | 에이전트 설정 · 스킬 |
| `*.md` | 테스트 없음 | 문서 |
| `LICENSE` | 테스트 없음 | 문서 |
| `.gitignore` | 테스트 없음 | git 설정 |
| `.gitattributes` | 테스트 없음 | git 설정 |

## 6. 누락

| 항목 | 수 | 내용 |
|---|---|---|
| 테스트 없는 기능 | 67 | ADMIN 001 · 002 · 003 · 004 · 005 · 006 · 007 · 008 · 009 / API 003 · 004 · 005 · 006 · 007 · 008 · 009 / AUTH 001 · 002 · 003 · 004 · 005 · 006 · 007 · 008 · 009 · 010 · 011 · 012 · 013 · 014 / BLOG 004 · 005 / BREAD 003 / DATA 003 · 004 / FORM 003 · 004 · 005 / LOC 001 · 004 · 005 / NAV 004 · 005 · 006 · 007 / PAGE 001 · 002 · 003 · 004 · 005 · 006 / SEARCH 001 · 004 · 005 · 006 · 007 / SITE 001 · 002 · 003 · 004 · 005 · 006 · 007 · 008 · 009 · 010 · 011 |
| 기능에 걸리지 않은 소스 | 0 | — |
