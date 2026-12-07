"""
ISM2411 Capstone Accounting Analysis
Author: Alan Aptekar
Date:   12/06/26

Business Questions:
  1. How does spending compare from the beginning to the end of the year?
  2. Which department spends the most on transactions?
  3. What company has the most transactions and how much do they spend?

AI Disclosure: Used AI to look over maplotlib code.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/capstone_accounting.csv")

print("Original shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

# CLEAN SECTION

# Standardize column names so they are easier to reference in Python
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Convert invoice dates into datetime format
# Invalid dates become NaT so they can be identified and handled
df["invoice_date"] = pd.to_datetime(
    df["invoice_date"], format="mixed", errors="coerce"
)

# Remove invoices without valid dates because they cannot
# be accurately included in time-based spending analysis
df = df.dropna(subset=["invoice_date"])

# Convert amounts from text into numbers
# Removing dollar signs and commas allows financial calculations
df["amount"] = (
    df["amount"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .pipe(pd.to_numeric, errors="coerce")
)

# Preserve negative amounts because they represent credit memos
# and are important when calculating actual company spending

# Standardize expense categories by removing extra spaces
# and correcting inconsistent capitalization
df["expense_category"] = (
    df["expense_category"].str.strip().str.title()
)

# Correct misspelled expense categories so they are grouped correctly
df["expense_category"] = df["expense_category"].replace({
    "Sofware": "Software",
    "Office Suplies": "Office Supplies"
})

# Standardize department names and payment terms
df["department"] = df["department"].str.strip().str.title()
df["payment_terms"] = df["payment_terms"].str.strip().str.title()

# Fill missing departments with Unknown instead of guessing
# which department an invoice belongs to
df["department"] = df["department"].fillna("Unknown")

# Convert days to pay into numeric values
# The value 9999 is an impossible placeholder, not a real payment period
df["days_to_pay"] = pd.to_numeric(
    df["days_to_pay"], errors="coerce"
)
df.loc[df["days_to_pay"] == 9999, "days_to_pay"] = pd.NA

# Remove duplicate invoices because each invoice number
# should represent only one vendor invoice
df = df.drop_duplicates(subset=["invoice_number"])

# DERIVED DATA SECTION

# Extract the year and month for spending analysis
df["year"] = df["invoice_date"].dt.year
df["month"] = df["invoice_date"].dt.month

# Calculate the number of days allowed by payment terms
df["allowed_days"] = (
    df["payment_terms"].str.extract(r"(\d+)").astype(float)
)

# Identify invoices paid later than their payment terms
df["late_payment"] = (
    df["days_to_pay"] > df["allowed_days"]
)

# DESCRIPTIVE SUMMARY 

# Display descriptive statistics for the cleaned accounting data
# This helps identify typical invoice amounts and payment times
print("\nDescriptive stats (clean):")
print(df.describe())

# Summarize total invoice amounts by expense category
# This shows how much money is associated with each type of expense
print("\nAmount by expense category:")
print(
    df.groupby("expense_category")["amount"]
    .sum()
    .sort_values(ascending=False)
)

# Summarize total spending by department
# This organizes invoice amounts by the department responsible
print("\nAmount by department:")
print(
    df.groupby("department")["amount"]
    .sum()
    .sort_values(ascending=False)
)

# Summarize average payment time by vendor
# This provides an overview of how long vendors take to get paid
print("\nAverage days to pay by vendor:")
print(
    df.groupby("vendor")["days_to_pay"]
    .mean()
    .sort_values(ascending=False)
)

# Business Question #1

#   1. How does spending compare from the beginning to the end of the year?

import matplotlib.pyplot as plt
import os

# Create charts folder if it does not exist
os.makedirs("charts", exist_ok=True)

monthly_spending = df.groupby(
    df["invoice_date"].dt.month
)["amount"].sum()

plt.figure(figsize=(10, 6))

monthly_spending.plot(kind="bar")

plt.title("Company Spending Throughout the Year")
plt.xlabel("Month")
plt.ylabel("Total Spending (Millions of $)")
plt.xticks(
    range(12),
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    rotation=0
)

plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig("charts/q5_monthly_spending.png")
plt.show()

# January drove $2,827,956.19 in spending, which is 71.00% above the monthly average.
# December drove $2,413,923.74 in spending, which is 45.96% above the monthly average.
# January and December had the highest spending, possibly due to companies following
# fiscal calendars.

# Business Question #2

# 2. Which department spends the most on transactions?

department_spending = (
    df.groupby("department")["amount"]
    .sum()
    .sort_values(ascending=True)
)

plt.figure(figsize=(10, 6))

department_spending.plot(kind="barh")

plt.title("Total Spending by Department")
plt.xlabel("Total Spending (Millions of $)")
plt.ylabel("Department")

plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig("charts/q6_department_spending.png")
plt.show()

# The Information Technology department drove $4,887,065.74 in spending, which is 72.38% above the average.
# Marketing drove $3,806,555.76 in spending, which is 34.26% above the average.
# Information Technology had the highest spending, likely due to the high costs of software and hardware.

# Business Question #3

# 3. Which vendors have the most transactions?

vendor_transactions = (
    df.groupby("vendor")
    .agg(
        transaction_count=("invoice_number", "count"),
        total_spending=("amount", "sum")
    )
    .sort_values("transaction_count", ascending=False)
    .head(10)
    .sort_values("transaction_count", ascending=True)
)

plt.figure(figsize=(11, 7))

bars = plt.barh(
    vendor_transactions.index,
    vendor_transactions["transaction_count"]
)

plt.title("Top 10 Companies by Number of Transactions")
plt.xlabel("Number of Transactions")
plt.ylabel("Company")

# Display total spending next to each company's transaction count
for bar, spending in zip(
    bars, vendor_transactions["total_spending"]
):
    plt.text(
        bar.get_width() + 0.5,
        bar.get_y() + bar.get_height() / 2,
        f"${spending:,.2f}",
        va="center",
        fontsize=8
    )

plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig("charts/q7_vendor_transactions.png")
plt.show()
# Suncoast Travel Group had 451 transactions, which is 46.73% above the company average.
# Skyway Air Partners had 446 transactions, which is 45.10% above the company average.
# Suncoast Travel Group drove $573,274.68 in spending, while Skyway Air Partners drove $578,485.24.
# Despite having the most transactions, Suncoast ranked 10th and Skyway ranked 9th in total company spending.

# CLEAN DATA CHECK

print("Clean shape:", df.shape)
print(df.head())
print(df.isnull().sum())
print(df.describe())

# Save the cleaned accounting database
df.to_csv("data/clean_data.csv", index=False)

print("Cleaned data saved to 'data/clean_data.csv'")