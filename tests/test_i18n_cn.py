"""Chinese (`-l cn`) language selection."""

from __future__ import annotations

import sys

import pytest

from contitool.cli.main import build_arg_parser
from contitool.core import dtc
from contitool.i18n import apply_startup_lang, get_lang, normalize_lang_code, set_lang, tr


@pytest.fixture(autouse=True)
def _restore_lang():
    previous = get_lang()
    yield
    set_lang(previous)


def test_normalize_chinese_codes() -> None:
    assert normalize_lang_code("cn") == "cn"
    assert normalize_lang_code("CN") == "cn"
    assert normalize_lang_code("zh") == "cn"
    assert normalize_lang_code("zh-CN") == "cn"
    assert normalize_lang_code("zh_cn") == "cn"
    assert normalize_lang_code("中文") == "cn"
    assert normalize_lang_code("de") is None


def test_set_lang_cn_translates_exact_and_template() -> None:
    set_lang("cn")
    assert get_lang() == "cn"
    assert tr("Файл", "File") == "文件"
    assert tr("Открыть блок", "Open an ECU") == "打开控制单元"
    assert tr("Язык: ru / en / cn", "Language: ru / en / cn") == "语言：ru / en / cn"
    assert "1.2" in tr(f"{1.2:.1f} с", f"{1.2:.1f} s")
    assert tr(f"{1.2:.1f} с", f"{1.2:.1f} s") != "1.2 s"

    set_lang("en")
    assert tr("Файл", "File") == "File"
    set_lang("ru")
    assert tr("Файл", "File") == "Файл"


def test_dtc_descriptions_follow_chinese() -> None:
    set_lang("cn")
    display, text = dtc.describe(0x000101)
    assert display.startswith("B200044")
    assert text == "内部故障：RAM"
    assert dtc.status_text(0x09) != "active now, confirmed"
    set_lang("en")
    assert dtc.status_text(0x09) == "active now, confirmed"
    set_lang("ru")
    assert dtc.describe(0x020257) == ("U023500", "Нет связи с блоком 13 — адаптивный круиз-контроль (ACC)")


def test_recent_messages_have_chinese() -> None:
    set_lang("cn")
    assert tr("Чужой VCRN", "Foreign VCRN (rejected FSCs)") == "供体 VCRN（已拒绝的 FSC）"
    assert "3444" in tr("x", "ENGINEERING RSA-FREE FBL (+0x3444 patched)")
    assert tr("x", "ENGINEERING RSA-FREE FBL (+0x342A patched)") == "工程 RSA-FREE FBL（+0x342A 已修补）"
    assert tr("x", "foreign VCRN: 2") == "供体 VCRN：2"
    assert tr("Датасет не поддерживается", "Unsupported Dataset") == "数据集不支持"
    switched = tr(
        "x",
        "D-PDU: could not switch CAN1 reception to 0x6F1 (starting the ISO-TP link failed)",
    )
    assert switched.startswith("D-PDU：")
    assert "6F1" in switched
    assert tr("Настройки", "Settings") == "设置"
    assert tr("x", "stable — Stable releases") == "stable — 稳定版"
    assert "候选版本" in tr("x", "ContiTool 2.3.0-rc1 (Release Candidate) is out — you have 2.2.1.")
    assert "更新通道" in tr("x", "You have the latest ContiTool (2.2.1).\nUpdate channel: stable.")


def test_explicit_cn_argument_overrides_catalog() -> None:
    set_lang("cn")
    assert tr("Файл", "File", "档案") == "档案"


def test_cli_accepts_cn_and_zh() -> None:
    parser = build_arg_parser()
    assert parser.parse_args(["-l", "cn", "banks"]).lang == "cn"
    assert parser.parse_args(["--lang", "zh", "banks"]).lang == "cn"
    assert parser.parse_args(["gui", "-l", "cn"]).lang == "cn"
    with pytest.raises(SystemExit):
        parser.parse_args(["-l", "de", "banks"])


def test_unknown_language_is_rejected() -> None:
    with pytest.raises(ValueError):
        set_lang("de")


def test_windows_release_defaults_to_chinese(monkeypatch: pytest.MonkeyPatch) -> None:
    set_lang("ru")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    apply_startup_lang([])
    assert get_lang() == "cn"


def test_windows_release_keeps_explicit_language(monkeypatch: pytest.MonkeyPatch) -> None:
    set_lang("ru")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    apply_startup_lang(["-l", "en"])
    assert get_lang() == "en"
    apply_startup_lang(["--lang=ru"])
    assert get_lang() == "ru"


def test_source_and_other_releases_do_not_switch_to_chinese(monkeypatch: pytest.MonkeyPatch) -> None:
    set_lang("en")
    monkeypatch.delattr(sys, "frozen", raising=False)
    apply_startup_lang([])
    assert get_lang() == "en"
    set_lang("ru")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "darwin")
    apply_startup_lang([])
    assert get_lang() == "ru"
