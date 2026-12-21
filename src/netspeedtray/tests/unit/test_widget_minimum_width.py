"""Tests for the optional widget minimum width setting."""

from netspeedtray.views.widget.layout import WidgetLayoutManager
from netspeedtray.utils.components import Win11Slider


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



def test_slider_drag_snaps_to_nearest_ten_pixels(qt_owned):
    slider = qt_owned(Win11Slider(min_value=0, max_value=600, value=0, editable=True, suffix=" px"))
    slider.setSingleStep(10)
    slider.setDragSnapStep(10)

    # sliderMoved is the user-interaction signal; setValue alone stays exact.
    slider.slider.setValue(174)
    slider.slider.sliderMoved.emit(174)

    assert slider.value() == 170


def test_slider_manual_entry_keeps_exact_pixel_value(qt_owned):
    slider = qt_owned(Win11Slider(min_value=0, max_value=600, value=0, editable=True, suffix=" px"))
    slider.setSingleStep(10)
    slider.setDragSnapStep(10)

    slider._value_input.setText("175 px")
    slider._on_input_editing_finished()

    assert slider.value() == 175


def test_slider_snap_rounds_half_steps_up_and_clamps_boundaries():
    snap = Win11Slider._snap_value_to_step

    assert snap(4, 0, 600, 10) == 0
    assert snap(5, 0, 600, 10) == 10
    assert snap(174, 0, 600, 10) == 170
    assert snap(175, 0, 600, 10) == 180
    assert snap(599, 0, 600, 10) == 600
    assert snap(700, 0, 600, 10) == 600

def test_split_graph_panels_share_extra_minimum_widget_width():
    expand = WidgetLayoutManager._expand_split_graph_panel_width

    assert expand(90, 120) == 150
    # Round up half a pixel so the graph reaches the widget's far edge.
    assert expand(90, 121) == 151


def test_split_graph_panel_width_is_unchanged_without_extra_width():
    expand = WidgetLayoutManager._expand_split_graph_panel_width

    assert expand(90, 0) == 90
    assert expand(90, -20) == 90

def test_single_side_by_side_graph_uses_all_extra_minimum_widget_width():
    expand = WidgetLayoutManager._expand_single_graph_width

    assert expand(90, 120) == 210
    assert expand(90, 0) == 90
    assert expand(90, -20) == 90
