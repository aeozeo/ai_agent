"""원본 DB · 미디어의 복사본 — 테스트는 복사본으로만 돈다(specs/TEST_STANDARDS.md FX-9).

원본은 읽기만 한다. 복사본의 자리는 tests/settings.py 가 정한다.
"""
import hashlib
import os
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management import call_command


def make_copies():
    """원본 DB 와 미디어를 임시 폴더로 복사하고, 적용 안 된 마이그레이션이 있으면 복사본에 적용한다."""
    shutil.copyfile(settings.ORIGINAL_DB, settings.DATABASES["default"]["NAME"])
    if os.path.isdir(settings.MEDIA_ROOT):
        shutil.rmtree(settings.MEDIA_ROOT)
    shutil.copytree(settings.ORIGINAL_MEDIA_ROOT, settings.MEDIA_ROOT)
    try:
        call_command("migrate", check_unapplied=True, verbosity=0)
    except SystemExit:
        call_command("migrate", interactive=False, verbosity=0)


def remove_copies():
    shutil.rmtree(settings.TEST_ROOT, ignore_errors=True)


def original_fingerprint():
    """원본이 바뀌었는지 볼 지문: DB 파일의 해시와 미디어 파일 수."""
    digest = hashlib.sha256(Path(settings.ORIGINAL_DB).read_bytes()).hexdigest()
    files = sum(len(names) for _, _, names in os.walk(settings.ORIGINAL_MEDIA_ROOT))
    return {"db_sha256": digest, "media_files": files}
