"""
data_cleaning.py
-----------------
Optional cleaning step mentioned in the task brief.
Loads Superstore_Sales.csv, checks for issues, and saves a clean version.
"""
import pandas as pd

df = pd.read_csv("Superstore_Sales.csv")
print("=== BEFORE CLEANING ===")
print(f"Shape      : {df.shape}")
print(f"Nulls      :\n{df.isnull().sum()}")
print(f"Dtypes     :\n{df.dtypes}\n")

# 1. Parse Order_Date to datetime
df["Order_Date"] = pd.to_datetime(df["Order_Date"])

# 2. Extract Month-Year (as the brief asks)
df["Month_Year"] = df["Order_Date"].dt.to_period("M").astype(str)
df["Year"]       = df["Order_Date"].dt.year
df["Month"]      = df["Order_Date"].dt.month
df["Month_Name"] = df["Order_Date"].dt.strftime("%b %Y")

# 3. Round financial columns to 2 decimal places
df["Sales"]  = df["Sales"].round(2)
df["Profit"] = df["Profit"].round(2)

# 4. Add Profit Margin % column
df["Margin_Pct"] = (df["Profit"] / df["Sales"] * 100).round(1)

# 5. Drop any duplicate rows
before = len(df)
df.drop_duplicates(inplace=True)
print(f"Duplicates removed: {before - len(df)}")

print(f"\n=== AFTER CLEANING ===")
print(f"Shape : {df.shape}")
print(f"New columns: Month_Year, Year, Month, Month_Name, Margin_Pct")
print(f"\nSample:\n{df[['Order_Date','Month_Year','Region','Category','Sales','Profit','Margin_Pct']].head(4).to_string(index=False)}")

df.to_csv("Superstore_Sales_Clean.csv", index=False)
print("\nSaved Superstore_Sales_Clean.csv")
