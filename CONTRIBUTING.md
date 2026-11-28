# Contributing to `figforge`

```bash
git clone https://github.com/farryq/figforge.git
cd figforge
pip install -e ".[dev]"
pytest -v
```

New journal presets (`src/figforge/presets.py`) should include exact single/double column millimeter dimensions, font bounds, and unit tests in `tests/test_figforge.py`.
