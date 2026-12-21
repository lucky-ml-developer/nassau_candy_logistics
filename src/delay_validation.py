
import pandas as pd

# Load original dataset
df = pd.read_csv("processed/cleaned_dataset.csv")

print("\nSHIPMENT DELAY VALIDATION")
print("=" * 45)

# Display available columns
print("\nAvailable Columns:")
print(df.columns.tolist())

# Check dataset size
print("\nTotal Records:", len(df))

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Display possible delay-related columns
delay_columns = [
    col for col in df.columns
    if "delay" in col.lower()
]

print("\nDelay Related Columns:")
print(delay_columns)

# Display sample records
print("\nSample Data:")
print(df[delay_columns].head(10).to_string(index=False)
      if delay_columns else "No delay columns found.")

print("\nVALIDATION COMPLETED")