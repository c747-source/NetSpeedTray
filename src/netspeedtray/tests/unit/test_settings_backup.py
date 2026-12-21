import json

import pytest

from netspeedtray import constants
from netspeedtray.utils.config import ConfigManager
from netspeedtray.utils import settings_backup as backup


def _manager(tmp_path):
    return ConfigManager(tmp_path / "NetSpeedTray_Config.json")


def test_export_contains_user_settings_widget_position_and_encrypted_lhm_blob():
    config = constants.config.defaults.DEFAULT_CONFIG.copy()
    config.update({
        "widget_min_width": 375,
        "widget_speed_position": "left",
        "graph_upload_color_dark": "#123456",
        "position_x": 1440,
        "position_y": 80,
        "tray_offset_x": 245,
        "tray_offset_y": -12,
        "lhm_username": "monitor-user",
        "lhm_password_protected": "opaque-dpapi-ciphertext",
        "paused": True,
        "last_update_check": "2026-01-01",
        "settings_window_pos": {"x": 10, "y": 20},
    })

    payload = backup.build_settings_backup(config)
    settings = payload["settings"]

    assert payload["format"] == backup.BACKUP_FORMAT
    assert payload["format_version"] == backup.BACKUP_FORMAT_VERSION
    assert set(settings) == (
        set(constants.config.defaults.VALIDATION_SCHEMA) - backup.SETTINGS_BACKUP_EXCLUDED_KEYS
    )
    assert settings["widget_min_width"] == 375
    assert settings["widget_speed_position"] == "left"
    assert settings["graph_upload_color_dark"] == "#123456"
    assert settings["position_x"] == 1440
    assert settings["position_y"] == 80
    assert settings["tray_offset_x"] == 245
    assert settings["tray_offset_y"] == -12
    # The backup carries only the already-DPAPI-protected value, never a plaintext password.
    assert settings["lhm_password_protected"] == "opaque-dpapi-ciphertext"
    assert "paused" not in settings
    assert "last_update_check" not in settings
    assert "settings_window_pos" not in settings
    assert "config_version" not in settings


def test_write_and_read_settings_backup_round_trip_atomically(tmp_path):
    config = constants.config.defaults.DEFAULT_CONFIG.copy()
    config["widget_min_width"] = 240
    destination = tmp_path / "NetSpeedTray_Settings.json"

    written = backup.write_settings_backup(destination, config)

    assert written == destination
    payload = backup.read_settings_backup(destination)
    assert payload["settings"]["widget_min_width"] == 240
    assert json.loads(destination.read_text(encoding="utf-8"))["format"] == backup.BACKUP_FORMAT


def test_export_refuses_to_overwrite_the_live_config_file(tmp_path):
    live = tmp_path / "NetSpeedTray_Config.json"
    live.write_text("do not overwrite", encoding="utf-8")

    with pytest.raises(backup.SettingsBackupError) as exc:
        backup.write_settings_backup(live, constants.config.defaults.DEFAULT_CONFIG, live)

    assert exc.value.code == "live_config"
    assert live.read_text(encoding="utf-8") == "do not overwrite"


def test_restore_merges_settings_and_keeps_current_runtime_state(tmp_path):
    manager = _manager(tmp_path)
    current = constants.config.defaults.DEFAULT_CONFIG.copy()
    current.update({"paused": True, "first_run_tip_shown": True, "position_x": 100})

    payload = backup.build_settings_backup({
        **current,
        "widget_min_width": 320,
        "background_color": "#112233",
        "position_x": 1550,
        "position_y": 90,
        "tray_offset_x": 300,
        "tray_offset_y": 18,
        "lhm_password_protected": "dpapi-blob",
    })
    payload["settings"]["future_setting_from_newer_build"] = "ignored"

    restored, imported_count, ignored_count, adjusted = backup.restore_settings_backup(
        payload, current, manager)

    assert restored["widget_min_width"] == 320
    assert restored["background_color"] == "#112233"
    assert restored["position_x"] == 1550
    assert restored["position_y"] == 90
    assert restored["tray_offset_x"] == 300
    assert restored["tray_offset_y"] == 18
    assert restored["lhm_password_protected"] == "dpapi-blob"
    assert restored["paused"] is True
    assert restored["first_run_tip_shown"] is True
    assert imported_count > 0
    assert ignored_count == 1
    assert adjusted == ()


def test_restore_runs_normal_schema_validation_and_reports_adjusted_keys(tmp_path):
    manager = _manager(tmp_path)
    current = constants.config.defaults.DEFAULT_CONFIG.copy()
    payload = backup.build_settings_backup(current)
    payload["settings"]["widget_min_width"] = 9999

    restored, _imported, _ignored, adjusted = backup.restore_settings_backup(
        payload, current, manager)

    assert restored["widget_min_width"] == constants.config.defaults.DEFAULT_WIDGET_MIN_WIDTH
    assert "widget_min_width" in adjusted


def test_restore_migrates_values_using_the_backup_schema_version(tmp_path):
    manager = _manager(tmp_path)
    current = constants.config.defaults.DEFAULT_CONFIG.copy()
    payload = backup.build_settings_backup(current)
    payload["config_schema_version"] = "1.0"
    payload["settings"]["font_family"] = constants.fonts.LEGACY_DEFAULT_FONT

    restored, _imported, _ignored, adjusted = backup.restore_settings_backup(
        payload, current, manager)

    assert restored["font_family"] == constants.fonts.DEFAULT_FONT
    assert restored["config_version"] == constants.config.defaults.CONFIG_SCHEMA_VERSION
    assert "font_family" in adjusted


def test_restore_rejects_backup_from_a_newer_config_schema(tmp_path):
    manager = _manager(tmp_path)
    payload = backup.build_settings_backup(constants.config.defaults.DEFAULT_CONFIG)
    payload["config_schema_version"] = "999.0"

    with pytest.raises(backup.SettingsBackupError) as exc:
        backup.restore_settings_backup(payload, constants.config.defaults.DEFAULT_CONFIG, manager)

    assert exc.value.code == "newer"


def test_read_rejects_a_non_settings_json_file(tmp_path):
    path = tmp_path / "not-a-backup.json"
    path.write_text('{"font_size": 10}', encoding="utf-8")

    with pytest.raises(backup.SettingsBackupError) as exc:
        backup.read_settings_backup(path)

    assert exc.value.code == "format"
