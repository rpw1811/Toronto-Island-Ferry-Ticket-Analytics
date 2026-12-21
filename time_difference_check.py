
import pandas as pd

df = pd.read_csv(
    "data/processed/ferry_tickets_feature_engineered.csv"
)

print("Time Difference Missing Values:")
print(df["Time_Difference"].isna().sum())

print("\nFirst 5 Records:")

print(
    df[
        ["Timestamp", "Time_Difference"]
    ].head()
)

print("\nTime Difference Summary:")

print(df["Time_Difference"].describe())
