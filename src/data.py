"""Load the three customer workbooks and validate their join keys."""
from pathlib import Path

import pandas as pd

FILES = ("CreditConsumptionData.xlsx", "CustomerBehaviorData.xlsx",
         "CustomerDemographics.xlsx")


def load_customers(directory: str | Path) -> pd.DataFrame:
    frames = []
    for filename in FILES:
        frame = pd.read_excel(Path(directory) / filename)
        if "ID" not in frame:
            raise ValueError(f"{filename} has no ID column")
        if frame["ID"].isna().any() or frame["ID"].duplicated().any():
            raise ValueError(f"{filename} contains missing or duplicate IDs")
        frames.append(frame)
    if "cc_cons" not in frames[0]:
        raise ValueError("CreditConsumptionData.xlsx must contain cc_cons")
    result = frames[0]
    for frame in frames[1:]:
        overlap = (set(result.columns) & set(frame.columns)) - {"ID"}
        if overlap:
            raise ValueError(f"Overlapping columns across workbooks: {sorted(overlap)}")
        result = result.merge(frame, on="ID", how="left", validate="one_to_one")
    return result
