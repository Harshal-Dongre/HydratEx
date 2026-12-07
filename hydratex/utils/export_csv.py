import ast
from pathlib import Path
import pandas as pd

project_root = Path(__file__).resolve().parent.parent


def _parse_dict(value) -> dict | None:
    """Return a dict if value is a dict or dict-like string, else None."""
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.startswith("{") and stripped.endswith("}"):
            try:
                parsed = ast.literal_eval(stripped)
                if isinstance(parsed, dict):
                    return parsed
            except (SyntaxError, ValueError):
                return None
    return None


def _detect_dict_columns(df: pd.DataFrame) -> list[str]:
    """Identify columns whose entries contain dicts or dict-like strings."""
    dict_cols: list[str] = []
    for col in df.columns:
        non_null = df[col].dropna()
        if non_null.empty:
            continue
        if any(_parse_dict(val) is not None for val in non_null):
            dict_cols.append(col)
    return dict_cols


def _expand_column_to_subcolumns(
    df: pd.DataFrame,
    col: str,
    sep: str = "_",
    fill_value: float | int | None = 0.0,
) -> pd.DataFrame:
    """Expand one dict column into prefixed subcolumns based on keys seen in rows."""
    parsed_rows: list[dict] = []
    ordered_keys: list[str] = []
    seen_keys: set[str] = set()

    for val in df[col]:
        d = _parse_dict(val) or {}
        parsed_rows.append(d)
        for k in d:
            if k not in seen_keys:
                seen_keys.add(k)
                ordered_keys.append(k)

    sub_data = {
        f"{col}{sep}{key}": [row.get(key, fill_value) for row in parsed_rows]
        for key in ordered_keys
    }
    return pd.DataFrame(sub_data, index=df.index)


def export_formatted_csv(
    df: pd.DataFrame,
    file_id : str
) -> None:
    """Single entry point: detect dict columns, build subcolumns, and export CSV."""
    dict_cols = _detect_dict_columns(df)

    file_name = f"{file_id}.csv"

    csv_directory = project_root / "outputs" / "csv"
    csv_directory.mkdir(parents=True, exist_ok=True)

    csv_file = csv_directory / file_name

    sep: str = "_"
    fill_value: float | int | None = 0.0
    index: bool = False

    if not dict_cols:
        out_df = df.copy()
    else:
        base_df = df.drop(columns=dict_cols).copy()
        sub_frames = [
            _expand_column_to_subcolumns(df, col, sep=sep, fill_value=fill_value)
            for col in dict_cols
        ]
        out_df = pd.concat([base_df, *sub_frames], axis=1)

    out_df.to_csv(csv_file, index=index)

