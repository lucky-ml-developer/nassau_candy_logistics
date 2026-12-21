
import pandas as pd
import numpy as np
from pathlib import Path

# =====================================================
# NASSAU CANDY DISTRIBUTOR
# FACTORY-TO-CUSTOMER ROUTE ANALYSIS
# =====================================================

# 1. PROJECT PATHS
BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = PROCESSED_DIR / "factory_mapped_dataset.csv"

# Delay threshold in days
DELAY_THRESHOLD = 5

# =====================================================
# 2. LOAD FACTORY MAPPED DATASET
# =====================================================

print("\nLOADING FACTORY MAPPED DATASET...")

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Dataset not found: {INPUT_FILE}\n"
        "Check the filename inside your processed folder."
    )

df = pd.read_csv(INPUT_FILE)

print("Original dataset shape:", df.shape)

# Clean column names
df.columns = df.columns.str.strip()

# =====================================================
# 3. CHECK REQUIRED COLUMNS
# =====================================================

required_columns = [
    "Factory",
    "State/Province"
]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(
            f"Required column '{column}' is missing. "
            f"Available columns: {list(df.columns)}"
        )

# Remove rows without route information
df = df.dropna(subset=["Factory", "State/Province"]).copy()

# Remove empty route values
df["Factory"] = df["Factory"].astype(str).str.strip()
df["State/Province"] = (
    df["State/Province"].astype(str).str.strip()
)

df = df[
    (df["Factory"] != "") &
    (df["State/Province"] != "")
].copy()

# =====================================================
# 4. CALCULATE SHIPPING LEAD TIME
# =====================================================

print("\nCALCULATING SHIPPING LEAD TIME...")

if "Lead Time" not in df.columns:

    if "Shipping Lead Time" in df.columns:
        df["Lead Time"] = pd.to_numeric(
            df["Shipping Lead Time"], errors="coerce"
        )

    elif "Ship Date" in df.columns and "Order Date" in df.columns:

        df["Order Date"] = pd.to_datetime(
            df["Order Date"], errors="coerce"
        )

        df["Ship Date"] = pd.to_datetime(
            df["Ship Date"], errors="coerce"
        )

        df["Lead Time"] = (
            df["Ship Date"] - df["Order Date"]
        ).dt.days

    else:
        raise ValueError(
            "Cannot calculate lead time. "
            "Required: Lead Time, Shipping Lead Time, "
            "or Order Date and Ship Date."
        )

else:
    df["Lead Time"] = pd.to_numeric(
        df["Lead Time"], errors="coerce"
    )

# Remove invalid and negative lead times
df = df.dropna(subset=["Lead Time"]).copy()

df = df[df["Lead Time"] >= 0].copy()

df["Lead Time"] = df["Lead Time"].astype(float)

print("Valid shipment records:", len(df))

# =====================================================
# 5. IDENTIFY ROUTES
# =====================================================

print("\nIDENTIFYING FACTORY-TO-CUSTOMER ROUTES...")

df["Route"] = (
    df["Factory"] + " -> " + df["State/Province"]
)

print("Total unique routes:", df["Route"].nunique())

# =====================================================
# 6. ROUTE PERFORMANCE ANALYSIS
# =====================================================

print("\nANALYZING ROUTE PERFORMANCE...")

group_columns = ["Factory", "State/Province"]

if "Order ID" in df.columns:

    route_analysis = df.groupby(group_columns).agg(
        Total_Shipments=("Order ID", "nunique"),
        Total_Records=("Order ID", "size"),
        Average_Lead_Time=("Lead Time", "mean"),
        Minimum_Lead_Time=("Lead Time", "min"),
        Maximum_Lead_Time=("Lead Time", "max"),
        Lead_Time_Std=("Lead Time", "std")
    ).reset_index()

else:

    route_analysis = df.groupby(group_columns).agg(
        Total_Shipments=("Lead Time", "size"),
        Total_Records=("Lead Time", "size"),
        Average_Lead_Time=("Lead Time", "mean"),
        Minimum_Lead_Time=("Lead Time", "min"),
        Maximum_Lead_Time=("Lead Time", "max"),
        Lead_Time_Std=("Lead Time", "std")
    ).reset_index()

# Replace missing standard deviation
route_analysis["Lead_Time_Std"] = (
    route_analysis["Lead_Time_Std"].fillna(0)
)

route_analysis["Route"] = (
    route_analysis["Factory"] +
    " -> " +
    route_analysis["State/Province"]
)

# =====================================================
# 7. DELAY ANALYSIS
# =====================================================

print("\nANALYZING SHIPPING DELAYS...")

df["Delayed"] = (
    df["Lead Time"] > DELAY_THRESHOLD
)

delay_analysis = df.groupby(group_columns).agg(
    Delayed_Shipments=("Delayed", "sum")
).reset_index()

route_analysis = route_analysis.merge(
    delay_analysis,
    on=group_columns,
    how="left"
)

route_analysis["Delayed_Shipments"] = (
    route_analysis["Delayed_Shipments"].fillna(0)
)

route_analysis["Delay_Percentage"] = (
    route_analysis["Delayed_Shipments"] /
    route_analysis["Total_Records"]
) * 100

# =====================================================
# 8. ROUTE EFFICIENCY SCORE
# =====================================================

print("\nCALCULATING ROUTE EFFICIENCY SCORE...")

def normalize(series):
    minimum = series.min()
    maximum = series.max()

    if maximum == minimum:
        return pd.Series(0.0, index=series.index)

    return (series - minimum) / (maximum - minimum)


# Lower lead time, delay percentage and variability
# indicate better route performance.

route_analysis["Efficiency_Score"] = (
    100 * (
        1 - (
            0.50 * normalize(
                route_analysis["Average_Lead_Time"]
            )
            +
            0.30 * normalize(
                route_analysis["Delay_Percentage"]
            )
            +
            0.20 * normalize(
                route_analysis["Lead_Time_Std"]
            )
        )
    )
)

route_analysis["Efficiency_Score"] = (
    route_analysis["Efficiency_Score"].round(2)
)

# Round numerical results
numeric_columns = [
    "Average_Lead_Time",
    "Minimum_Lead_Time",
    "Maximum_Lead_Time",
    "Lead_Time_Std",
    "Delay_Percentage"
]

route_analysis[numeric_columns] = (
    route_analysis[numeric_columns].round(2)
)

# =====================================================
# 9. FASTEST AND SLOWEST ROUTES
# =====================================================

print("\nTOP 10 FASTEST ROUTES")

fastest_routes = route_analysis.sort_values(
    by=["Average_Lead_Time", "Total_Shipments"],
    ascending=[True, False]
).head(10)

print(
    fastest_routes[
        [
            "Route",
            "Total_Shipments",
            "Average_Lead_Time",
            "Delay_Percentage",
            "Efficiency_Score"
        ]
    ].to_string(index=False)
)

print("\nTOP 10 SLOWEST ROUTES")

slowest_routes = route_analysis.sort_values(
    by="Average_Lead_Time",
    ascending=False
).head(10)

print(
    slowest_routes[
        [
            "Route",
            "Total_Shipments",
            "Average_Lead_Time",
            "Delay_Percentage",
            "Efficiency_Score"
        ]
    ].to_string(index=False)
)

# =====================================================
# 10. FACTORY PERFORMANCE
# =====================================================

print("\nFACTORY PERFORMANCE ANALYSIS")

factory_analysis = df.groupby("Factory").agg(
    Total_Shipments=(
        "Order ID", "nunique"
    ) if "Order ID" in df.columns else ("Lead Time", "size"),
    Average_Lead_Time=("Lead Time", "mean")
).reset_index()

factory_analysis["Average_Lead_Time"] = (
    factory_analysis["Average_Lead_Time"].round(2)
)

print(factory_analysis.to_string(index=False))

# =====================================================
# 11. SHIPPING MODE ANALYSIS
# =====================================================

if "Ship Mode" in df.columns:

    print("\nSHIPPING MODE PERFORMANCE")

    shipping_mode_analysis = df.groupby(
        "Ship Mode"
    ).agg(
        Total_Shipments=(
            "Order ID", "nunique"
        ) if "Order ID" in df.columns else ("Lead Time", "size"),
        Average_Lead_Time=("Lead Time", "mean"),
        Minimum_Lead_Time=("Lead Time", "min"),
        Maximum_Lead_Time=("Lead Time", "max"),
        Delayed_Shipments=("Delayed", "sum")
    ).reset_index()

    shipping_mode_analysis["Delay_Percentage"] = (
        shipping_mode_analysis["Delayed_Shipments"] /
        shipping_mode_analysis["Total_Shipments"]
    ) * 100

    shipping_mode_analysis = (
        shipping_mode_analysis.round(2)
    )

    print(shipping_mode_analysis.to_string(index=False))

    shipping_mode_analysis.to_csv(
        PROCESSED_DIR / "shipping_mode_analysis.csv",
        index=False
    )

# =====================================================
# 12. BOTTLENECK IDENTIFICATION
# =====================================================

print("\nIDENTIFYING ROUTE BOTTLENECKS...")

bottlenecks = route_analysis[
    route_analysis["Average_Lead_Time"] >
    route_analysis["Average_Lead_Time"].mean()
].sort_values(
    by="Average_Lead_Time",
    ascending=False
)

print(
    bottlenecks[
        [
            "Route",
            "Average_Lead_Time",
            "Delay_Percentage",
            "Total_Shipments"
        ]
    ].to_string(index=False)
)

# =====================================================
# 13. SAVE ALL RESULTS
# =====================================================

route_analysis.to_csv(
    PROCESSED_DIR / "route_analysis.csv",
    index=False
)

fastest_routes.to_csv(
    PROCESSED_DIR / "fastest_routes.csv",
    index=False
)

slowest_routes.to_csv(
    PROCESSED_DIR / "slowest_routes.csv",
    index=False
)

factory_analysis.to_csv(
    PROCESSED_DIR / "factory_performance.csv",
    index=False
)

bottlenecks.to_csv(
    PROCESSED_DIR / "route_bottlenecks.csv",
    index=False
)

# =====================================================
# 14. FINAL PROJECT SUMMARY
# =====================================================

print("\n" + "=" * 50)
print("ROUTE ANALYSIS COMPLETED SUCCESSFULLY!")
print("=" * 50)

print("Total valid records:", len(df))
print("Total factories:", df["Factory"].nunique())
print("Total unique routes:", route_analysis.shape[0])
print(
    "Average lead time:",
    round(df["Lead Time"].mean(), 2),
    "days"
)
print(
    "Total delayed shipments:",
    int(df["Delayed"].sum())
)

print("\nOUTPUT FILES SAVED IN:", PROCESSED_DIR)

print("1. route_analysis.csv")
print("2. fastest_routes.csv")
print("3. slowest_routes.csv")
print("4. factory_performance.csv")
print("5. shipping_mode_analysis.csv")
print("6. route_bottlenecks.csv")

print("\nPROJECT PHASE 3 COMPLETED!")
