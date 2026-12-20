"""Tests for the optional widget minimum width setting."""

from netspeedtray.views.widget.layout import WidgetLayoutManager


def test_zero_keeps_automatic_content_width():
    assert WidgetLayoutManager._apply_minimum_width(84, 0, True) == 84


def test_horizontal_taskbar_uses_requested_minimum_width():
    assert WidgetLayoutManager._apply_minimum_width(84, 180, True) == 180


def test_content_width_wins_when_already_wider_than_minimum():
    assert WidgetLayoutManager._apply_minimum_width(220, 180, True) == 220


def test_vertical_taskbar_ignores_requested_minimum_width():
    # A side taskbar's thickness determines the widget width.
    assert WidgetLayoutManager._apply_minimum_width(48, 240, False) == 48


def test_invalid_or_out_of_range_values_are_safe():
    assert WidgetLayoutManager._apply_minimum_width(84, -20, True) == 84
    assert WidgetLayoutManager._apply_minimum_width(84, 900, True) == 600
    assert WidgetLayoutManager._apply_minimum_width(84, "180", True) == 84
    assert WidgetLayoutManager._apply_minimum_width(84, True, True) == 84
