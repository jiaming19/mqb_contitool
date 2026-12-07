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


def test_new_messages_are_chinese() -> None:
    set_lang("cn")
    assert tr("x", "Read IDp") == "读取 IDp"
    assert tr("x", "3× copies DIFF") == "3× 副本不一致"
    assert tr("x", "Unsupported Dataset") == "数据集不支持"
    assert tr("x", "CAN Hacker: port closed") == "CAN Hacker：端口已关闭"
    assert "终端电阻" in tr("x", "Enable the adapter's built-in 120 Ω terminator (bench only; OFF in a vehicle)")
    assert tr("x", "09 BCM report saved: report.txt") == "09 BCM 报告已保存：report.txt"
    assert tr("x", "02F9 MAC: ABCD (match) (RAM K_5)") == "02F9 MAC：ABCD（一致）（RAM K_5）"
    assert tr("x", "seed10 PFLASH: AA") == "seed10 PFLASH：AA"
    assert tr("x", "odometer (42000 km)") == "里程（42000 公里）"
    assert tr("x", "12 345 km", "12 345 公里") == "12 345 公里"
    assert "15号电" in tr(
        "x",
        "FD11 delay timer is still active: 2E FD11 03 returned placeholder 00. Wait for the timer to expire with ignition (KL15) ON and retry.",
    )


def test_windows_release_defaults_to_chinese(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    assert windows_release_defaults_to_chinese()
    monkeypatch.setattr(sys, "platform", "darwin")
    assert not windows_release_defaults_to_chinese()
