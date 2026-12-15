"""테스트 전용 설정.

앱 설정(dev)을 그대로 불러오고 DB와 미디어의 자리만 임시 폴더로 바꾼다.
복사는 여기서 하지 않는다 — tests/conftest.py 의 django_db_setup 이 한다.
"""
import os
import tempfile

from bakerydemo.settings.dev import *  # noqa: F401, F403
from bakerydemo.settings.dev import DATABASES as _APP_DATABASES, MEDIA_ROOT as _APP_MEDIA_ROOT

# 지켜야 할 원본. 테스트는 읽기만 한다.
ORIGINAL_DB = _APP_DATABASES["default"]["NAME"]
ORIGINAL_MEDIA_ROOT = _APP_MEDIA_ROOT

# 이번 실행의 복사본이 놓일 자리.
TEST_ROOT = tempfile.mkdtemp(prefix="bakerydemo-test-")
DATABASES = {"default": dict(_APP_DATABASES["default"], NAME=os.path.join(TEST_ROOT, "bakerydemodb"))}
MEDIA_ROOT = os.path.join(TEST_ROOT, "media")
