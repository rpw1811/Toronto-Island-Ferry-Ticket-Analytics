
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "timestamp_gap_report.csv"
)

df = pd.read_csv(FILE)

df["Gap_Minutes"] = pd.to_numeric(
    df["Gap_Minutes"], errors="coerce"
)

df["Previous_Timestamp"] = pd.to_datetime(
    df["Previous_Timestamp"], errors="coerce"
)

df["Next_Timestamp"] = pd.to_datetime(
    df["Next_Timestamp"], errors="coerce"
)

print("\n========== GAP AUDIT ==========")

print("Total gap records:", len(df))

print("\nMissing values:")
print(df.isnull().sum())

print("\nActual gap boundaries:")
print("Minimum:", df["Gap_Minutes"].min())
print("Maximum:", df["Gap_Minutes"].max())

print("\nCategory boundary checks:")

print(
    "30 minutes:",
    (df["Gap_Minutes"] == 30).sum()
)

print(
    "31-60 minutes:",
    df["Gap_Minutes"].between(
        31, 60, inclusive="both"
    ).sum()
)

print(
    "61-180 minutes:",
    df["Gap_Minutes"].between(
        61, 180, inclusive="both"
    ).sum()
)

print(
    "181-720 minutes:",
    df["Gap_Minutes"].between(
        181, 720, inclusive="both"
    ).sum()
)

print(
    "Above 720 minutes:",
    (df["Gap_Minutes"] > 720).sum()
)

print("\nCategory inconsistencies:")
print(
    df[
        df["Gap_Minutes"] > 720
    ].sort_values(
        "Gap_Minutes", ascending=False
    ).head(20).to_string(index=False)
)

print("\nYearly total:", df["Previous_Timestamp"].dt.year.notna().sum())

print(
    "Yearly grouped total:",
    df.groupby(
        df["Previous_Timestamp"].dt.year
    ).size().sum()
)

print("\n========== AUDIT COMPLETED ==========")
