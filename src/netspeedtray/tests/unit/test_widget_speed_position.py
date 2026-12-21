"""Tests for positioning the upload/download readout within its graph slot."""

from netspeedtray.utils.widget_renderer import WidgetRenderer


def test_speed_text_position_left_keeps_the_readout_at_the_slot_start():
    start = WidgetRenderer._speed_text_start(10, 300, 100, 8, "left")
    assert start == 18


def test_speed_text_position_right_anchors_the_readout_to_the_slot_end():
    start = WidgetRenderer._speed_text_start(10, 300, 100, 8, "right")
    assert start == 202


def test_speed_text_position_does_not_push_text_outside_a_narrow_slot():
    start = WidgetRenderer._speed_text_start(10, 80, 100, 8, "right")
    assert start == 18


def test_speed_text_position_unknown_value_falls_back_to_left():
    start = WidgetRenderer._speed_text_start(10, 300, 100, 8, "unexpected")
    assert start == 18
