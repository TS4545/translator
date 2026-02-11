from listener import compute_levels, render_meter


def test_compute_levels_empty_bytes() -> None:
    levels = compute_levels(b"")
    assert levels.rms == 0.0
    assert levels.peak == 0.0


def test_render_meter_has_expected_width() -> None:
    meter = render_meter(0.5, width=20)
    assert len(meter) == 20
