import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "ferry_tickets_cleaned.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# ==========================================
# 2. LOAD CLEANED DATA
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
).reset_index(drop=True)

print("Cleaned data loaded:", df.shape)

# ==========================================
# 3. DATE FEATURES
# ==========================================

df["Year"] = df["Timestamp"].dt.year

df["Month"] = df["Timestamp"].dt.month

df["Month_Name"] = (
    df["Timestamp"].dt.month_name()
)

df["Day"] = df["Timestamp"].dt.day

df["Day_of_Week"] = (
    df["Timestamp"].dt.dayofweek
)

df["Day_Name"] = (
    df["Timestamp"].dt.day_name()
)

df["Hour"] = (
    df["Timestamp"].dt.hour
)

df["Minute"] = (
    df["Timestamp"].dt.minute
)

df["Date"] = (
    df["Timestamp"].dt.date
)

# ==========================================
# 4. WEEKDAY / WEEKEND
# ==========================================

df["Day_Type"] = df["Day_of_Week"].apply(
    lambda x: "Weekend" if x >= 5 else "Weekday"
)

# ==========================================
# 5. SEASON
# ==========================================

def get_season(month):

    if month in [12, 1, 2]:
        return "Winter"

    elif month in [3, 4, 5]:
        return "Spring"

    elif month in [6, 7, 8]:
        return "Summer"

    else:
        return "Fall"

df["Season"] = df["Month"].apply(get_season)

# ==========================================
# 6. TIME PERIOD
# ==========================================

def get_time_period(hour):

    if 5 <= hour < 12:
        return "Morning"

    elif 12 <= hour < 17:
        return "Afternoon"

    elif 17 <= hour < 21:
        return "Evening"

    else:
        return "Night"

df["Time_Period"] = df["Hour"].apply(
    get_time_period
)

# ==========================================
# 7. PEAK / OFF-PEAK
# ==========================================

# Initial analytical definition:
# Peak: 11 AM to 4 PM
# Off-peak: all other hours

df["Demand_Period"] = df["Hour"].apply(
    lambda x: "Peak"
    if 11 <= x < 16
    else "Off-Peak"
)

# This is a project-defined classification,
# not an officially verified ferry schedule.

# ==========================================
# 8. ROLLING ACTIVITY
# ==========================================

df = df.set_index("Timestamp")

df["Sales_Rolling_1H"] = (
    df["Sales Count"]
    .rolling("1h", min_periods=1)
    .sum()
)

df["Redemption_Rolling_1H"] = (
    df["Redemption Count"]
    .rolling("1h", min_periods=1)
    .sum()
)

df["Sales_Rolling_4H"] = (
    df["Sales Count"]
    .rolling("4h", min_periods=1)
    .sum()
)

df["Redemption_Rolling_4H"] = (
    df["Redemption Count"]
    .rolling("4h", min_periods=1)
    .sum()
)

df = df.reset_index()

# ==========================================
# 9. SAVE FEATURE ENGINEERED DATA
# ==========================================

OUTPUT_FILE = (
    OUTPUT_DIR
    / "ferry_tickets_feature_engineered.csv"
)

df.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# 10. DISPLAY RESULTS
# ==========================================

print("\n" + "=" * 60)

print("PHASE 3: FEATURE ENGINEERING COMPLETED")

print("=" * 60)

print("\nDataset shape:", df.shape)

print("\nNew Features:")

new_features = [
    "Year",
    "Month",
    "Month_Name",
    "Day",
    "Day_of_Week",
    "Day_Name",
    "Hour",
    "Minute",
    "Date"
    "Day_Type",
    "Season",
    "Time_Period",
    "Demand_Period",
    "Sales_Rolling_1H",
    "Redemption_Rolling_1H",
    "Sales_Rolling_4H",
    "Redemption_Rolling_4H"
]

print(new_features)

print("\nDataset preview:")
print(df.head())

print("\nFeature dataset saved:")
print(OUTPUT_FILE)

print("\nPHASE 3 COMPLETED")