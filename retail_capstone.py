# ==========================================
# ISM2411 Capstone — Retail Analysis
# Author: Jhelani Smith
# Date: 12/6/26
# ==========================================

# BUSINESS QUESTIONS
# 1. Which customer segment made the most revenue?
# 2. How does revenue change each month?
# 3. Which product produces the most revenue?

# AI DISCLOSURE
# AI was used to troubleshoot and debug the code.

import pandas as pd
import matplotlib.pyplot as plt
import calendar

# ==========================================
# 1. LOAD DATA
# ==========================================

df = pd.read_csv("data/capstone_retail.csv")

print("\nOriginal Dataset Shape:")
print(df.shape)

# ==========================================
# 2. CLEAN DATA
# ==========================================

# Standardize column names by removing extra spaces,
# converting letters to lowercase, and replacing spaces
# with underscores. This makes column names consistent
# and easier to reference throughout the code.

df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

# Convert order dates into a consistent datetime format.
# errors="coerce" changes invalid dates into missing values
# so they can be identified and removed instead of causing errors.

df["order_date"] = pd.to_datetime(
    df["order_date"],
    errors="coerce",
    format="mixed"
)

# Count invalid dates before removing them.
# Rows without valid dates cannot be accurately included
# in monthly or quarterly revenue analysis.

invalid_dates = df["order_date"].isna().sum()
df = df.dropna(subset=["order_date"]).copy()

# Convert region values to strings and remove extra spaces.
# This prevents formatting differences from creating
# separate region categories during analysis.

df["region"] = df["region"].astype("string").str.strip()

# Replace blank or whitespace-only region values with missing values.
# This allows blank regions to be identified and handled properly.

df["region"] = df["region"].replace(r"^\s*$", pd.NA, regex=True)

# Count missing regions and remove those rows.
# Records without a region cannot be accurately included
# in the regional revenue comparison.

missing_regions = df["region"].isna().sum()
df = df.dropna(subset=["region"]).copy()

# Capitalize region names consistently so that variations
# such as "south" and "South" are treated as the same region.

df["region"] = df["region"].str.title()

# Remove dollar signs, commas, and extra spaces from unit prices.
# These characters can prevent prices from being recognized
# as numerical values needed for revenue calculations.

df["unit_price"] = (
    df["unit_price"].astype("string")
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)

# Convert cleaned prices into numeric values.
# Invalid price entries become missing values so they can be identified.

df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

# Count invalid prices and remove rows with missing or invalid prices.
# A valid unit price is necessary to calculate revenue accurately.

invalid_prices = df["unit_price"].isna().sum()
df = df.dropna(subset=["unit_price"]).copy()

# Identify negative prices and remove those records.
# Negative prices could distort the total revenue calculations
# and produce misleading results in the business analysis.

negative_prices = (df["unit_price"] < 0).sum()
df = df[df["unit_price"] >= 0].copy()

# Convert quantity sold into a numeric format.
# This is necessary because quantity must be numerical
# to calculate revenue by multiplying it by unit price.

df["quantity_sold"] = pd.to_numeric(
    df["quantity_sold"], errors="coerce"
)

# Identify placeholder quantities of 9999 and remove them.
# These values were treated as unrealistic placeholder entries
# rather than actual quantities sold.

placeholder_quantities = (df["quantity_sold"] == 9999).sum()
df = df[df["quantity_sold"] != 9999].copy()

# Count missing quantity values before filling them.
# Missing quantities need to be addressed so that valid sales
# records can still be included in the revenue calculations.

missing_quantities = df["quantity_sold"].isna().sum()

# Calculate the median quantity sold.
# The median is used because it is less affected by unusually
# large or small quantities than the average.

median_quantity = df["quantity_sold"].median()

# Replace missing quantities with the median quantity.
# This preserves records with missing quantities instead of
# removing them, while using a typical value from the dataset.

df["quantity_sold"] = df["quantity_sold"].fillna(median_quantity)

# Standardize product category names by removing extra spaces
# and capitalizing the words consistently.
# This prevents the same category from being counted separately
# because of differences in spelling or capitalization.

df["product_category"] = (
    df["product_category"].astype("string")
    .str.strip()
    .str.title()
)

# Correct inconsistent category names.
# These replacements ensure that misspelled categories are grouped
# with their correct categories during the revenue analysis.

df["product_category"] = df["product_category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})

# Standardize customer segment names by removing extra spaces
# and using consistent capitalization.
# This ensures that identical customer segments are grouped together
# when comparing their total revenue.

df["customer_segment"] = (
    df["customer_segment"].astype("string")
    .str.strip()
    .str.title()
)

# Identify duplicate records and count how many exist.
# Duplicate rows could cause the same sale to be counted more than once,
# which would incorrectly increase total revenue.

duplicates_removed = df.duplicated().sum()

# Remove duplicate records to prevent repeated sales
# from affecting the accuracy of the analysis.

df = df.drop_duplicates().copy()

# Display a summary of the cleaning process.
# These results show how many records were removed or corrected
# during cleaning and help document the changes made to the dataset.

print("\nCleaning Summary:")
print("Invalid dates removed:", invalid_dates)
print("Missing regions removed:", missing_regions)
print("Invalid prices identified:", invalid_prices)
print("Negative prices removed:", negative_prices)
print("Placeholder quantities removed:", placeholder_quantities)
print("Missing quantities filled:", missing_quantities)
print("Median quantity used:", median_quantity)
print("Duplicate rows removed:", duplicates_removed)

# ==========================================
# 3. DERIVED COLUMNS
# ==========================================

df["revenue"] = (
    df["unit_price"] * df["quantity_sold"]
).round(2)

df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter

# ==========================================
# 4. DESCRIPTIVE SUMMARY
# ==========================================

print("\n==========================================")
print("DESCRIPTIVE SUMMARY")
print("==========================================")

print("\nFinal Dataset Shape:")
print(df.shape)

print("\nTotal Revenue:")
print(f"${df['revenue'].sum():,.2f}")

print("\nRevenue by Region:")
print(
    df.groupby("region")["revenue"]
    .sum().sort_values(ascending=False).round(2)
)

print("\nRevenue by Product Category:")
print(
    df.groupby("product_category")["revenue"]
    .sum().sort_values(ascending=False).round(2)
)

print("\nRevenue by Customer Segment:")
print(
    df.groupby("customer_segment")["revenue"]
    .sum().sort_values(ascending=False).round(2)
)

print("\nRevenue by Quarter:")
print(
    df.groupby("quarter")["revenue"]
    .sum().sort_index().round(2)
)

# ==========================================
# 5. BUSINESS QUESTION 1
# Which customer segment made the most revenue?
# ==========================================

segment_revenue = (
    df.groupby("customer_segment")["revenue"]
    .sum().sort_values(ascending=False)
)

print("\n==========================================")
print("BUSINESS QUESTION 1")
print("Which customer segment made the most revenue?")
print("==========================================")

print(segment_revenue.round(2))

# Graph 1: The corporate customer segment brings in the most revenue and home office brings in the least.

plt.figure(figsize=(9, 6))
segment_revenue.plot(
    kind="bar",
    title="Revenue by Customer Segment",
    xlabel="Customer Segment",
    ylabel="Total Revenue"
)

plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("customer_segment_revenue.png")
plt.show()

# ==========================================
# 6. BUSINESS QUESTION 2
# How does revenue change each month?
# ==========================================

monthly_revenue = (
    df.groupby("month")["revenue"]
    .sum().sort_index()
)

monthly_revenue.index = [
    calendar.month_name[month]
    for month in monthly_revenue.index
]

print("\n==========================================")
print("BUSINESS QUESTION 2")
print("How does revenue change each month?")
print("==========================================")

print(monthly_revenue.round(2))

# Graph 2: The revenue has an overall positive upwards trend over time.

plt.figure(figsize=(10, 6))
monthly_revenue.plot(
    kind="line",
    marker="o",
    title="Monthly Revenue Trend",
    xlabel="Month",
    ylabel="Total Revenue"
)

plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig("monthly_revenue_graph.png")
plt.show()

# ==========================================
# 7. BUSINESS QUESTION 3
# Which product produces the most revenue?
# ==========================================

product_revenue = (
    df.groupby("product_category")["revenue"]
    .sum().sort_values(ascending=False)
)

print("\n==========================================")
print("BUSINESS QUESTION 3")
print("Which product produces the most revenue?")
print("==========================================")

print(product_revenue.round(2))

# Graph 3: Electronics is the highest-ranking product in generating revenue and toys are the lowest.

plt.figure(figsize=(10, 6))
product_revenue.plot(
    kind="bar",
    title="Revenue by Product Category",
    xlabel="Product Category",
    ylabel="Total Revenue"
)

plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("product_revenue_ranking.png")
plt.show()

# ==========================================
# 8. SAVE CLEAN DATA
# ==========================================

df.to_csv("capstone_retail_final.csv", index=False)

print("\n==========================================")
print("PROJECT COMPLETE")
print("==========================================")

print("Cleaned dataset saved as: capstone_retail_final.csv")
print("\nFinal Dataset Shape:")
print(df.shape)
print(f"\nTotal Revenue: ${df['revenue'].sum():,.2f}")

print("\nGraphs saved:")
print("1. customer_segment_revenue.png")
print("2. monthly_revenue_graph.png")
print("3. product_revenue_ranking.png")

