"""사례(Case)와 cases() — Parameterized 테스트의 유일한 입구.

기준: specs/TEST_STANDARDS.md 6절. tools/trace.py 가 테스트 파일을 실행하지 않고 읽으므로
tid · kind · also · retired 는 문자열 상수로 적는다.
"""
from dataclasses import dataclass
from typing import Any, Callable, Optional, Sequence

import pytest

KINDS = ("정상", "경계", "직전", "직후", "비정상", "누락", "권한", "상태")


@dataclass(frozen=True)
class Case:
    tid: str                                  # T-{DOMAIN}-{NNN}-{TYPE}-{NNN}
    kind: str                                 # KINDS 가운데 하나
    input: Any = None                         # URL · 쿼리 문자열 · POST 본문 · (요일, 시각)
    expect: Any = None                        # 상태 코드 · 보이는 글 · JSON 값 · 증가량 · 기준값의 열쇠
    why: str = ""                             # 이 사례를 고른 이유 한 줄
    setup: Optional[Callable[..., Any]] = None  # 사전 데이터 — Factory · 상태 도우미를 부르는 함수
    also: Sequence[str] = ()                  # 주 기능 외에 함께 검증하는 기능 ID
    retired: bool = False                     # 없어진 사례. 줄은 남기고 수집만 하지 않는다

    def arrange(self, *args):
        """사전 데이터를 만든다. setup 이 없으면 아무 일도 하지 않는다."""
        if self.setup is not None:
            return self.setup(*args)
        return None


def cases(rows):
    """사례 목록을 parametrize 로 바꾼다. 사례의 tid 가 pytest 의 사례 ID가 된다."""
    for row in rows:
        if row.kind not in KINDS:
            raise ValueError("%s: kind %r 는 승인된 값이 아니다" % (row.tid, row.kind))
        if not row.why:
            raise ValueError("%s: why(선정 근거)가 비어 있다" % row.tid)
    return pytest.mark.parametrize("case", [pytest.param(row, id=row.tid) for row in rows if not row.retired])
