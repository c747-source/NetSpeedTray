"""Portable export/import for user-configurable NetSpeedTray settings.

The settings backup intentionally excludes per-session flags and auxiliary-window geometry.
The widget's own position and taskbar offsets ARE included because users explicitly configure
where the widget lives. Usage history is stored separately in the SQLite database and is not
part of this file.

The LibreHardwareMonitor password is stored in the config as a Windows DPAPI ciphertext blob.
We copy that opaque ciphertext only; this module never decrypts or exports a plaintext password.
It can be recovered only by the same Windows account on the same machine.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Tuple


BACKUP_FORMAT = "netspeedtray-settings"
BACKUP_FORMAT_VERSION = 1
MAX_BACKUP_BYTES = 2 * 1024 * 1024

# These are app/session state, not user settings. Keep the widget's actual position and
# tray offsets out of this list: those are useful preferences and are part of the backup.
SETTINGS_BACKUP_EXCLUDED_KEYS = frozenset({
    "config_version",\n    # Device-local lock credentials must never travel in a portable settings backup.\n    "security_password_enabled", "security_password_salt", "security_password_hash",
    "settings_window_pos", "graph_window_pos", "app_activity_window_pos", "monitor_window_pos",
    "first_run_ever", "first_run_v2_seen", "tooltip_hint_shown_count", "temp_onboarding_dismissed",
    "widgets_overlap_nudge_shown", "history_upgrade_notice_shown",
    "monitor_active_tab", "history_period", "history_period_slider_value", "history_period_chosen",
    "paused", "last_update_check", "skipped_version", "update_snooze", "usage_alert_state",
    "pin_hint_shown_count", "side_bar_no_room_notice_shown", "app_overlap_notice_shown",
    "app_overlap_drop_offset", "second_launch_notice_shown", "internet_offer_declines",
    "first_run_tip_shown", "last_seen_version", "first_seen_at", "support_prompt_shown",
    "cpu_sensor_source_last", "gpu_sensor_source_last",
})

# The live widget's position is state for most of the app, but should travel with a settings backup.
WIDGET_POSITION_KEYS = ("position_x", "position_y", "tray_offset_x", "tray_offset_y")


class SettingsBackupError(ValueError):
    """A safe, user-presentable settings-backup failure (no paths or secret values)."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def _exportable_keys() -> set:
    from netspeedtray import constants
    return set(constants.config.defaults.VALIDATION_SCHEMA) - SETTINGS_BACKUP_EXCLUDED_KEYS


def build_settings_backup(config: Mapping[str, Any]) -> Dict[str, Any]:
    """Build a JSON-safe envelope containing every schema-backed user setting."""
    from netspeedtray import constants

    if not isinstance(config, Mapping):
        raise SettingsBackupError("config")

    schema = constants.config.defaults.VALIDATION_SCHEMA
    settings = {
        key: config.get(key, rules["default"])
        for key, rules in schema.items()
        if key not in SETTINGS_BACKUP_EXCLUDED_KEYS
    }
    return {
        "format": BACKUP_FORMAT,
        "format_version": BACKUP_FORMAT_VERSION,
        "config_schema_version": constants.config.defaults.CONFIG_SCHEMA_VERSION,
        "exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "settings": settings,
    }


def write_settings_backup(path: Path, config: Mapping[str, Any],
                          active_config_path: Optional[Path] = None) -> Path:
    """Atomically write a settings backup; never overwrite the live config file by accident."""
    destination = Path(path)
    try:
        if active_config_path is not None and destination.resolve() == Path(active_config_path).resolve():
            raise SettingsBackupError("live_config")
        destination.parent.mkdir(parents=True, exist_ok=True)
        payload = build_settings_backup(config)
        encoded = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", newline="\n", delete=False, dir=str(destination.parent),
                prefix=f".{destination.name}.", suffix=".tmp",
            ) as handle:
                temporary = Path(handle.name)
                handle.write(encoded)
                handle.write("\n")
            os.replace(str(temporary), str(destination))
            temporary = None
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
        return destination
    except SettingsBackupError:
        raise
    except (OSError, TypeError, ValueError, RecursionError) as exc:
        raise SettingsBackupError("write") from exc


def read_settings_backup(path: Path) -> Dict[str, Any]:
    """Read and structurally validate a backup without applying it."""
    try:
        source = Path(path)
        if source.stat().st_size > MAX_BACKUP_BYTES:
            raise SettingsBackupError("too_large")
        raw = source.read_text(encoding="utf-8-sig")

        def reject_non_json_constant(value: str):
            raise ValueError(f"Invalid JSON constant: {value}")

        payload = json.loads(raw, parse_constant=reject_non_json_constant)
    except SettingsBackupError:
        raise
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError, RecursionError) as exc:
        raise SettingsBackupError("read") from exc

    if not isinstance(payload, dict) or payload.get("format") != BACKUP_FORMAT:
        raise SettingsBackupError("format")
    version = payload.get("format_version")
    if type(version) is not int or version != BACKUP_FORMAT_VERSION:
        raise SettingsBackupError("version")
    if not isinstance(payload.get("config_schema_version"), str):
        raise SettingsBackupError("schema")
    settings = payload.get("settings")
    if not isinstance(settings, dict) or not settings:
        raise SettingsBackupError("settings")
    return payload


def restore_settings_backup(payload: Mapping[str, Any], current_config: Mapping[str, Any],
                            config_manager) -> Tuple[Dict[str, Any], int, int, Tuple[str, ...]]:
    """Merge a backup into the current app state, then run the normal config migration/validation.

    Returns (validated_config, imported_key_count, ignored_key_count, adjusted_keys).
    Unknown keys are ignored so a backup from a newer build cannot inject arbitrary config fields.
    Session state remains from current_config, while exported settings (including widget position)
    are restored.
    """
    from netspeedtray import constants
    from netspeedtray.utils.config import ConfigError

    if not isinstance(payload, Mapping) or payload.get("format") != BACKUP_FORMAT:
        raise SettingsBackupError("format")
    if type(payload.get("format_version")) is not int or payload.get("format_version") != BACKUP_FORMAT_VERSION:
        raise SettingsBackupError("version")
    backup_schema = payload.get("config_schema_version")
    if not isinstance(backup_schema, str):
        raise SettingsBackupError("schema")
    try:
        current_schema = constants.config.defaults.CONFIG_SCHEMA_VERSION
        if config_manager._version_less_than(current_schema, backup_schema):
            raise SettingsBackupError("newer")
    except ConfigError as exc:
        raise SettingsBackupError("schema") from exc

    imported_settings = payload.get("settings")
    if not isinstance(imported_settings, dict) or not imported_settings:
        raise SettingsBackupError("settings")

    allowed = _exportable_keys()
    selected = {key: value for key, value in imported_settings.items() if key in allowed}
    ignored_count = len(imported_settings) - len(selected)
    if not selected:
        raise SettingsBackupError("settings")

    merged = dict(current_config)
    merged.update(selected)
    # Use the source backup's schema version so legacy values are migrated as they were
    # when the backup was created, rather than treating them as current-schema values.
    merged["config_version"] = backup_schema
    try:
        migrated = config_manager._migrate_config(merged)
        validated = config_manager._validate_config(migrated)
    except Exception as exc:
        raise SettingsBackupError("validate") from exc

    adjusted = tuple(sorted(
        key for key, value in selected.items()
        if key not in validated or validated.get(key) != value
    ))
    return validated, len(selected), ignored_count, adjusted
