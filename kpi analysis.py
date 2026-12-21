import pandas as pd
import json
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "ferry_tickets_feature_engineered.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
DOCUMENTATION_DIR = BASE_DIR / "documentation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DOCUMENTATION_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_csv(INPUT_FILE)

df["Timestamp"] = pd.to_datetime(
    df["Timestamp"], errors="coerce"
)

for col in ["Sales Count", "Redemption Count"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(
    subset=["Timestamp", "Sales Count", "Redemption Count"]
).copy()

df = df.sort_values("Timestamp")

print("Dataset loaded:", df.shape)

# ==========================================
# 3. OVERALL KPIs
# ==========================================

total_sales = int(df["Sales Count"].sum())

total_redemptions = int(
    df["Redemption Count"].sum()
)

total_records = len(df)

average_sales = float(
    df["Sales Count"].mean()
)

average_redemptions = float(
    df["Redemption Count"].mean()
)

net_recorded_activity = (
    total_sales - total_redemptions
)

# ==========================================
# 4. HOURLY KPI ANALYSIS
# ==========================================

hourly = (
    df.groupby("Hour")
    .agg(
        Average_Sales=("Sales Count", "mean"),
        Average_Redemptions=("Redemption Count", "mean"),
        Sales_Total=("Sales Count", "sum"),
        Redemption_Total=("Redemption Count", "sum"),
        Observed_Records=("Timestamp", "count")
    )
    .reset_index()
)

peak_sales_hour = int(
    hourly.loc[
        hourly["Average_Sales"].idxmax(), "Hour"
    ]
)

peak_redemption_hour = int(
    hourly.loc[
        hourly["Average_Redemptions"].idxmax(), "Hour"
    ]
)

# ==========================================
# 5. WEEKDAY VS WEEKEND
# ==========================================

weekday = df[
    df["Day_Type"] == "Weekday"
]

weekend = df[
    df["Day_Type"] == "Weekend"
]

weekday_average = float(
    weekday["Sales Count"].mean()
)

weekend_average = float(
    weekend["Sales Count"].mean()
)

# ==========================================
# 6. SEASONAL DEMAND INDEX
# ==========================================

seasonal = (
    df.groupby("Season")
    .agg(
        Average_Sales=("Sales Count", "mean"),
        Average_Redemptions=("Redemption Count", "mean"),
        Observed_Records=("Timestamp", "count")
    )
    .reset_index()
)

overall_average = df["Sales Count"].mean()

seasonal["Demand_Index"] = (
    seasonal["Average_Sales"] / overall_average
) * 100

# 100 = overall average
# Above 100 = above overall average
# Below 100 = below overall average

# ==========================================
# 7. PEAK VS OFF-PEAK ANALYSIS
# ==========================================

hourly["Demand_Category"] = hourly[
    "Average_Sales"
].apply(
    lambda x: "Above Average"
    if x > average_sales
    else "At or Below Average"
)

# ==========================================
# 8. DAILY KPI ANALYSIS
# ==========================================

daily = (
    df.groupby("Date")
    .agg(
        Daily_Sales=("Sales Count", "sum"),
        Daily_Redemptions=("Redemption Count", "sum"),
        Observed_Records=("Timestamp", "count")
    )
    .reset_index()
)

average_daily_sales = float(
    daily["Daily_Sales"].mean()
)

average_daily_redemptions = float(
    daily["Daily_Redemptions"].mean()
)

# ==========================================
# 9. YEARLY KPI ANALYSIS
# ==========================================

yearly = (
    df.groupby("Year")
    .agg(
        Total_Sales=("Sales Count", "sum"),
        Total_Redemptions=("Redemption Count", "sum"),
        Average_Sales=("Sales Count", "mean"),
        Average_Redemptions=("Redemption Count", "mean"),
        Observed_Records=("Timestamp", "count")
    )
    .reset_index()
)

# ==========================================
# 10. CREATE KPI DICTIONARY
# ==========================================

kpis = {
    "Total_Tickets_Sold": total_sales,
    "Total_Tickets_Redeemed": total_redemptions,
    "Total_Valid_Records": total_records,
    "Average_Sales_Per_Record": round(average_sales, 2),
    "Average_Redemptions_Per_Record": round(
        average_redemptions, 2
    ),
    "Net_Recorded_Ticket_Activity": net_recorded_activity,
    "Peak_Sales_Hour": peak_sales_hour,
    "Peak_Redemption_Hour": peak_redemption_hour,
    "Weekday_Average_Sales_Per_Record": round(
        weekday_average, 2
    ),
    "Weekend_Average_Sales_Per_Record": round(
        weekend_average, 2
    ),
    "Average_Daily_Sales": round(
        average_daily_sales, 2
    ),
    "Average_Daily_Redemptions": round(
        average_daily_redemptions, 2
    )
}

# ==========================================
# 11. SAVE KPI OUTPUTS
# ==========================================

hourly.to_csv(
    OUTPUT_DIR / "hourly_kpis.csv",
    index=False
)

seasonal.to_csv(
    OUTPUT_DIR / "seasonal_kpis.csv",
    index=False
)

daily.to_csv(
    OUTPUT_DIR / "daily_kpis.csv",
    index=False
)

yearly.to_csv(
    OUTPUT_DIR / "yearly_kpis.csv",
    index=False
)

with open(
    DOCUMENTATION_DIR / "kpi_summary.json",
    "w",
    encoding="utf-8"
) as f:

    json.dump(kpis, f, indent=4)

# ==========================================
# 12. DISPLAY RESULTS
# ==========================================

print("\n" + "=" * 55)
print("PHASE 5: KPI ANALYSIS RESULTS")
print("=" * 55)

for key, value in kpis.items():
    print(f"{key}: {value}")

print("\nHourly KPI Summary:")
print(hourly.to_string(index=False))

print("\nSeasonal KPI Summary:")
print(seasonal.to_string(index=False))

print("\nYearly KPI Summary:")
print(yearly.to_string(index=False))

print("\nKPI files saved successfully.")

print("\nPHASE 5 COMPLETED")