
import pandas as pd
from pathlib import Path

print("\nLEAD TIME VALIDATION")
print("=" * 50)

# Load cleaned dataset
df = pd.read_csv("processed/cleaned_dataset.csv")

# Clean column names
df.columns = df.columns.str.strip()

print("\nAvailable columns:")
print(df.columns.tolist())

# Find date columns
def find_column(columns, name):
    for col in columns:
        if col.lower().replace(" ", "").replace("_", "") == name:
            return col
    return None

order_col = find_column(df.columns, "orderdate")
ship_col = find_column(df.columns, "shipdate")
lead_col = find_column(df.columns, "leadtime")

if order_col is None or ship_col is None:
    raise ValueError("Order Date or Ship Date column missing!")

# Convert dates
df[order_col] = pd.to_datetime(
    df[order_col], errors="coerce"
)

df[ship_col] = pd.to_datetime(
    df[ship_col], errors="coerce"
)

# Calculate actual lead time
df["Calculated_Lead_Time"] = (
    df[ship_col] - df[order_col]
).dt.days

# Check invalid dates
invalid_dates = df[
    df[order_col].isna() |
    df[ship_col].isna()
]

# Check negative lead time
negative_lead = df[
    df["Calculated_Lead_Time"] < 0
]

# Check unusually long lead times
long_lead = df[
    df["Calculated_Lead_Time"] > 30
]

print("\nVALIDATION RESULTS")
print("-" * 50)

print("Total records:", len(df))
print("Invalid dates:", len(invalid_dates))
print("Negative lead times:", len(negative_lead))
print("Lead times above 30 days:", len(long_lead))

print("\nCALCULATED LEAD TIME STATISTICS")

print(
    df["Calculated_Lead_Time"].describe()
)

# Compare existing lead time if available
if lead_col is not None:

    df[lead_col] = pd.to_numeric(
        df[lead_col], errors="coerce"
    )

    df["Lead_Time_Difference"] = (
        df[lead_col] - df["Calculated_Lead_Time"]
    )

    mismatches = df[
        df["Lead_Time_Difference"].abs() > 1
    ]

    print("\nEXISTING VS CALCULATED LEAD TIME")
    print("Mismatched records:", len(mismatches))

    mismatches.to_csv(
        "processed/lead_time_mismatches.csv",
        index=False
    )

# Save validation results
df.to_csv(
    "processed/lead_time_validation.csv",
    index=False
)

print("\nVALIDATION COMPLETED")
print("Report saved in processed folder.")