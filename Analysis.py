import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

RAW_FILE = BASE_DIR / "data" / "raw" / "Toronto Island Ferry Tickets.csv"

PROCESSED_DIR = BASE_DIR / "data" / "processed"
DOCUMENTATION_DIR = BASE_DIR / "documentation"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
DOCUMENTATION_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_csv(RAW_FILE)

original_rows = len(df)

print("Original dataset:", df.shape)

# ==========================================
# 3. VALIDATE COLUMNS
# ==========================================

required_columns = [
    "_id",
    "Timestamp",
    "Redemption Count",
    "Sales Count"
]

if not all(col in df.columns for col in required_columns):
    raise ValueError("Required columns are missing!")

# ==========================================
# 4. CONVERT DATA TYPES
# ==========================================

df["Timestamp"] = pd.to_datetime(
    df["Timestamp"],
    errors="coerce"
)

for col in ["Sales Count", "Redemption Count"]:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# ==========================================
# 5. DATA QUALITY CHECKS
# ==========================================

invalid_timestamps = df["Timestamp"].isna().sum()

missing_values = df.isnull().sum()

duplicate_rows = df.duplicated().sum()

duplicate_timestamps = df["Timestamp"].duplicated().sum()

negative_sales = (df["Sales Count"] < 0).sum()

negative_redemptions = (
    df["Redemption Count"] < 0
).sum()

# ==========================================
# 6. REMOVE INVALID TIMESTAMPS
# ==========================================

df = df.dropna(
    subset=["Timestamp"]
).copy()

# ==========================================
# 7. SORT DATA
# ==========================================

df = df.sort_values(
    "Timestamp"
).reset_index(drop=True)

# ==========================================
# 8. TIME INTERVAL ANALYSIS
# ==========================================

df["Time_Difference"] = df["Timestamp"].diff()

interval_summary = (
    df["Time_Difference"]
    .value_counts()
    .sort_index()
)

# ==========================================
# 9. OUTLIER FLAGGING USING IQR
# ==========================================

outlier_results = {}

for col in ["Sales Count", "Redemption Count"]:

    Q1 = df[col].quantile(0.25)

    Q3 = df[col].quantile(0.75)

    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR

    upper_bound = Q3 + 1.5 * IQR

    df[f"{col}_Outlier"] = (
        (df[col] < lower_bound) |
        (df[col] > upper_bound)
    )

    outlier_results[col] = {
        "Q1": Q1,
        "Q3": Q3,
        "IQR": IQR,
        "Lower Bound": lower_bound,
        "Upper Bound": upper_bound,
        "Outliers": int(
            df[f"{col}_Outlier"].sum()
        )
    }

# ==========================================
# 10. SAVE CLEANED DATASET
# ==========================================

cleaned_file = (
    PROCESSED_DIR / "ferry_tickets_cleaned.csv"
)

df.to_csv(
    cleaned_file,
    index=False
)

# ==========================================
# 11. SAVE CLEANING REPORT
# ==========================================

report_file = (
    DOCUMENTATION_DIR / "cleaning_report.txt"
)

with open(report_file, "w", encoding="utf-8") as f:

    f.write("TORONTO ISLAND FERRY DATA CLEANING REPORT\n")
    f.write("=" * 50 + "\n\n")

    f.write(f"Original rows: {original_rows}\n")
    f.write(f"Final rows: {len(df)}\n\n")

    f.write(f"Invalid timestamps: {invalid_timestamps}\n")
    f.write(f"Duplicate rows: {duplicate_rows}\n")
    f.write(f"Duplicate timestamps: {duplicate_timestamps}\n\n")

    f.write("Missing values before cleaning:\n")
    f.write(str(missing_values) + "\n\n")

    f.write(f"Negative sales: {negative_sales}\n")
    f.write(f"Negative redemptions: {negative_redemptions}\n\n")

    f.write("Interval distribution:\n")
    f.write(str(interval_summary) + "\n\n")

    f.write("Outlier results:\n")
    f.write(str(outlier_results) + "\n")

# ==========================================
# 12. PRINT RESULTS
# ==========================================

print("\n" + "=" * 60)
print("PHASE 2: DATA CLEANING RESULTS")
print("=" * 60)

print("\nFinal Shape:", df.shape)

print("\nMissing Values:")
print(missing_values)

print("\nDuplicate Rows:", duplicate_rows)

print("\nDuplicate Timestamps:", duplicate_timestamps)

print("\nInvalid Timestamps:", invalid_timestamps)

print("\nNegative Sales:", negative_sales)

print("\nNegative Redemptions:", negative_redemptions)

print("\nTime Interval Distribution:")
print(interval_summary)

print("\nOutlier Results:")
print(outlier_results)

print("\nCleaned dataset saved:")
print(cleaned_file)

print("\nCleaning report saved:")
print(report_file)

print("\nPHASE 2 COMPLETED")