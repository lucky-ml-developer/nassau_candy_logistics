
import pandas as pd

# Load original dataset
df = pd.read_csv(
    "data/sample_dataset.csv",
    sep="\t"
)

print("Original dataset:", df.shape)

# Remove completely duplicated rows
df = df.drop_duplicates()

# Convert date columns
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

# Calculate lead time
df["Lead Time"] = (
    df["Ship Date"] - df["Order Date"]
).dt.days

# Save processed dataset
df.to_csv(
    "processed/cleaned_dataset.csv",
    index=False
)

print("Cleaned dataset:", df.shape)
print("Dataset saved successfully!")
