
import pandas as pd

print("NASSAU CANDY LOGISTICS - EDA")
print("=" * 40)

# Load dataset
df = pd.read_csv("data/sample_dataset.csv",sep="\t")

# Explore dataset
print("\nTOTAL ROWS AND COLUMNS:")
print(df.shape)

print("\nCOLUMN NAMES:")
print(df.columns.tolist())

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nDataset Information:")
df.info()

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Records:")
print(df.duplicated().sum())

print("\nStatistical Summary:")
print(df.describe())
print("\nFINAL DATASET CHECK")
print("Total Records:", len(df))
print("Total Columns:", len(df.columns))

print("\nAll Column Names:")
for column in df.columns:
    print("-", column)
print("\nEDA COMPLETED!")

# STEP 5: DATE ANALYSIS

print("\nDATE ANALYSIS")
print("=" * 40)

# Convert dates into datetime format
df["Order Date"] = pd.to_datetime(
    df["Order Date"],
    dayfirst=True,
    errors="coerce"
)

df["Ship Date"] = pd.to_datetime(
    df["Ship Date"],
    dayfirst=True,
    errors="coerce"
)

# Check invalid dates
print("Invalid Order Dates:",
      df["Order Date"].isna().sum())

print("Invalid Ship Dates:",
      df["Ship Date"].isna().sum())

# Calculate shipping lead time
df["Lead Time"] = (
    df["Ship Date"] - df["Order Date"]
).dt.days

print("\nLEAD TIME SUMMARY")
print(df["Lead Time"].describe())

# Check negative lead times
print("\nNegative Lead Times:",
      (df["Lead Time"] < 0).sum())

# Check zero lead times
print("Zero Lead Times:",
      (df["Lead Time"] == 0).sum())

# Display sample results
print("\nORDER DATE, SHIP DATE AND LEAD TIME")
print(
    df[["Order Date", "Ship Date", "Lead Time"]].head(10)
)

# STEP 6: DATA QUALITY ANALYSIS

print("\nDATA QUALITY ANALYSIS")
print("=" * 40)

# 1. Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 2. Check total missing values
print("\nTotal Missing Values:")
print(df.isnull().sum().sum())

# 3. Check duplicate rows
print("\nDuplicate Rows:")
print(df.duplicated().sum())

# 4. Check duplicate Order IDs
print("\nDuplicate Order IDs:")
print(df["Order ID"].duplicated().sum())

# 5. Check negative sales
print("\nNegative Sales:")
print((df["Sales"] < 0).sum())

# 6. Check negative units
print("\nNegative Units:")
print((df["Units"] < 0).sum())

print("\nDATA QUALITY CHECK COMPLETED!")
