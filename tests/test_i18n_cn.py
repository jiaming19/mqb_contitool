"""Chinese (`-l cn`) language selection on the 2.3.0 candidate line."""

from __future__ import annotations

import sys

import pytest

from contitool.cli.main import build_arg_parser
from contitool.i18n import get_lang, normalize_lang_code, set_lang, tr, windows_release_defaults_to_chinese


@pytest.fixture(autouse=True)
def _restore_lang():
    previous = get_lang()
    yield
    set_lang(previous)


def test_normalize_chinese_codes() -> None:
    assert normalize_lang_code("cn") == "cn"
    assert normalize_lang_code("zh-CN") == "cn"
    assert normalize_lang_code("中文") == "cn"
    assert normalize_lang_code("de") is None


def test_catalog_translates_gateway_and_new_modules() -> None:
    set_lang("cn")
    assert tr("Файл", "File") == "文件"
    assert tr("Настройки", "Settings") == "设置"
    assert "仪表" in tr("x", "Kombi / FPK_E Instrument Cluster (17)")
    assert "网关" in tr("x", "J533 Gateway (19)")
    assert tr("Язык: ru / en / cn", "Language: ru / en / cn") == "语言：ru / en / cn"
    set_lang("en")
    assert tr("Файл", "File") == "File"
    set_lang("ru")
    assert tr("Файл", "File") == "Файл"


def test_cli_accepts_chinese() -> None:
    parser = build_arg_parser()
    assert parser.parse_args(["-l", "cn", "banks"]).lang == "cn"
    assert parser.parse_args(["--lang", "zh", "banks"]).lang == "cn"
    with pytest.raises(SystemExit):
        parser.parse_args(["-l", "de", "banks"])


def test_windows_release_defaults_to_chinese(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    assert windows_release_defaults_to_chinese()
    monkeypatch.setattr(sys, "platform", "darwin")
    assert not windows_release_defaults_to_chinese()
