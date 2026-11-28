from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Literal

import numpy as np
from pydantic import BaseModel

ChartKind = Literal["line", "bar", "box", "scatter"]
ErrorMode = Literal["std", "ci95", "none"]


class DataProfile(BaseModel):
    source_path: str
    row_count: int
    columns: list[str]
    numeric_columns: list[str]
    categorical_columns: list[str]
    x_col: str
    y_col: str
    group_col: str | None = None
    error_col: str | None = None
    recommended_kind: ChartKind
    x_is_numeric: bool


def _try_float(val: Any) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() in {"nan", "null", "none", "na", "n/a"}:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def load_table(path: str | Path) -> list[dict[str, Any]]:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Data file not found: {file_path}")

    suffix = file_path.suffix.lower()
    if suffix in {".jsonl", ".ndjson"}:
        rows: list[dict[str, Any]] = []
        with file_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
        if not rows:
            raise ValueError(f"No rows found in {file_path}")
        return rows

    delimiter = "\t" if suffix == ".tsv" else ","
    with file_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=delimiter)
        rows = [dict(r) for r in reader]
    if not rows:
        raise ValueError(f"No rows found in {file_path}")
    return rows


def _is_numeric_column(rows: list[dict[str, Any]], col: str) -> bool:
    non_empty = 0
    numeric = 0
    for row in rows:
        raw = row.get(col)
        if raw is None or str(raw).strip() == "":
            continue
        non_empty += 1
        if _try_float(raw) is not None:
            numeric += 1
    return non_empty > 0 and (numeric / non_empty) >= 0.9


def profile_data(
    rows: list[dict[str, Any]],
    source_path: str,
    *,
    x: str | None = None,
    y: str | None = None,
    group: str | None = None,
    error: str | None = None,
    kind: ChartKind | None = None,
) -> DataProfile:
    columns = list(rows[0].keys())
    numeric_cols = [c for c in columns if _is_numeric_column(rows, c)]
    cat_cols = [c for c in columns if c not in numeric_cols]

    # Detect explicit error column
    error_col = error
    if error_col is None:
        for c in numeric_cols:
            low = c.lower()
            if any(tok in low for tok in ("std", "stderr", "sem", "err", "ci", "sd")):
                error_col = c
                break

    # Detect group column
    group_col = group
    if group_col is None:
        for c in cat_cols:
            low = c.lower()
            if any(tok in low for tok in ("model", "method", "group", "variant", "algo", "condition", "series")):
                group_col = c
                break

    # Detect x column
    x_col = x
    if x_col is None:
        for c in columns:
            if c in {group_col, error_col}:
                continue
            low = c.lower()
            if any(tok in low for tok in ("epoch", "step", "iter", "time", "year", "size", "param", "dataset", "task", "benchmark", "x")):
                x_col = c
                break
        if x_col is None:
            candidates = [c for c in columns if c not in {group_col, error_col}]
            x_col = candidates[0] if candidates else columns[0]

    # If group_col still none and there is another categorical col different from x_col
    if group_col is None:
        for c in cat_cols:
            if c != x_col:
                unique_vals = {str(r.get(c, "")) for r in rows}
                if 2 <= len(unique_vals) <= 8:
                    group_col = c
                    break

    # Detect y column
    y_col = y
    if y_col is None:
        y_candidates = [c for c in numeric_cols if c not in {x_col, group_col, error_col}]
        if not y_candidates:
            y_candidates = [c for c in numeric_cols if c != error_col]
        if not y_candidates:
            raise ValueError(f"Could not find a numeric Y column in {columns}")
        y_col = y_candidates[0]

    for label, col in [("x", x_col), ("y", y_col), ("group", group_col), ("error", error_col)]:
        if col is not None and col not in columns:
            raise ValueError(f"Column '{col}' for --{label} not found. Available: {columns}")

    x_is_numeric = x_col in numeric_cols

    if kind is not None:
        recommended: ChartKind = kind
    elif x_is_numeric:
        recommended = "line"
    else:
        # Check if multiple observations per category -> box or bar
        recommended = "bar"

    return DataProfile(
        source_path=source_path,
        row_count=len(rows),
        columns=columns,
        numeric_columns=numeric_cols,
        categorical_columns=cat_cols,
        x_col=x_col,
        y_col=y_col,
        group_col=group_col,
        error_col=error_col,
        recommended_kind=recommended,
        x_is_numeric=x_is_numeric,
    )


def aggregate_series(
    rows: list[dict[str, Any]],
    profile: DataProfile,
    error_mode: ErrorMode = "std",
) -> dict[str, tuple[list[Any], np.ndarray, np.ndarray]]:
    """Group rows by group_col and x_col, returning (xs, means, errs) per series."""
    grouped: dict[str, dict[Any, tuple[list[float], list[float]]]] = {}

    for row in rows:
        g_key = str(row.get(profile.group_col, "Series")) if profile.group_col else "Series"
        raw_x = row.get(profile.x_col)
        y_val = _try_float(row.get(profile.y_col))
        if raw_x is None or y_val is None:
            continue
        x_val: Any = _try_float(raw_x) if profile.x_is_numeric else str(raw_x).strip()
        if x_val is None:
            continue

        grouped.setdefault(g_key, {}).setdefault(x_val, ([], []))
        grouped[g_key][x_val][0].append(y_val)
        if profile.error_col:
            e_val = _try_float(row.get(profile.error_col))
            if e_val is not None:
                grouped[g_key][x_val][1].append(e_val)

    result: dict[str, tuple[list[Any], np.ndarray, np.ndarray]] = {}
    for g_key, x_map in grouped.items():
        xs = sorted(x_map.keys()) if profile.x_is_numeric else list(x_map.keys())
        means: list[float] = []
        errs: list[float] = []
        for x_val in xs:
            ys, explicit_errs = x_map[x_val]
            arr = np.asarray(ys, dtype=float)
            means.append(float(np.mean(arr)))
            if error_mode == "none":
                errs.append(0.0)
            elif explicit_errs:
                errs.append(float(np.mean(explicit_errs)))
            elif len(arr) > 1:
                sd = float(np.std(arr, ddof=1))
                if error_mode == "ci95":
                    errs.append(1.96 * sd / float(np.sqrt(len(arr))))
                else:
                    errs.append(sd)
            else:
                errs.append(0.0)
        result[g_key] = (xs, np.asarray(means), np.asarray(errs))

    return result
