
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# 1. LOAD DATASET
# ==========================================

print("\nSHIPPING MODE PERFORMANCE ANALYSIS")
print("=" * 55)

data_path = Path("processed/cleaned_dataset.csv")

if not data_path.exists():
    raise FileNotFoundError(
        f"Dataset not found: {data_path}"
    )

df = pd.read_csv(data_path)

# Clean column names
df.columns = df.columns.str.strip()

print("\nDataset loaded successfully!")
print("Total records:", len(df))
print("Available columns:", df.columns.tolist())


# ==========================================
# 2. IDENTIFY REQUIRED COLUMNS
# ==========================================

def find_column(dataframe, possible_names):

    for column in dataframe.columns:
        normalized = (
            column.lower()
            .replace("_", "")
            .replace(" ", "")
            .replace("-", "")
        )

        if normalized in possible_names:
            return column

    return None


ship_mode_col = find_column(
    df,
    ["shipmode"]
)

lead_time_col = find_column(
    df,
    [
        "leadtime",
        "leadtimeindays",
        "deliverytime",
        "deliverydays"
    ]
)

order_date_col = find_column(
    df,
    ["orderdate"]
)

ship_date_col = find_column(
    df,
    ["shipdate"]
)


# ==========================================
# 3. VALIDATE REQUIRED COLUMNS
# ==========================================

if ship_mode_col is None:
    raise ValueError(
        "Ship Mode column not found!"
    )

# Calculate lead time from dates if necessary
if lead_time_col is None:

    if order_date_col and ship_date_col:

        df[order_date_col] = pd.to_datetime(
            df[order_date_col],
            errors="coerce"
        )

        df[ship_date_col] = pd.to_datetime(
            df[ship_date_col],
            errors="coerce"
        )

        df["Calculated_Lead_Time"] = (
            df[ship_date_col] - df[order_date_col]
        ).dt.days

        lead_time_col = "Calculated_Lead_Time"

    else:
        raise ValueError(
            "No Lead Time column or valid date columns found!"
        )


print("\nDetected columns:")
print("Ship Mode:", ship_mode_col)
print("Lead Time:", lead_time_col)


# ==========================================
# 4. DATA CLEANING
# ==========================================

df[lead_time_col] = pd.to_numeric(
    df[lead_time_col],
    errors="coerce"
)

df = df.dropna(
    subset=[ship_mode_col, lead_time_col]
)

df = df[
    df[lead_time_col] >= 0
]

print("\nCleaned records:", len(df))


# ==========================================
# 5. SHIPPING MODE ANALYSIS
# ==========================================

summary = df.groupby(ship_mode_col).agg(

    Total_Shipments=(
        lead_time_col,
        "count"
    ),

    Average_Lead_Time=(
        lead_time_col,
        "mean"
    ),

    Minimum_Lead_Time=(
        lead_time_col,
        "min"
    ),

    Maximum_Lead_Time=(
        lead_time_col,
        "max"
    )

).reset_index()

summary = summary.rename(
    columns={ship_mode_col: "Ship Mode"}
)

summary["Average_Lead_Time"] = (
    summary["Average_Lead_Time"].round(2)
)

summary = summary.sort_values(
    by="Average_Lead_Time"
)


# ==========================================
# 6. DISPLAY RESULTS
# ==========================================

print("\nSHIPPING MODE SUMMARY")
print("=" * 55)

print(
    summary.to_string(index=False)
)

print("\nFastest Shipping Mode:")

fastest_mode = summary.iloc[0]

print(
    fastest_mode["Ship Mode"],
    "- Average Lead Time:",
    fastest_mode["Average_Lead_Time"]
)


# ==========================================
# 7. SAVE ANALYSIS
# ==========================================

output_dir = Path("processed")
output_dir.mkdir(exist_ok=True)

summary.to_csv(
    output_dir / "shipping_mode_summary.csv",
    index=False
)

print("\nSummary CSV saved successfully!")


# ==========================================
# 8. VISUALIZATION
# ==========================================

plt.figure(figsize=(10, 6))

plt.bar(
    summary["Ship Mode"],
    summary["Average_Lead_Time"]
)

plt.title(
    "Average Lead Time by Shipping Mode"
)

plt.xlabel("Shipping Mode")

plt.ylabel("Average Lead Time (Days)")

plt.xticks(rotation=20)

plt.tight_layout()

plt.savefig(
    output_dir / "shipping_mode_performance.png",
    dpi=300
)

plt.show()


# ==========================================
# 9. FINAL STATUS
# ==========================================

print("\n" + "=" * 55)
print("SHIPPING MODE ANALYSIS COMPLETED")
print("=" * 55)

print("Generated files:")
print("1. processed/shipping_mode_summary.csv")
print("2. processed/shipping_mode_performance.png")