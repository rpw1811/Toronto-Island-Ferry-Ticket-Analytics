import pandas as pd
import matplotlib.pyplot as plt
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

FIGURES_DIR = BASE_DIR / "figures"

FIGURES_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_csv(INPUT_FILE)

df["Timestamp"] = pd.to_datetime(
    df["Timestamp"],
    errors="coerce"
)

df = df.dropna(
    subset=["Timestamp"]
).copy()

df = df.sort_values(
    "Timestamp"
)

print("Dataset loaded:", df.shape)

# ==========================================
# 3. HOURLY ANALYSIS
# ==========================================

hourly = (
    df.groupby("Hour", as_index=False)
    .agg({
        "Sales Count": "sum",
        "Redemption Count": "sum"
    })
)

plt.figure(figsize=(12, 6))

plt.plot(
    hourly["Hour"],
    hourly["Sales Count"],
    marker="o",
    label="Ticket Sales"
)

plt.plot(
    hourly["Hour"],
    hourly["Redemption Count"],
    marker="o",
    label="Ticket Redemptions"
)

plt.title("Total Ticket Sales and Redemptions by Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Total Recorded Count")
plt.xticks(range(24))
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "01_hourly_activity.png",
    dpi=300
)

plt.close()

# ==========================================
# 4. DAILY OF WEEK ANALYSIS
# ==========================================

day_order = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

weekday_summary = (
    df.groupby("Day_Name")
    .agg({
        "Sales Count": "sum",
        "Redemption Count": "sum"
    })
    .reindex(day_order)
)

plt.figure(figsize=(12, 6))

plt.plot(
    weekday_summary.index,
    weekday_summary["Sales Count"],
    marker="o",
    label="Sales"
)

plt.plot(
    weekday_summary.index,
    weekday_summary["Redemption Count"],
    marker="o",
    label="Redemptions"
)

plt.title("Ticket Activity by Day of Week")
plt.xlabel("Day")
plt.ylabel("Total Recorded Count")
plt.xticks(rotation=45)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "02_weekday_activity.png",
    dpi=300
)

plt.close()

# ==========================================
# 5. MONTHLY ANALYSIS
# ==========================================

monthly = (
    df.groupby("Month", as_index=False)
    .agg({
        "Sales Count": "sum",
        "Redemption Count": "sum"
    })
)

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["Month"],
    monthly["Sales Count"],
    marker="o",
    label="Sales"
)

plt.plot(
    monthly["Month"],
    monthly["Redemption Count"],
    marker="o",
    label="Redemptions"
)

plt.title("Ticket Activity by Month")
plt.xlabel("Month")
plt.ylabel("Total Recorded Count")
plt.xticks(range(1, 13))
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "03_monthly_activity.png",
    dpi=300
)

plt.close()

# ==========================================
# 6. YEARLY ANALYSIS
# ==========================================

yearly = (
    df.groupby("Year", as_index=False)
    .agg({
        "Sales Count": "sum",
        "Redemption Count": "sum"
    })
)

plt.figure(figsize=(12, 6))

plt.plot(
    yearly["Year"],
    yearly["Sales Count"],
    marker="o",
    label="Sales"
)

plt.plot(
    yearly["Year"],
    yearly["Redemption Count"],
    marker="o",
    label="Redemptions"
)

plt.title("Annual Ticket Activity")
plt.xlabel("Year")
plt.ylabel("Total Recorded Count")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "04_yearly_activity.png",
    dpi=300
)

plt.close()

# ==========================================
# 7. SEASONAL ANALYSIS
# ==========================================

season_order = [
    "Winter",
    "Spring",
    "Summer",
    "Fall"
]

seasonal = (
    df.groupby("Season")
    .agg({
        "Sales Count": "sum",
        "Redemption Count": "sum"
    })
    .reindex(season_order)
)

plt.figure(figsize=(10, 6))

plt.bar(
    seasonal.index,
    seasonal["Sales Count"],
    label="Sales",
    alpha=0.8
)

plt.bar(
    seasonal.index,
    seasonal["Redemption Count"],
    label="Redemptions",
    alpha=0.8
)

plt.title("Ticket Activity by Season")
plt.xlabel("Season")
plt.ylabel("Total Recorded Count")
plt.legend()
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "05_seasonal_activity.png",
    dpi=300
)

plt.close()

# ==========================================
# 8. DAILY TREND
# ==========================================

daily = (
    df.groupby("Date", as_index=False)
    .agg({
        "Sales Count": "sum",
        "Redemption Count": "sum"
    })
)

daily["Date"] = pd.to_datetime(
    daily["Date"]
)

plt.figure(figsize=(14, 6))

plt.plot(
    daily["Date"],
    daily["Sales Count"],
    label="Sales",
    alpha=0.7
)

plt.plot(
    daily["Date"],
    daily["Redemption Count"],
    label="Redemptions",
    alpha=0.7
)

plt.title("Daily Ticket Activity Trend")
plt.xlabel("Date")
plt.ylabel("Daily Recorded Count")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "06_daily_trend.png",
    dpi=300
)

plt.close()

# ==========================================
# 9. SALES VS REDEMPTIONS DISTRIBUTION
# ==========================================

plt.figure(figsize=(10, 6))

plt.hist(
    df["Sales Count"],
    bins=50,
    alpha=0.6,
    label="Sales"
)

plt.hist(
    df["Redemption Count"],
    bins=50,
    alpha=0.6,
    label="Redemptions"
)

plt.title("Distribution of Sales and Redemption Counts")
plt.xlabel("Recorded Count")
plt.ylabel("Frequency")
plt.legend()
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "07_count_distribution.png",
    dpi=300
)

plt.close()

# ==========================================
# 10. HOURLY SUMMARY
# ==========================================

hourly_summary = (
    df.groupby("Hour")
    .agg({
        "Sales Count": ["sum", "mean"],
        "Redemption Count": ["sum", "mean"]
    })
)

hourly_summary.to_csv(
    FIGURES_DIR / "hourly_summary.csv"
)

# ==========================================
# 11. WEEKDAY SUMMARY
# ==========================================

weekday_summary.to_csv(
    FIGURES_DIR / "weekday_summary.csv"
)

# ==========================================
# 12. MONTHLY SUMMARY
# ==========================================

monthly.to_csv(
    FIGURES_DIR / "monthly_summary.csv",
    index=False
)

# ==========================================
# 13. YEARLY SUMMARY
# ==========================================

yearly.to_csv(
    FIGURES_DIR / "yearly_summary.csv",
    index=False
)

# ==========================================
# 14. SEASONAL SUMMARY
# ==========================================

seasonal.to_csv(
    FIGURES_DIR / "seasonal_summary.csv"
)

# ==========================================
# 15. DAILY SUMMARY
# ==========================================

daily.to_csv(
    FIGURES_DIR / "daily_summary.csv",
    index=False
)

# ==========================================
# 16. TOP HOURS
# ==========================================

top_sales_hour = hourly.sort_values(
    "Sales Count",
    ascending=False
).head(5)

top_redemption_hour = hourly.sort_values(
    "Redemption Count",
    ascending=False
).head(5)

print("\nTop 5 hours by sales:")
print(top_sales_hour)

print("\nTop 5 hours by redemptions:")
print(top_redemption_hour)

# ==========================================
# 17. SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("PHASE 4: EDA COMPLETED")
print("=" * 60)

print("\nHourly Summary:")
print(hourly)

print("\nWeekday Summary:")
print(weekday_summary)

print("\nMonthly Summary:")
print(monthly)

print("\nYearly Summary:")
print(yearly)

print("\nSeasonal Summary:")
print(seasonal)

print("\nEDA charts saved in:")
print(FIGURES_DIR)

print("\nPHASE 4 COMPLETED")