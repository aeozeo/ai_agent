---
name: build-tests
description: bakerydemo의 기능 테스트를 새로 쓰거나 사례를 늘릴 때 따르는 순서. 테스트 작성, 테스트 추가 · 확장, Fixture · Factory 추가, 기능 ID · 테스트 ID 부여, 기능–소스–테스트 매핑 갱신을 할 때 쓴다.
---

# 테스트 구축

이 저장소에서 테스트를 쓰거나 늘리는 순서다. 기준은 문서에 있고 여기에는 순서만 있다.

| 무엇 | 어디 |
|---|---|
| 큰 원칙(Given–When–Then, 밖에서 보이는 것만 검증), ID 형식 | `AGENTS.md` 2.3절 · 4.2절 |
| 기능과 사례 후보(예시 표) | `specs/FEATURE_CHECKLIST.md` 7절 |
| Fixture · Factory · Parameterized 기준 | `specs/TEST_STANDARDS.md` |
| 매핑의 구조와 갱신 규칙 | `specs/MAPPING.md` |

테스트는 매핑까지 맞춰야 끝난 것이다. 테스트만 쓰고 4~6번을 건너뛰지 않는다.

## 순서

1. **출발점을 확인한다.**
   `.\.venv\Scripts\python.exe tools\trace.py check` — 위반이 있으면 그것부터 고친다. 누락 수를 적어 둔다(끝에 견준다).

2. **대상 기능을 조회한다.**
   `tools\trace.py query --feature F-…` — 그 기능의 직접 · 간접 소스와 이미 있는 테스트가 나온다.
   체크리스트의 그 기능 블록에서 예시 표를 읽는다. 표의 한 줄이 사례 한 행이 된다.
   ⚠ · D 표시가 붙은 기대 결과는 결정 전까지 합격 기준이 아니다 — 그 사례는 쓰지 말고 보고한다.

3. **재사용을 먼저 확인한다**(`TEST_STANDARDS.md` 7절, RU-1~5).
   같은 흐름의 테스트 함수가 있으면 사례 행만 더한다. Fixture · Factory · 검증 도우미도 있는 것을 먼저 쓴다.
   없어서 새로 만들 때는 테스트 파일이 아니라 공통 자리(`tests/conftest.py`, `tests/support/`)에 만든다.

4. **테스트를 쓴다.**
   - 함수에 주 기능을 단다: `@pytest.mark.feature("F-…")`. 여러 기능을 검증하면 전부 적는다.
   - 사례는 `Case("T-…", kind=…, input=…, expect=…, why=…)` 행으로 쓴다. 사례 하나가 다른 기능도 검증하면 `also=["F-…"]`.
   - `tid` · `kind` · `also` · `retired`와 마커의 ID는 **문자열 상수**로 적는다. 도구가 파일을 실행하지 않고 읽는다.
   - 테스트 ID의 끝 번호는 그 (기능, TYPE)에서 쓴 적 없는 다음 번호다. `query --feature`의 `tests`로 확인한다.
   - 사례를 없앨 때는 줄을 지우지 않고 `retired=True`를 붙인다. 번호는 다시 쓰지 않는다.

5. **매핑을 맞춘다**(`MAPPING.md` 6절).
   - 테스트 → 기능은 4번에서 쓴 마커와 `Case`가 원본이다. 따로 적지 않는다.
   - 새 기능을 테스트하는 것이면 먼저 체크리스트 3절 표와 `specs/trace-map.json`에 그 기능이 있어야 한다.
   - 테스트를 쓰다 매핑에 빠진 소스(그 기능이 실제로 거치는 파일 · 클래스 · 함수)를 알게 되면 `trace-map.json`에 더한다.
   - `tools\trace.py build` — `specs/traceability.md`가 다시 만들어진다. 이 파일은 손으로 고치지 않는다.

6. **검증하고 돌린다.**
   - `tools\trace.py check` — 위반 0이어야 한다.
   - `tools\trace.py run` — 바뀐 테스트 파일의 테스트가 선별된다. 공통 코드(`tests/conftest.py`, `tests/support/`)를 고쳤으면 전체가 돈다.
   - 기준 테스트는 **레거시 판에서 통과**해야 한다. 실패하면 기대값을 고치지 말고 멈추고 묻는다.

7. **보고한다**(`AGENTS.md` 2.1절 형식).
   - 더한 테스트 ID와 그 기능, 통과 · 실패 · 건너뜀의 수.
   - 재사용한 것과 새로 만든 것, 새로 만든 이유.
   - `check`의 누락 수가 1번과 견주어 어떻게 달라졌는지, 새로 생긴 누락.
   - 쓰지 못한 사례(⚠ · D 결정 대기, 도구 없음)와 이유.

## 하지 않는 것

- 테스트 파일에서 모델을 직접 만들거나 Django · Wagtail을 import하지 않는다 — Factory와 `tests/support/`를 거친다.
- `skip` · `xfail`로 실패를 숨기지 않는다. 통과시키려고 기대값을 바꾸지 않는다.
- 원본 `bakerydemodb`와 `bakerydemo/media/`에 쓰지 않는다.
- `specs/traceability.md`를 손으로 고치지 않는다.
