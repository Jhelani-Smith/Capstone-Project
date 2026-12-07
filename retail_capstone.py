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

df = pd.read_csv("capstone_retail.csv")

print("\nOriginal Dataset Shape:")
print(df.shape)

# ==========================================
# 2. CLEAN DATA
# ==========================================

df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

df["order_date"] = pd.to_datetime(
    df["order_date"],
    errors="coerce",
    format="mixed"
)

invalid_dates = df["order_date"].isna().sum()
df = df.dropna(subset=["order_date"]).copy()

df["region"] = df["region"].astype("string").str.strip()
df["region"] = df["region"].replace(r"^\s*$", pd.NA, regex=True)

missing_regions = df["region"].isna().sum()
df = df.dropna(subset=["region"]).copy()
df["region"] = df["region"].str.title()

df["unit_price"] = (
    df["unit_price"].astype("string")
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)

df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

invalid_prices = df["unit_price"].isna().sum()
df = df.dropna(subset=["unit_price"]).copy()

negative_prices = (df["unit_price"] < 0).sum()
df = df[df["unit_price"] >= 0].copy()

df["quantity_sold"] = pd.to_numeric(
    df["quantity_sold"], errors="coerce"
)

placeholder_quantities = (df["quantity_sold"] == 9999).sum()
df = df[df["quantity_sold"] != 9999].copy()

missing_quantities = df["quantity_sold"].isna().sum()
median_quantity = df["quantity_sold"].median()

df["quantity_sold"] = df["quantity_sold"].fillna(median_quantity)

df["product_category"] = (
    df["product_category"].astype("string")
    .str.strip()
    .str.title()
)

df["product_category"] = df["product_category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})

df["customer_segment"] = (
    df["customer_segment"].astype("string")
    .str.strip()
    .str.title()
)

duplicates_removed = df.duplicated().sum()
df = df.drop_duplicates().copy()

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

