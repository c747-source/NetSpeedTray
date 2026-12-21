"""Tests for positioning the network readout beside or over the mini graph."""

from types import SimpleNamespace

from netspeedtray.utils.widget_paint import WidgetMetrics, _network_beside_geometry


class _Renderer:
    def network_panel_width(self, _upload, _download, _config):
        # Includes the normal horizontal text margins, just as the real renderer does.
        return 106

    def identity_reserve(self, _band, _ssid):
        return 0


def _config(position="left", layout="beside", *, graph=True, split=False, high_contrast=False):
    return SimpleNamespace(
        widget_speed_layout=layout,
        widget_speed_position=position,
        graph_enabled=graph,
        graph_split_directions=split,
        high_contrast=high_contrast,
    )


def _metrics():
    return WidgetMetrics(upload_mbps=1.0, download_mbps=8.0)


def test_beside_layout_puts_readout_left_and_graph_right_by_default():
    geometry = _network_beside_geometry(_Renderer(), _config("left"), _metrics(), 234, "horizontal")
    assert geometry == (0, 106, 114, 120)


def test_beside_layout_puts_graph_left_and_readout_right_when_selected():
    geometry = _network_beside_geometry(_Renderer(), _config("right"), _metrics(), 234, "horizontal")
    assert geometry == (128, 106, 0, 120)


def test_minimum_widget_width_expands_the_graph_not_the_readout():
    geometry = _network_beside_geometry(_Renderer(), _config("left"), _metrics(), 284, "horizontal")
    assert geometry == (0, 106, 114, 170)


def test_auto_position_uses_the_reference_readout_side():
    geometry = _network_beside_geometry(_Renderer(), _config("auto"), _metrics(), 234, "horizontal")
    assert geometry == (0, 106, 114, 120)


def test_overlay_mode_keeps_the_existing_full_graph_layout():
    assert _network_beside_geometry(
        _Renderer(), _config(layout="overlay"), _metrics(), 234, "horizontal"
    ) is None


def test_separate_direction_graphs_keep_their_own_readouts():
    assert _network_beside_geometry(
        _Renderer(), _config(split=True), _metrics(), 234, "horizontal"
    ) is None


def test_vertical_taskbars_keep_the_existing_compact_layout():
    assert _network_beside_geometry(
        _Renderer(), _config(), _metrics(), 234, "vertical"
    ) is None


def test_layout_falls_back_when_there_is_not_enough_room_for_a_graph():
    assert _network_beside_geometry(
        _Renderer(), _config(), _metrics(), 112, "horizontal"
    ) is None
