import pandas as pd
import numpy as np
import json
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "ferry_tickets_feature_engineered.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
DOC_DIR = BASE_DIR / "documentation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DOC_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD DATA
# ==========================================

print("=" * 60)
print("TORONTO ISLAND FERRY - DATA VALIDATION")
print("=" * 60)

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Dataset not found: {INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

original_rows = len(df)

required_columns = [
    "Timestamp",
    "Sales Count",
    "Redemption Count"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

df["Timestamp"] = pd.to_datetime(
    df["Timestamp"], errors="coerce"
)

for col in ["Sales Count", "Redemption Count"]:
    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    )

print(f"\nDataset loaded: {original_rows:,} rows")
print(f"Columns: {list(df.columns)}")

# ==========================================
# 3. MISSING VALUE VALIDATION
# ==========================================

missing_values = df.isnull().sum()

total_missing = int(missing_values.sum())

missing_report = missing_values.reset_index()
missing_report.columns = [
    "Column", "Missing_Values"
]

missing_report.to_csv(
    OUTPUT_DIR / "missing_values_report.csv",
    index=False
)

# ==========================================
# 4. DUPLICATE VALIDATION
# ==========================================

duplicate_rows = int(
    df.duplicated().sum()
)

duplicate_timestamps = int(
    df["Timestamp"].duplicated().sum()
)

duplicate_ids = None

if "_id" in df.columns:
    duplicate_ids = int(
        df["_id"].duplicated().sum()
    )

# ==========================================
# 5. TIMESTAMP VALIDATION
# ==========================================

invalid_timestamps = int(
    df["Timestamp"].isna().sum()
)

valid_dates = df.dropna(
    subset=["Timestamp"]
).copy()

chronological_order = bool(
    valid_dates["Timestamp"].is_monotonic_increasing
)

valid_dates = (
    valid_dates
    .sort_values("Timestamp")
    .reset_index(drop=True)
)

if len(valid_dates) > 0:

    start_timestamp = str(
        valid_dates["Timestamp"].min()
    )

    end_timestamp = str(
        valid_dates["Timestamp"].max()
    )

else:
    start_timestamp = None
    end_timestamp = None

# ==========================================
# 6. 15-MINUTE INTERVAL ANALYSIS
# ==========================================

timestamp_differences = (
    valid_dates["Timestamp"].diff()
)

interval_frequency = (
    timestamp_differences
    .value_counts()
    .rename_axis("Time_Difference")
    .reset_index(name="Frequency")
)

interval_frequency.to_csv(
    OUTPUT_DIR / "interval_frequency_report.csv",
    index=False
)

expected_interval = pd.Timedelta(minutes=15)

gaps = timestamp_differences[
    timestamp_differences > expected_interval
]

gap_records = []

for index in gaps.index:

    current_timestamp = valid_dates.loc[
        index, "Timestamp"
    ]

    previous_timestamp = valid_dates.loc[
        index - 1, "Timestamp"
    ]

    difference = current_timestamp - previous_timestamp

    estimated_missing = None

    if difference % expected_interval == pd.Timedelta(0):
        estimated_missing = int(
            difference / expected_interval
        ) - 1

    gap_records.append({
        "Previous_Timestamp": previous_timestamp,
        "Next_Timestamp": current_timestamp,
        "Gap_Minutes": difference.total_seconds() / 60,
        "Estimated_Missing_Intervals": estimated_missing
    })

gap_report = pd.DataFrame(gap_records)

gap_report.to_csv(
    OUTPUT_DIR / "timestamp_gap_report.csv",
    index=False
)

# ==========================================
# 7. NEGATIVE VALUE VALIDATION
# ==========================================

negative_sales = int(
    (df["Sales Count"] < 0).sum()
)

negative_redemptions = int(
    (df["Redemption Count"] < 0).sum()
)

# ==========================================
# 8. OUTLIER DETECTION USING IQR
# ==========================================

outlier_masks = {}

outlier_statistics = {}

for col in ["Sales Count", "Redemption Count"]:

    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    mask = (
        (df[col] < lower_bound)
        | (df[col] > upper_bound)
    )

    outlier_masks[col] = mask

    outlier_statistics[col] = {
        "Q1": float(q1),
        "Q3": float(q3),
        "IQR": float(iqr),
        "Lower_Bound": float(lower_bound),
        "Upper_Bound": float(upper_bound),
        "Outlier_Count": int(mask.sum())
    }

    print(f"\n{col} outliers: {mask.sum():,}")

df["Sales_Outlier"] = outlier_masks["Sales Count"]
df["Redemption_Outlier"] = outlier_masks["Redemption Count"]

df["Any_Outlier"] = (
    df["Sales_Outlier"]
    | df["Redemption_Outlier"]
)

outlier_records = df[df["Any_Outlier"]].copy()

outlier_records.to_csv(
    OUTPUT_DIR / "outlier_records.csv",
    index=False
)

# ==========================================
# 9. DATA CONSISTENCY CHECKS
# ==========================================

consistency_results = {}

if "Hour" in df.columns:

    expected_hour = df["Timestamp"].dt.hour

    actual_hour = pd.to_numeric(
        df["Hour"], errors="coerce"
    )

    consistency_results["Hour_Mismatches"] = int(
        (actual_hour != expected_hour).sum()
    )

if "Year" in df.columns:

    expected_year = df["Timestamp"].dt.year

    actual_year = pd.to_numeric(
        df["Year"], errors="coerce"
    )

    consistency_results["Year_Mismatches"] = int(
        (actual_year != expected_year).sum()
    )

if "Date" in df.columns:

    expected_date = df["Timestamp"].dt.date

    actual_date = pd.to_datetime(
        df["Date"], errors="coerce"
    ).dt.date

    consistency_results["Date_Mismatches"] = int(
        (actual_date != expected_date).sum()
    )

# ==========================================
# 10. DATASET COVERAGE
# ==========================================

valid_count = len(valid_dates)

if valid_count > 0:

    unique_dates = valid_dates[
        "Timestamp"
    ].dt.date.nunique()

    unique_hours = valid_dates[
        "Timestamp"
    ].dt.hour.nunique()

else:
    unique_dates = 0
    unique_hours = 0

# ==========================================
# 11. VALIDATION SUMMARY
# ==========================================

summary = {
    "Dataset": INPUT_FILE.name,
    "Total_Original_Records": int(original_rows),
    "Total_Columns": int(len(df.columns)),
    "Missing_Values_Total": total_missing,
    "Missing_Values_By_Column": {
        str(k): int(v)
        for k, v in missing_values.items()
    },
    "Duplicate_Rows": duplicate_rows,
    "Duplicate_Timestamps": duplicate_timestamps,
    "Duplicate_IDs": duplicate_ids,
    "Invalid_Timestamps": invalid_timestamps,
    "Chronological_Order": chronological_order,
    "Start_Timestamp": start_timestamp,
    "End_Timestamp": end_timestamp,
    "Unique_Recorded_Dates": int(unique_dates),
    "Unique_Recorded_Hours": int(unique_hours),
    "Gaps_Over_15_Minutes": int(len(gaps)),
    "Negative_Sales": negative_sales,
    "Negative_Redemptions": negative_redemptions,
    "Outlier_Statistics": outlier_statistics,
    "Data_Consistency": consistency_results
}

with open(
    DOC_DIR / "validation_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        summary,
        file,
        indent=4
    )

# ==========================================
# 12. GENERATE TEXT REPORT
# ==========================================

report = []

report.append(
    "TORONTO ISLAND FERRY DATA VALIDATION REPORT"
)

report.append("=" * 55)

for key, value in summary.items():

    report.append(
        f"{key}: {value}"
    )

report.append("\nOUTLIER DETAILS")

for col, stats in outlier_statistics.items():

    report.append(f"\n{col}")

    for key, value in stats.items():

        report.append(
            f"{key}: {value}"
        )

report.append(
    "\nNOTE: Outliers and timestamp gaps require "
    "investigation. They are not automatically errors."
)

report.append(
    "This report does not establish actual passenger "
    "movement or ferry capacity utilization."
)

with open(
    DOC_DIR / "validation_report.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("\n".join(report))

# ==========================================
# 13. DISPLAY RESULTS
# ==========================================

print("\n" + "=" * 60)
print("DATA VALIDATION RESULTS")
print("=" * 60)

for key, value in summary.items():

    print(f"{key}: {value}")

print("\n" + "=" * 60)
print("VALIDATION FILES GENERATED")
print("=" * 60)

print("1. validation_summary.json")
print("2. validation_report.txt")
print("3. missing_values_report.csv")
print("4. interval_frequency_report.csv")
print("5. timestamp_gap_report.csv")
print("6. outlier_records.csv")

print("\nPHASE 7 VALIDATION COMPLETED")