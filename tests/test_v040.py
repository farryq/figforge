from figforge import PRESETS, __version__, get_preset


def test_v040_presets_available() -> None:
    assert __version__ == "0.4.0"
    assert len(PRESETS) >= 12
    for name in ("iclr", "pnas", "lancet"):
        p = get_preset(name)
        assert p.id == name
        assert p.dpi == 600
