"""Load the three customer workbooks or CSV files and validate join keys."""
from pathlib import Path

import pandas as pd

STEMS = ("CreditConsumptionData", "CustomerBehaviorData", "CustomerDemographics")
FILES = tuple(f"{stem}.xlsx" for stem in STEMS)


def load_customers(directory: str | Path) -> pd.DataFrame:
    directory = Path(directory)
    frames = []
    for stem in STEMS:
        candidates = [directory / f"{stem}{suffix}" for suffix in (".csv", ".xlsx")]
        present = [path for path in candidates if path.is_file()]
        if len(present) != 1:
            raise ValueError(f"Expected exactly one CSV or XLSX for {stem} in {directory}")
        path = present[0]
        frame = pd.read_csv(path) if path.suffix == ".csv" else pd.read_excel(path)
        if "ID" not in frame:
            raise ValueError(f"{path.name} has no ID column")
        if frame["ID"].isna().any() or frame["ID"].duplicated().any():
            raise ValueError(f"{path.name} contains missing or duplicate IDs")
        frames.append(frame)
    if "cc_cons" not in frames[0]:
        raise ValueError("Credit consumption data must contain cc_cons")
    result = frames[0]
    for frame in frames[1:]:
        overlap = (set(result.columns) & set(frame.columns)) - {"ID"}
        if overlap:
            raise ValueError(f"Overlapping columns across inputs: {sorted(overlap)}")
        result = result.merge(frame, on="ID", how="left", validate="one_to_one")
    return result
