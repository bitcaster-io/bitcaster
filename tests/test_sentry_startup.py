from typing import TYPE_CHECKING

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from unittest import mock

from django.apps import apps

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper

SRC = Path(__file__).parent.parent / "src"
DSN = "https://key@sentry.invalid/1"

PROBE = """
import json
import django
django.setup()
import sentry_sdk
client = sentry_sdk.get_client()
print(json.dumps({
    "active": client.is_active(),
    "dsn": client.options["dsn"],
    "environment": client.options["environment"],
}))
"""


@pytest.mark.parametrize("settings_module", ["bitcaster.config.settings", "custom_settings"])
def test_sentry_is_active_after_setup(tmp_path: Path, settings_module: str) -> None:
    """Run in a subprocess: the settings module can only be loaded once per process."""
    (tmp_path / "custom_settings.py").write_text("from bitcaster.config.settings import *\n")
    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": settings_module,
        "PYTHONPATH": os.pathsep.join([str(tmp_path), str(SRC)]),
        "SENTRY_DSN": DSN,
        "SENTRY_ENVIRONMENT": "staging",
    }
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-c", PROBE], env=env, check=False, capture_output=True, text=True, timeout=120
    )
    assert result.returncode == 0, result.stderr

    status = json.loads(result.stdout.splitlines()[-1])
    assert status["active"]
    assert status["dsn"] == DSN
    assert status["environment"] == "staging"


@pytest.mark.parametrize(("dsn", "expected"), [(DSN, 1), ("", 0)])
def test_ready_initialises_sentry_only_with_dsn(settings: "SettingsWrapper", dsn: str, expected: int) -> None:
    settings.SENTRY_DSN = dsn
    with mock.patch("bitcaster.utils.sentry.sentry_sdk.init") as init:
        apps.get_app_config("bitcaster").ready()
    assert init.call_count == expected
