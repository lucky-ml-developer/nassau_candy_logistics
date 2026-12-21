
import pandas as pd

# Load dataset
df = pd.read_csv("processed/route_analysis.csv")

print("\nROUTE BOTTLENECK ANALYSIS")
print("=" * 50)

# Group data route-wise
route_analysis = df.groupby("Route").agg(
    Total_Shipments=("Total_Shipments", "sum"),
    Delayed_Shipments=("Delayed_Shipments", "sum"),
    Average_Lead_Time=("Average_Lead_Time", "mean"),
    Maximum_Lead_Time=("Maximum_Lead_Time", "max"),
    Average_Efficiency=("Efficiency_Score", "mean")
).reset_index()

# Calculate delay percentage
route_analysis["Delay_Percentage"] = (
    route_analysis["Delayed_Shipments"] /
    route_analysis["Total_Shipments"].replace(0, float("nan"))
) * 100

# Find slowest routes
slowest_routes = route_analysis.sort_values(
    by="Average_Lead_Time",
    ascending=False
)

# Find routes with highest delays
highest_delay_routes = route_analysis.sort_values(
    by="Delay_Percentage",
    ascending=False
)

# Display results
print("\nTOP 10 SLOWEST ROUTES")
print(slowest_routes.head(10).to_string(index=False))

print("\nTOP 10 ROUTES WITH HIGHEST DELAYS")
print(highest_delay_routes.head(10).to_string(index=False))

# Save results
route_analysis.to_csv(
    "processed/route_bottleneck_analysis.csv",
    index=False
)

print("\nAnalysis saved successfully!")