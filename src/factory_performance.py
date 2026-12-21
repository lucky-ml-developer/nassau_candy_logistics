
import pandas as pd

# Load route analysis dataset
df = pd.read_csv("processed/route_analysis.csv")

print("\nFACTORY PERFORMANCE ANALYSIS")
print("=" * 50)

# Check required columns
required_columns = [
    "Factory",
    "Total_Shipments",
    "Delayed_Shipments",
    "Efficiency_Score"
]

for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

# Group data by factory
factory_performance = df.groupby("Factory").agg(
    Total_Shipments=("Total_Shipments", "sum"),
    Delayed_Shipments=("Delayed_Shipments", "sum"),
    Average_Efficiency=("Efficiency_Score", "mean")
).reset_index()

# Calculate delay percentage
factory_performance["Delay_Percentage"] = (
    factory_performance["Delayed_Shipments"] /
    factory_performance["Total_Shipments"] * 100
)

# Sort factories by efficiency
factory_performance = factory_performance.sort_values(
    by="Average_Efficiency",
    ascending=False
)

# Display results
print("\nFactory Performance:")
print(factory_performance.to_string(index=False))

# Save results
factory_performance.to_csv(
    "processed/factory_performance_analysis.csv",
    index=False
)

print("\nAnalysis saved successfully!")