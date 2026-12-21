
import pandas as pd
import matplotlib.pyplot as plt

print("\nSHIPPING MODE VISUALIZATION")
print("=" * 45)

# Load shipping mode dataset
df = pd.read_csv("processed/shipping_mode_analysis.csv")

# Standardize column names
df.columns = (
    df.columns.str.strip()
    .str.replace(" ", "_", regex=False)
)

# Check required columns
required = [
    "Ship_Mode",
    "Total_Shipments",
    "Average_Lead_Time"
]

for col in required:
    if col not in df.columns:
        raise ValueError(f"Missing column: {col}")

# Chart 1: Average lead time
plt.figure(figsize=(10, 6))

plt.bar(
    df["Ship_Mode"],
    df["Average_Lead_Time"]
)

plt.title("Average Lead Time by Shipping Mode")
plt.xlabel("Shipping Mode")
plt.ylabel("Average Lead Time")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig("processed/shipping_mode_lead_time.png")
plt.close()

print("Lead time chart saved.")

# Chart 2: Total shipments
plt.figure(figsize=(10, 6))

plt.bar(
    df["Ship_Mode"],
    df["Total_Shipments"]
)

plt.title("Total Shipments by Shipping Mode")
plt.xlabel("Shipping Mode")
plt.ylabel("Total Shipments")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig("processed/shipping_mode_volume.png")
plt.close()

print("Shipment volume chart saved.")

print("\nALL SHIPPING CHARTS GENERATED!")
