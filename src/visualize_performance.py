
import pandas as pd
import matplotlib.pyplot as plt

print("\nSHIPPING PERFORMANCE VISUALIZATION")
print("=" * 45)

# Load analysis files
factory_df = pd.read_csv(
    "processed/factory_performance_analysis.csv"
)

route_df = pd.read_csv(
    "processed/route_bottleneck_analysis.csv"
)

# Chart 1: Factory efficiency
plt.figure(figsize=(10, 6))

factory_df = factory_df.sort_values(
    "Average_Efficiency",
    ascending=False
)

plt.bar(
    factory_df["Factory"].astype(str),
    factory_df["Average_Efficiency"]
)

plt.title("Factory Efficiency Comparison")
plt.xlabel("Factory")
plt.ylabel("Average Efficiency Score")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig("processed/factory_efficiency.png")
plt.close()

print("Factory efficiency chart saved.")

# Chart 2: Slowest routes
slowest = route_df.nlargest(
    10, "Average_Lead_Time"
)

plt.figure(figsize=(12, 6))

plt.bar(
    slowest["Route"].astype(str),
    slowest["Average_Lead_Time"]
)

plt.title("Top 10 Slowest Shipping Routes")
plt.xlabel("Route")
plt.ylabel("Average Lead Time")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig("processed/slowest_routes_chart.png")
plt.close()

print("Slowest routes chart saved.")

# Chart 3: Route delay percentage
highest_delay = route_df.nlargest(
    10, "Delay_Percentage"
)

plt.figure(figsize=(12, 6))

plt.bar(
    highest_delay["Route"].astype(str),
    highest_delay["Delay_Percentage"]
)

plt.title("Top 10 Routes with Highest Delays")
plt.xlabel("Route")
plt.ylabel("Delay Percentage (%)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig("processed/route_delay_chart.png")
plt.close()

print("Route delay chart saved.")

print("\nALL VISUALIZATIONS COMPLETED!")