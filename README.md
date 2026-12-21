# Toronto Island Ferry Ticket Sales & Redemption Analytics

An interactive **Streamlit data analytics dashboard** for exploring
historical ferry ticket sales and redemption activity associated with
Toronto Island Park.

> **Important project status:** Although "Real-Time" appears in the
> project title, the current application reads a processed CSV file. It
> is a historical, filter-responsive analytics dashboard and is **not
> connected to a live ticketing feed**.

------------------------------------------------------------------------

## Table of Contents

-   [Project Overview](#project-overview)
-   [Objectives](#objectives)
-   [Dashboard Features](#dashboard-features)
-   [Technology Stack](#technology-stack)
-   [Dataset Overview](#dataset-overview)
-   [Project Structure](#project-structure)
-   [Installation](#installation)
-   [Run the Dashboard](#run-the-dashboard)
-   [How to Use the Dashboard](#how-to-use-the-dashboard)
-   [Data Preparation](#data-preparation)
-   [Validation and Monitoring](#validation-and-monitoring)
-   [Analytical Figures](#analytical-figures)
-   [Key Interpretation Notes](#key-interpretation-notes)
-   [Limitations](#limitations)
-   [Project Documentation](#project-documentation)
-   [Future Improvements](#future-improvements)
-   [Author](#author)

------------------------------------------------------------------------

## Project Overview

Ferry ticket records contain information that can help describe when
tickets are sold and redeemed. Reviewing large volumes of timestamped
records manually can make it difficult to recognise recurring hourly
patterns, weekday and weekend differences, monthly or seasonal changes,
and data continuity issues.

This project prepares historical ticket records and presents the results
in an interactive dashboard. Users can filter the records, view key
performance indicators (KPIs), compare ticket activity over different
time periods, and inspect selected data-quality indicators.

The application is intended to support **historical analysis and
operational investigation**. The available ticket dataset does not
directly measure vessel capacity, onboard passenger occupancy, terminal
queue length, waiting time, or crowd density.

## Objectives

1.  Examine the structure and time coverage of the historical ferry
    ticket dataset.
2.  Prepare timestamp and ticket-count fields for analysis.
3.  Analyse recorded sales and redemptions by hour.
4.  Compare ticket activity across days of the week and day types.
5.  Explore monthly, annual, and seasonal patterns.
6.  Visualise daily ticket activity over time.
7.  Monitor validation checks, timestamp gaps, and statistical outlier
    flags.
8.  Build an interactive Streamlit dashboard for different stakeholder
    views.
9.  Present findings and limitations clearly.

## Dashboard Features

### 1. Interactive filters

The sidebar provides controls for:

-   User role:
    -   Operations Team
    -   Policy Planners
    -   Management Stakeholders
-   Start date and end date
-   Start time and end time
-   Season
-   Day type (Weekday or Weekend)

The application checks that the start date is not after the end date and
that the start time is not after the end time.

### 2. Key Performance Indicators

The dashboard calculates KPIs for the selected records:

-   **Tickets Sold:** sum of `Sales Count`
-   **Tickets Redeemed:** sum of `Redemption Count`
-   **Net Recorded Activity:** sales total minus redemption total
-   **Average Sales / Interval**
-   **Average Redemptions / Interval**
-   **Peak Sales Hour**
-   **Peak Redemption Hour**
-   **Total Records**

Net Recorded Activity is only the arithmetic difference between two
recorded counts. It should not be interpreted as net passenger movement
because sales and redemptions are separate recorded events.

### 3. Interactive time-series analysis

Users can select one of three aggregation frequencies:

-   15 Minutes
-   1 Hour
-   1 Day

The dashboard plots ticket sales and redemptions as separate time
series. Empty time bins mean that no records were observed in those
bins; they are not confirmed zero-demand periods.

### 4. Peak vs. off-peak comparison

The dashboard groups records by `Demand_Period` and compares average and
total sales and redemptions, together with observation counts.

The current application uses **11:00--15:59 as a provisional peak
window**. This is a project-defined classification and is not an
official ferry operating definition.

### 5. Role-oriented dashboard views

  -----------------------------------------------------------------------
  User role                           Main analytical focus
  ----------------------------------- -----------------------------------
  Operations Team                     Hourly average activity and hourly
                                      observation coverage

  Policy Planners                     Seasonal averages and
                                      weekday-versus-weekend comparisons

  Management Stakeholders             Annual ticket activity and seasonal
                                      totals
  -----------------------------------------------------------------------

### 6. Data quality and monitoring

When the supporting files are available, the dashboard displays:

-   Validation summary metrics
-   Timestamp gaps greater than 15 minutes
-   Timestamp gap distribution
-   Yearly timestamp-gap trends
-   IQR-based sales and redemption outlier flags
-   Expandable tables for gap and outlier records

Outlier flags are statistical review indicators, not automatic proof of
data errors. Timestamp gaps are intervals between consecutive recorded
timestamps and do not, by themselves, prove that source records are
missing.

### 7. Filtered data export

The dashboard displays a preview of up to the first 100 filtered records
and provides a CSV download named `toronto_ferry_filtered.csv`.

------------------------------------------------------------------------

## Technology Stack

  -----------------------------------------------------------------------
  Technology                          Purpose
  ----------------------------------- -----------------------------------
  Python                              Main programming language

  Pandas                              CSV loading, type conversion,
                                      filtering, grouping, and
                                      aggregation

  Streamlit                           Interactive dashboard interface

  Plotly Express                      Interactive charts

  Plotly Graph Objects                Interactive time-series chart
                                      construction

  CSV                                 Main dataset and supporting
                                      analysis outputs

  JSON                                Validation summary
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## Dataset Overview

The dashboard expects the processed dataset at:

``` text
data/processed/ferry_tickets_feature_engineered.csv
```

The application explicitly uses these core columns:

  Column               Purpose
  -------------------- --------------------------------------------------------
  `Timestamp`          Date/time for filtering, sorting, and time aggregation
  `Sales Count`        Recorded ticket sales count
  `Redemption Count`   Recorded ticket redemption count

The dashboard also references derived fields such as:

-   `Hour`
-   `Season`
-   `Day_Type`
-   `Year`
-   `Demand_Period`

The project report records a dataset coverage period of **1 May 2015 to
21 December 2025** and a reported processed record count of **261,538**.
Confirm these values against the exact dataset version included with
your submission.

### Data source and provenance

Add the verified original dataset publisher, source URL, access date,
and licence here before publishing the repository:

-   **Dataset publisher:** `[Insert verified publisher]`
-   **Dataset title:** `[Insert exact dataset title]`
-   **Source URL:** `[Insert verified URL]`
-   **Access date:** `[Insert date]`
-   **Licence / usage terms:** `[Insert verified licence or terms]`

Do not publish a dataset unless its licence and sharing permissions
allow redistribution. If redistribution is not permitted, keep the data
out of the public repository and document how an authorised user can
obtain it.

------------------------------------------------------------------------

## Project Structure

The following structure reflects the paths used by the dashboard.
Include only files that are actually part of your final project folder.

``` text
Toronto-Island-Ferry-Analytics/
│
├── app.py
├── README.md
├── requirements.txt
│
├── data/
│   ├── raw/
│   │   └── [original dataset, if sharing is permitted]
│   │
│   └── processed/
│       ├── ferry_tickets_feature_engineered.csv
│       ├── timestamp_gap_report.csv
│       ├── gap_distribution.csv
│       ├── yearly_gap_analysis.csv
│       └── outlier_records.csv
│
├── documentation/
│   └── validation_summary.json
│
├── figures/
│   ├── 01_hourly_activity.png
│   ├── 02_weekday_activity.png
│   ├── 03_monthly_activity.png
│   ├── 04_yearly_activity.png
│   ├── 05_seasonal_activity.png
│   ├── 06_daily_trend.png
│   └── 07_count_distribution.png
│
└── reports/
    ├── Toronto_Island_Ferry_Analytics_Research_Paper.docx
    └── Toronto_Island_Ferry_Final_Project_Report.docx
```

The dashboard requires the processed CSV at the exact path shown above.
The validation and monitoring files are optional at runtime: the
application displays warnings if those supporting files are absent.

------------------------------------------------------------------------

## Installation

### Prerequisites

-   Python 3.9 or later is recommended.
-   `pip` package installer.
-   The project folder and its required processed dataset.

### 1. Clone the repository

Replace the placeholder with your actual GitHub repository URL:

``` bash
git clone https://github.com/USERNAME/REPOSITORY-NAME.git
cd REPOSITORY-NAME
```

### 2. Create a virtual environment (recommended)

**Windows PowerShell:**

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

``` cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

Create a `requirements.txt` file containing:

``` text
streamlit
pandas
plotly
```

Then run:

``` bash
python -m pip install -r requirements.txt
```

For a reproducible deployment, record and pin the package versions used
in the environment where the application was tested.

------------------------------------------------------------------------

## Run the Dashboard

From the project root directory, run:

``` bash
streamlit run app.py
```

Streamlit will print a local URL in the terminal, usually:

``` text
http://localhost:8501
```

Open the displayed local URL in your browser.

### Expected dataset location

Before starting the application, confirm that this file exists:

``` text
data/processed/ferry_tickets_feature_engineered.csv
```

If it is missing, the application stops and displays a dataset-not-found
message.

------------------------------------------------------------------------

## How to Use the Dashboard

1.  Start the application using `streamlit run app.py`.
2.  Select a stakeholder role from the sidebar.
3.  Choose the required start and end dates.
4.  Select the start and end times.
5.  Select one or more seasons.
6.  Select Weekday, Weekend, or both.
7.  Review the KPI cards for the filtered records.
8.  Select 15-minute, hourly, or daily time aggregation.
9.  Compare peak and off-peak recorded activity.
10. Review the role-specific analysis.
11. Inspect validation, timestamp-gap, and outlier monitoring if the
    supporting files are present.
12. Preview and download the filtered dataset if needed.

If the selected filters produce no records, adjust the date, time,
season, or day-type selections.

------------------------------------------------------------------------

## Data Preparation

The dashboard's data-loading routine performs these steps:

1.  Reads the processed CSV with Pandas.
2.  Converts `Timestamp` to datetime using error coercion.
3.  Converts `Sales Count` and `Redemption Count` to numeric values.
4.  Drops rows missing any of these three core fields.
5.  Sorts the remaining rows by timestamp.

The application does not replace the raw source dataset. Keep raw and
processed data in separate folders and retain the scripts or notes
needed to reproduce the processed file.

------------------------------------------------------------------------

## Validation and Monitoring

The project documentation reports the following validation results.
Treat these as **reported project results**, and verify them against the
final validation output files before using them in a formal submission.

  Validation check          Reported result
  ----------------------- -----------------
  Processed records                 261,538
  Columns                                27
  Missing values                          1
  Duplicate rows                          0
  Duplicate timestamps                    0
  Duplicate IDs                           0
  Invalid timestamps                      0
  Negative sales                          0
  Negative redemptions                    0
  Chronological order                  True
  Unique recorded dates               3,882
  Unique hour values                     24

The single missing value was reported in `Time_Difference`. Confirm this
against the final validation summary before describing its cause.

### Timestamp gaps

The project reported **25,275 timestamp gaps greater than 15 minutes**.
The reported maximum gap was **4,320 minutes (72 hours)**, and the
reported average gap was **81.26 minutes**.

A timestamp gap is the elapsed time between consecutive valid
timestamps. It can reflect periods without recorded activity,
operational patterns, closures, or data-collection behavior. It is not
conclusive proof that records are missing.

### Outliers

The project reported IQR-based flags of:

-   Sales outlier flags: 32,626
-   Redemption outlier flags: 36,857

These are statistical flags for review. Do not add the two counts to
estimate unique affected rows unless the overlap between the flags has
been calculated.

------------------------------------------------------------------------

## Analytical Figures

The project includes seven analytical figures:

1.  **Hourly Activity** --- recorded ticket sales and redemptions by
    hour.
2.  **Weekday Activity** --- comparison across days of the week.
3.  **Monthly Activity** --- monthly ticket activity.
4.  **Yearly Activity** --- annual ticket activity.
5.  **Seasonal Activity** --- comparison across seasons.
6.  **Daily Trend** --- daily ticket activity over time.
7.  **Count Distribution** --- distribution of recorded sales and
    redemption counts.

These figures are descriptive. When comparing totals across groups,
consider the number of observations available in each group. Average
counts and observation counts can help avoid misleading comparisons when
coverage differs.

------------------------------------------------------------------------

## Key Interpretation Notes

-   Ticket sales and ticket redemptions are separate recorded events.
-   Sales minus redemptions is a difference between recorded counts, not
    net passenger movement.
-   Ticket counts do not directly measure passenger occupancy, vessel
    capacity, terminal queues, waiting time, or crowd density.
-   A timestamp gap does not automatically indicate missing source
    records.
-   IQR outlier flags do not automatically indicate incorrect data.
-   The 11:00--15:59 peak window is provisional and project-defined, not
    an official ferry classification.
-   The current dashboard uses historical data and does not provide live
    operational updates.

The analysis may help stakeholders investigate periods of higher
recorded activity. It does not, on its own, prove that scheduling has
improved or congestion has been reduced.

------------------------------------------------------------------------

## Limitations

1.  The current application loads a static processed CSV and is not
    connected to a live ticketing system.
2.  The dataset does not include direct measurements of vessel capacity,
    passenger occupancy, queues, or waiting times in the documented
    dashboard workflow.
3.  Sales and redemption totals cannot be interpreted as simultaneous
    passenger movements.
4.  Timestamp gaps may have multiple explanations and require
    source-level investigation.
5.  Outlier flags require contextual review.
6.  Comparisons of total counts may be affected by unequal observation
    coverage.
7.  Dataset provenance and licence details must be verified and
    documented before public redistribution.

------------------------------------------------------------------------

## Project Documentation

The project has two separate supporting documents:

-   **Final Research Paper:** focuses on the research context,
    analytical methodology, figures, findings, and limitations.
-   **Final Project Report:** documents the practical workflow,
    technologies, data preparation, dashboard modules, validation,
    testing, and future scope.

Add the final documents to the `reports/` directory if you intend to
include them in the repository. Check whether your institution or
project administrator permits publishing these documents.

------------------------------------------------------------------------

## Future Improvements

-   Connect to an authorised data source that refreshes ticket records
    regularly.
-   Add vessel schedules, service capacity, and passenger-count data.
-   Integrate terminal queue and waiting-time measurements to
    investigate congestion directly.
-   Evaluate forecasting methods after assessing data completeness and
    suitability.
-   Add documented alert thresholds for unusual activity and timestamp
    gaps.
-   Automate data validation and refresh reporting.
-   Review the provisional peak-period definition with relevant
    operational stakeholders.

------------------------------------------------------------------------

## Author

**Name:** `[Your Name]`\
**Project:** Toronto Island Ferry Ticket Sales & Redemption Analytics\
**Role:** Data Analytics Project

**GitHub:** `[Insert your GitHub profile or repository URL]`\
**Contact:** `[Optional contact information]`

------------------------------------------------------------------------

## Disclaimer

This project is an educational and analytical dashboard built using
historical ticket records. It is not an official Toronto ferry
operations system, does not provide live service information, and should
not be used as the sole basis for operational decisions.
