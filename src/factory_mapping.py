
import pandas as pd

# Load cleaned dataset
df = pd.read_csv("processed/cleaned_dataset.csv")

# Product to factory mapping
product_factory = {
    "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
    "Wonka Bar -Scrumdiddlyumptious": "Lot's O' Nuts",
    "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",
    "Laffy Taffy": "Sugar Shack",
    "SweeTARTS": "Sugar Shack",
    "Nerds": "Sugar Shack",
    "Fun Dip": "Sugar Shack",
    "Fizzy Lifting Drinks": "Sugar Shack",
    "Everlasting Gobstopper": "Secret Factory",
    "Hair Toffee": "The Other Factory",
    "Lickable Wallpaper": "Secret Factory",
    "Wonka Gum": "Secret Factory",
    "Kazookles": "The Other Factory"
}

# Factory coordinates
factory_coordinates = {
    "Lot's O' Nuts": (32.881893, -111.768036),
    "Wicked Choccy's": (32.076176, -81.088371),
    "Sugar Shack": (48.119140, -96.181150),
    "Secret Factory": (41.446333, -90.565487),
    "The Other Factory": (35.117500, -89.971107)
}

# Assign factory
df["Factory"] = df["Product Name"].map(product_factory)

# Assign coordinates
df["Factory Latitude"] = df["Factory"].map(
    lambda x: factory_coordinates.get(x, (None, None))[0]
)

df["Factory Longitude"] = df["Factory"].map(
    lambda x: factory_coordinates.get(x, (None, None))[1]
)

# Check unmapped products
print("Unmapped products:")
print(df.loc[df["Factory"].isna(), "Product Name"].unique())

print("\nFactory distribution:")
print(df["Factory"].value_counts(dropna=False))

# Save mapped dataset
df.to_csv("processed/factory_mapped_dataset.csv", index=False)

print("\nFactory mapping completed!")
print("Final dataset shape:", df.shape)
