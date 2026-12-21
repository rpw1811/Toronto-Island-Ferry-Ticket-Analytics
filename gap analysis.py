
import pandas as pd
from pathlib import Path

# ==========================================
# 1. LOAD TIMESTAMP GAP REPORT
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "timestamp_gap_report.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"

gaps = pd.read_csv(INPUT_FILE)

gaps["Previous_Timestamp"] = pd.to_datetime(
    gaps["Previous_Timestamp"]
)

gaps["Next_Timestamp"] = pd.to_datetime(
    gaps["Next_Timestamp"]
)

gaps["Gap_Minutes"] = pd.to_numeric(
    gaps["Gap_Minutes"]
)

# ==========================================
# 2. CREATE DATE FEATURES
# ==========================================

gaps["Year"] = gaps["Previous_Timestamp"].dt.year

gaps["Month"] = gaps["Previous_Timestamp"].dt.month

gaps["Month_Name"] = (
    gaps["Previous_Timestamp"].dt.month_name()
)

gaps["Day_Name"] = (
    gaps["Previous_Timestamp"].dt.day_name()
)

gaps["Hour"] = gaps["Previous_Timestamp"].dt.hour

# ==========================================
# 3. CLASSIFY GAP DURATION
# ==========================================

def classify_gap(minutes):

    if minutes == 30:
        return "30 Minutes"

    elif minutes <= 60:
        return "31–60 Minutes"

    elif minutes <= 180:
        return "61–180 Minutes"

    elif minutes <= 720:
        return "181–720 Minutes"

    else:
        return "Above 12 Hours"


gaps["Gap_Category"] = (
    gaps["Gap_Minutes"].apply(classify_gap)
)

# ==========================================
# 4. GAP DISTRIBUTION
# ==========================================

gap_distribution = (
    gaps.groupby("Gap_Category")
    .agg(
        Gap_Count=("Gap_Minutes", "count"),
        Average_Gap=("Gap_Minutes", "mean"),
        Maximum_Gap=("Gap_Minutes", "max")
    )
    .reset_index()
)

# ==========================================
# 5. YEARLY GAP ANALYSIS
# ==========================================

yearly_gaps = (
    gaps.groupby("Year")
    .agg(
        Total_Gaps=("Gap_Minutes", "count"),
        Average_Gap_Minutes=("Gap_Minutes", "mean"),
        Maximum_Gap_Minutes=("Gap_Minutes", "max")
    )
    .reset_index()
)

# ==========================================
# 6. MONTHLY GAP ANALYSIS
# ==========================================

monthly_gaps = (
    gaps.groupby("Month_Name")
    .agg(
        Total_Gaps=("Gap_Minutes", "count"),
        Average_Gap_Minutes=("Gap_Minutes", "mean")
    )
    .reset_index()
)

# ==========================================
# 7. DAY-OF-WEEK ANALYSIS
# ==========================================

weekday_gaps = (
    gaps.groupby("Day_Name")
    .agg(
        Total_Gaps=("Gap_Minutes", "count"),
        Average_Gap_Minutes=("Gap_Minutes", "mean")
    )
    .reset_index()
)

# ==========================================
# 8. HOURLY GAP ANALYSIS
# ==========================================

hourly_gaps = (
    gaps.groupby("Hour")
    .agg(
        Total_Gaps=("Gap_Minutes", "count"),
        Average_Gap_Minutes=("Gap_Minutes", "mean")
    )
    .reset_index()
)

# ==========================================
# 9. SAVE REPORTS
# ==========================================

gap_distribution.to_csv(
    OUTPUT_DIR / "gap_distribution.csv",
    index=False
)

yearly_gaps.to_csv(
    OUTPUT_DIR / "yearly_gap_analysis.csv",
    index=False
)

monthly_gaps.to_csv(
    OUTPUT_DIR / "monthly_gap_analysis.csv",
    index=False
)

weekday_gaps.to_csv(
    OUTPUT_DIR / "weekday_gap_analysis.csv",
    index=False
)

hourly_gaps.to_csv(
    OUTPUT_DIR / "hourly_gap_analysis.csv",
    index=False
)

# ==========================================
# 10. DISPLAY RESULTS
# ==========================================

print("\n" + "=" * 55)
print("TIMESTAMP GAP INVESTIGATION")
print("=" * 55)

print("\nGAP DISTRIBUTION:")
print(gap_distribution.to_string(index=False))

print("\nYEARLY GAP ANALYSIS:")
print(yearly_gaps.to_string(index=False))

print("\nMONTHLY GAP ANALYSIS:")
print(monthly_gaps.to_string(index=False))

print("\nWEEKDAY GAP ANALYSIS:")
print(weekday_gaps.to_string(index=False))

print("\nHOURLY GAP ANALYSIS:")
print(hourly_gaps.to_string(index=False))

print("\nGAP INVESTIGATION COMPLETED")
