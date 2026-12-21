
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import time

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Toronto Island Ferry Analytics",
    page_icon="⛴️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = (
    BASE_DIR
    / "Data"
    / "processed"
    / "ferry_tickets_feature_engineered.csv.gz"
)

# ==========================================
# 2. LOAD DATA
# ==========================================

@st.cache_data
def load_data():

    df = pd.read_csv(DATA_FILE, compression="gzip")

    df["Timestamp"] = pd.to_datetime(
        df["Timestamp"], errors="coerce"
    )

    for col in ["Sales Count", "Redemption Count"]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df = df.dropna(
        subset=[
            "Timestamp",
            "Sales Count",
            "Redemption Count"
        ]
    ).copy()

    return df.sort_values("Timestamp")


if not DATA_FILE.exists():
    st.error(f"Dataset not found: {DATA_FILE}")
    st.stop()

df = load_data()

# ==========================================
# 3. HEADER
# ==========================================

st.title("⛴️ Toronto Island Ferry Analytics")

st.markdown(
    "**Real-Time Ferry Ticket Sales & Redemption Analytics**"
)

st.caption(
    "Historical analytics dashboard for Toronto Island ferry operations"
)

st.info(
    f"Dataset coverage: {df['Timestamp'].min():%d %b %Y}"
    f" to {df['Timestamp'].max():%d %b %Y} | "
    "Historical data — not a live ticket feed."
)

# ==========================================
# 4. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("Dashboard Controls")

role = st.sidebar.selectbox(
    "Select User Role",
    [
        "Operations Team",
        "Policy Planners",
        "Management Stakeholders"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("Date & Time Filters")

min_date = df["Timestamp"].min().date()
max_date = df["Timestamp"].max().date()

start_date = st.sidebar.date_input(
    "Start Date",
    value=min_date,
    min_value=min_date,
    max_value=max_date
)

end_date = st.sidebar.date_input(
    "End Date",
    value=max_date,
    min_value=min_date,
    max_value=max_date
)

start_time = st.sidebar.time_input(
    "Start Time",
    value=time(0, 0)
)

end_time = st.sidebar.time_input(
    "End Time",
    value=time(23, 59)
)

seasons = sorted(df["Season"].dropna().unique())

selected_seasons = st.sidebar.multiselect(
    "Select Season",
    seasons,
    default=seasons
)

selected_days = st.sidebar.multiselect(
    "Select Day Type",
    ["Weekday", "Weekend"],
    default=["Weekday", "Weekend"]
)

# ==========================================
# 5. APPLY FILTERS
# ==========================================

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

if start_time > end_time:
    st.error(
        "Start time must be earlier than or equal to end time."
    )
    st.stop()

filtered = df[
    (df["Timestamp"].dt.date >= start_date)
    & (df["Timestamp"].dt.date <= end_date)
    & (df["Timestamp"].dt.time >= start_time)
    & (df["Timestamp"].dt.time <= end_time)
    & (df["Season"].isin(selected_seasons))
    & (df["Day_Type"].isin(selected_days))
].copy()

if filtered.empty:
    st.warning("No records found for the selected filters.")
    st.stop()

# ==========================================
# 6. KPI CALCULATIONS
# ==========================================

total_sales = filtered["Sales Count"].sum()

total_redemptions = filtered["Redemption Count"].sum()

net_activity = total_sales - total_redemptions

average_sales = filtered["Sales Count"].mean()

average_redemptions = filtered["Redemption Count"].mean()

hourly_avg = (
    filtered.groupby("Hour")
    .agg(
        Sales_Average=("Sales Count", "mean"),
        Redemption_Average=("Redemption Count", "mean"),
        Observations=("Timestamp", "count")
    )
)

peak_sales_hour = hourly_avg["Sales_Average"].idxmax()

peak_redemption_hour = (
    hourly_avg["Redemption_Average"].idxmax()
)

# ==========================================
# 7. KPI CARDS
# ==========================================

st.header("Key Performance Indicators")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Tickets Sold", f"{total_sales:,.0f}")
c2.metric("Tickets Redeemed", f"{total_redemptions:,.0f}")
c3.metric("Net Recorded Activity", f"{net_activity:+,.0f}")
c4.metric("Average Sales / Interval", f"{average_sales:.2f}")

c5, c6, c7, c8 = st.columns(4)

c5.metric("Average Redemptions / Interval", f"{average_redemptions:.2f}")
c6.metric("Peak Sales Hour", f"{int(peak_sales_hour):02d}:00")
c7.metric("Peak Redemption Hour", f"{int(peak_redemption_hour):02d}:00")
c8.metric("Total Records", f"{len(filtered):,}")

st.divider()

# ==========================================
# 8. INTERACTIVE TIME SERIES
# ==========================================

st.header("Interactive Time-Series Analysis")

frequency = st.selectbox(
    "Select Time Aggregation",
    ["15 Minutes", "1 Hour", "1 Day"]
)

frequency_map = {
    "15 Minutes": "15min",
    "1 Hour": "1h",
    "1 Day": "1D"
}

time_series = (
    filtered.set_index("Timestamp")
    .resample(frequency_map[frequency])
    .agg({
        "Sales Count": "sum",
        "Redemption Count": "sum"
    })
    .reset_index()
)

fig_time = go.Figure()

fig_time.add_trace(
    go.Scatter(
        x=time_series["Timestamp"],
        y=time_series["Sales Count"],
        mode="lines",
        name="Ticket Sales"
    )
)

fig_time.add_trace(
    go.Scatter(
        x=time_series["Timestamp"],
        y=time_series["Redemption Count"],
        mode="lines",
        name="Ticket Redemptions"
    )
)

fig_time.update_layout(
    title=f"Ticket Activity — {frequency}",
    xaxis_title="Timestamp",
    yaxis_title="Recorded Count",
    hovermode="x unified"
)

st.plotly_chart(
    fig_time,
    use_container_width=True
)

st.caption(
    "Empty time bins indicate no recorded observations; "
    "they are not confirmed zero-demand periods."
)

# ==========================================
# 9. PEAK VS OFF-PEAK
# ==========================================

st.header("Peak vs Off-Peak Comparison")

peak_summary = (
    filtered.groupby("Demand_Period")
    .agg(
        Average_Sales=("Sales Count", "mean"),
        Average_Redemptions=("Redemption Count", "mean"),
        Total_Sales=("Sales Count", "sum"),
        Total_Redemptions=("Redemption Count", "sum"),
        Observations=("Timestamp", "count")
    )
    .reset_index()
)

fig_peak = px.bar(
    peak_summary,
    x="Demand_Period",
    y=["Average_Sales", "Average_Redemptions"],
    barmode="group",
    title="Average Recorded Activity: Peak vs Off-Peak",
    labels={
        "value": "Average Count per Record",
        "Demand_Period": "Demand Period"
    }
)

st.plotly_chart(
    fig_peak,
    use_container_width=True
)

st.dataframe(
    peak_summary,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Peak currently means 11:00–15:59, based on the "
    "project's provisional definition. It is not an "
    "official ferry operating classification."
)

st.divider()

# ==========================================
# 10. USER ROLE VIEWS
# ==========================================

if role == "Operations Team":

    st.header("Operations Team Dashboard")

    st.subheader("Hourly Demand Monitoring")

    operations = (
        filtered.groupby("Hour", as_index=False)
        .agg(
            Average_Sales=("Sales Count", "mean"),
            Average_Redemptions=("Redemption Count", "mean"),
            Observations=("Timestamp", "count")
        )
    )

    fig_ops = px.line(
        operations,
        x="Hour",
        y=["Average_Sales", "Average_Redemptions"],
        markers=True,
        title="Average Activity by Hour"
    )

    st.plotly_chart(
        fig_ops,
        use_container_width=True
    )

    st.subheader("Hourly Observation Coverage")

    st.dataframe(
        operations,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Operational use: review recurring demand patterns "
        "and investigate periods with high recorded activity."
    )

elif role == "Policy Planners":

    st.header("Policy Planning Dashboard")

    st.subheader("Seasonal Demand")

    seasonal = (
        filtered.groupby("Season", as_index=False)
        .agg(
            Average_Sales=("Sales Count", "mean"),
            Average_Redemptions=("Redemption Count", "mean"),
            Observations=("Timestamp", "count")
        )
    )

    fig_season = px.bar(
        seasonal,
        x="Season",
        y=["Average_Sales", "Average_Redemptions"],
        barmode="group",
        title="Average Activity by Season"
    )

    st.plotly_chart(
        fig_season,
        use_container_width=True
    )

    st.subheader("Weekday vs Weekend")

    days = (
        filtered.groupby("Day_Type", as_index=False)
        .agg(
            Average_Sales=("Sales Count", "mean"),
            Average_Redemptions=("Redemption Count", "mean")
        )
    )

    fig_days = px.bar(
        days,
        x="Day_Type",
        y=["Average_Sales", "Average_Redemptions"],
        barmode="group",
        title="Average Activity by Day Type"
    )

    st.plotly_chart(
        fig_days,
        use_container_width=True
    )

    st.info(
        "Policy use: compare seasonal and weekly patterns "
        "to support longer-term planning."
    )

else:

    st.header("Management Dashboard")

    st.subheader("Executive Performance Overview")

    yearly = (
        filtered.groupby("Year", as_index=False)
        .agg(
            Sales=("Sales Count", "sum"),
            Redemptions=("Redemption Count", "sum")
        )
    )

    fig_yearly = px.line(
        yearly,
        x="Year",
        y=["Sales", "Redemptions"],
        markers=True,
        title="Annual Ticket Activity"
    )

    st.plotly_chart(
        fig_yearly,
        use_container_width=True
    )

    st.subheader("Seasonal Performance")

    seasonal = (
        filtered.groupby("Season", as_index=False)
        .agg(
            Sales=("Sales Count", "sum"),
            Redemptions=("Redemption Count", "sum")
        )
    )

    fig_management = px.bar(
        seasonal,
        x="Season",
        y=["Sales", "Redemptions"],
        barmode="group",
        title="Seasonal Ticket Totals"
    )

    st.plotly_chart(
        fig_management,
        use_container_width=True
    )

    st.info(
        "Management use: review overall ticket activity, "
        "historical trends and seasonal performance."
    )


# ==========================================
# 11. DATA QUALITY & VALIDATION MONITORING
# ==========================================

import json

st.divider()

st.header("Data Quality & Validation Monitoring")

PROCESSED_DIR = BASE_DIR / "data" / "processed"
DOCUMENTATION_DIR = BASE_DIR / "documentation"

VALIDATION_FILE = (
    DOCUMENTATION_DIR / "validation_summary.json"
)

GAP_FILE = (
    PROCESSED_DIR / "timestamp_gap_report.csv"
)

GAP_DISTRIBUTION_FILE = (
    PROCESSED_DIR / "gap_distribution.csv"
)

YEARLY_GAP_FILE = (
    PROCESSED_DIR / "yearly_gap_analysis.csv"
)

OUTLIER_FILE = (
    PROCESSED_DIR / "outlier_records.csv"
)

# Load validation summary

if VALIDATION_FILE.exists():

    with open(VALIDATION_FILE, "r", encoding="utf-8") as f:
        validation = json.load(f)

    st.subheader("Validation Summary")

    q1, q2, q3, q4 = st.columns(4)

    q1.metric(
        "Total Records",
        f"{validation.get('Total_Original_Records', 0):,}"
    )

    q2.metric(
        "Duplicate Rows",
        f"{validation.get('Duplicate_Rows', 0):,}"
    )

    q3.metric(
        "Invalid Timestamps",
        f"{validation.get('Invalid_Timestamps', 0):,}"
    )

    q4.metric(
        "Negative Sales",
        f"{validation.get('Negative_Sales', 0):,}"
    )

    q5, q6, q7, q8 = st.columns(4)

    q5.metric(
        "Missing Values",
        f"{validation.get('Missing_Values_Total', 0):,}"
    )

    q6.metric(
        "Duplicate Timestamps",
        f"{validation.get('Duplicate_Timestamps', 0):,}"
    )

    q7.metric(
        "Negative Redemptions",
        f"{validation.get('Negative_Redemptions', 0):,}"
    )

    q8.metric(
        "Out-of-Order Records",
        "No" if validation.get(
            "Chronological_Order", False
        ) else "Yes"
    )

    st.caption(
        "These validation metrics describe the complete "
        "historical dataset, not just the currently filtered records."
    )

else:
    st.warning("Validation summary file not found.")

# Timestamp gap monitoring

st.subheader("Timestamp Gap Monitoring")

if GAP_FILE.exists():

    gap_df = pd.read_csv(GAP_FILE)

    total_gaps = len(gap_df)

    gap_col1, gap_col2, gap_col3 = st.columns(3)

    gap_col1.metric(
        "Gaps Above 15 Minutes",
        f"{total_gaps:,}"
    )

    gap_col2.metric(
        "Average Gap (Minutes)",
        f"{gap_df['Gap_Minutes'].mean():.2f}"
    )

    gap_col3.metric(
        "Maximum Gap (Minutes)",
        f"{gap_df['Gap_Minutes'].max():,.0f}"
    )

    if GAP_DISTRIBUTION_FILE.exists():

        gap_distribution = pd.read_csv(
            GAP_DISTRIBUTION_FILE
        )

        fig_gap = px.bar(
            gap_distribution,
            x="Gap_Category",
            y="Gap_Count",
            title="Timestamp Gap Distribution",
            labels={
                "Gap_Category": "Gap Duration",
                "Gap_Count": "Number of Gaps"
            },
            text="Gap_Count"
        )

        st.plotly_chart(
            fig_gap,
            use_container_width=True
        )

    if YEARLY_GAP_FILE.exists():

        yearly_gap = pd.read_csv(
            YEARLY_GAP_FILE
        )

        fig_yearly_gap = px.line(
            yearly_gap,
            x="Year",
            y="Total_Gaps",
            markers=True,
            title="Yearly Timestamp Gap Trends"
        )

        st.plotly_chart(
            fig_yearly_gap,
            use_container_width=True
        )

    with st.expander("View Timestamp Gap Records"):

        st.dataframe(
            gap_df,
            use_container_width=True,
            hide_index=True
        )

else:
    st.warning("Timestamp gap report not found.")

# Outlier monitoring

st.subheader("Outlier Monitoring")

if OUTLIER_FILE.exists():

    outlier_df = pd.read_csv(OUTLIER_FILE)

    o1, o2, o3 = st.columns(3)

    o1.metric(
        "Sales Outlier Records",
        f"{outlier_df['Sales_Outlier'].sum():,}"
    )

    o2.metric(
        "Redemption Outlier Records",
        f"{outlier_df['Redemption_Outlier'].sum():,}"
    )

    sales_flags = (
        outlier_df["Sales_Outlier"]
        .fillna(False)
        .astype(bool)
    )

    redemption_flags = (
        outlier_df["Redemption_Outlier"]
        .fillna(False)
        .astype(bool)
    )

    any_outlier = sales_flags | redemption_flags

    o3.metric(
        "Records with Any Outlier",
        f"{any_outlier.sum():,}"
    )

    st.caption(
        "Outliers are statistical flags based on the IQR method. "
        "They are not automatically data errors."
    )

    with st.expander("View Outlier Records"):

        st.dataframe(
            outlier_df.head(500),
            use_container_width=True,
            hide_index=True
        )
else:
    st.warning("Outlier records file not found.")

st.divider()

# END DATA QUALITY MONITORING


# ==========================================
# 12. FILTERED DATA
# ==========================================

st.divider()

st.header("Filtered Dataset")

st.dataframe(
    filtered.head(100),
    use_container_width=True
)

st.download_button(
    "Download Filtered Dataset",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="toronto_ferry_filtered.csv",
    mime="text/csv"
)

st.caption(
    "Toronto Island Ferry Analytics | Historical data analysis"
)
