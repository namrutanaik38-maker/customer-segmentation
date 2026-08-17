import pandas as pd
import numpy as np
import matplotlib

matplotlib.use('Agg')

import matplotlib.pyplot as plt
import seaborn as sns
import json
from pathlib import Path

# -----------------------------
# Project paths
# -----------------------------
BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
CHARTS_DIR = BASE / "charts"
DASHBOARD_DIR = BASE / "dashboard"

# Create folders if they don't exist
CHARTS_DIR.mkdir(exist_ok=True)
DASHBOARD_DIR.mkdir(exist_ok=True)

# -----------------------------
# Visualization settings
# -----------------------------
sns.set_style("whitegrid")
plt.rcParams["figure.figsize"] = (10, 6)

# -----------------------------
# Load data
# -----------------------------
sales_file = DATA_DIR / "sales_data_raw.csv"
customers_file = DATA_DIR / "customers.csv"

df = pd.read_csv(
    sales_file,
    parse_dates=["OrderDate"]
)

customers = pd.read_csv(
    customers_file,
    parse_dates=["SignupDate"]
)

print("Sales data loaded:", len(df))
print("Customer data loaded:", len(customers))

# -----------------------------
# Data Cleaning
# -----------------------------
df = df.drop_duplicates(subset=["OrderID"])

df = df[df["Quantity"] > 0]

df["Discount"] = df["Discount"].fillna(0)

# -----------------------------
# RFM Analysis
# -----------------------------
snapshot_date = df["OrderDate"].max() + pd.Timedelta(days=1)

rfm = df.groupby("CustomerID").agg(
    Recency=(
        "OrderDate",
        lambda x: (snapshot_date - x.max()).days
    ),
    Frequency=(
        "OrderID",
        "nunique"
    ),
    Monetary=(
        "Sales",
        "sum"
    )
).reset_index()

# -----------------------------
# RFM Scoring
# -----------------------------
# Recency: lower is better
rfm["R_Score"] = pd.qcut(
    rfm["Recency"],
    5,
    labels=[5, 4, 3, 2, 1],
    duplicates="drop"
).astype(int)

# Frequency: higher is better
rfm["F_Score"] = pd.qcut(
    rfm["Frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5],
    duplicates="drop"
).astype(int)

# Monetary: higher is better
rfm["M_Score"] = pd.qcut(
    rfm["Monetary"],
    5,
    labels=[1, 2, 3, 4, 5],
    duplicates="drop"
).astype(int)

rfm["RFM_Score"] = (
    rfm["R_Score"]
    + rfm["F_Score"]
    + rfm["M_Score"]
)

# -----------------------------
# Customer Segmentation
# -----------------------------
def segment_label(row):

    r = row["R_Score"]
    f = row["F_Score"]
    m = row["M_Score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif r >= 3 and f >= 3:
        return "Loyal Customers"

    elif r >= 4 and f <= 2:
        return "New Customers"

    elif r <= 2 and f >= 3:
        return "At Risk"

    elif r <= 2 and f <= 2 and m <= 2:
        return "Lost"

    else:
        return "Needs Attention"


rfm["Segment"] = rfm.apply(
    segment_label,
    axis=1
)

# -----------------------------
# Merge customer information
# -----------------------------
customer_columns = [
    "CustomerID",
    "CustomerName",
    "Age",
    "Gender",
    "Region"
]

# Add optional customer segment/type column if available
if "CustomerSegmentType" in customers.columns:
    customer_columns.append("CustomerSegmentType")
elif "Segment" in customers.columns:
    customer_columns.append("Segment")

customer_info = customers[customer_columns].copy()

rfm = rfm.merge(
    customer_info,
    on="CustomerID",
    how="left"
)

# Avoid naming conflict
if "Segment_x" in rfm.columns:
    rfm.rename(
        columns={"Segment_x": "Segment"},
        inplace=True
    )

if "Segment_y" in rfm.columns:
    rfm.rename(
        columns={"Segment_y": "CustomerType"},
        inplace=True
    )

# -----------------------------
# Save RFM results
# -----------------------------
rfm_file = DATA_DIR / "rfm_segments.csv"

rfm.to_csv(
    rfm_file,
    index=False
)

print("RFM file created:", rfm_file)

# -----------------------------
# Segment Summary
# -----------------------------
seg_summary = rfm.groupby("Segment").agg(
    Customers=("CustomerID", "count"),
    AvgRecency=("Recency", "mean"),
    AvgFrequency=("Frequency", "mean"),
    AvgMonetary=("Monetary", "mean"),
    TotalRevenue=("Monetary", "sum")
).reset_index()

seg_summary = seg_summary.sort_values(
    "TotalRevenue",
    ascending=False
)

print("\nCustomer Segment Summary:")
print(seg_summary)

# -----------------------------
# Chart 1: Customer Count
# -----------------------------
plt.figure()

order = (
    seg_summary
    .sort_values("Customers", ascending=False)["Segment"]
)

sns.countplot(
    data=rfm,
    y="Segment",
    order=order,
    hue="Segment",
    palette="viridis",
    legend=False
)

plt.title("Customer Count by Segment")
plt.xlabel("Number of Customers")
plt.ylabel("Customer Segment")

plt.tight_layout()

plt.savefig(
    CHARTS_DIR / "segment_counts.png",
    dpi=140
)

plt.close()

# -----------------------------
# Chart 2: Revenue by Segment
# -----------------------------
plt.figure()

sns.barplot(
    data=seg_summary,
    x="TotalRevenue",
    y="Segment",
    hue="Segment",
    palette="magma",
    legend=False
)

plt.title("Total Revenue by Segment")
plt.xlabel("Revenue (Rs.)")
plt.ylabel("Customer Segment")

plt.tight_layout()

plt.savefig(
    CHARTS_DIR / "segment_revenue.png",
    dpi=140
)

plt.close()

# -----------------------------
# Chart 3: RFM Scatter
# -----------------------------
plt.figure()

max_monetary = rfm["Monetary"].max()

if max_monetary > 0:
    bubble_size = (
        rfm["Monetary"]
        / max_monetary
        * 300
        + 10
    )
else:
    bubble_size = 50

plt.scatter(
    rfm["Recency"],
    rfm["Frequency"],
    c=rfm["RFM_Score"],
    cmap="coolwarm",
    s=bubble_size,
    alpha=0.7
)

plt.xlabel("Recency (days since last order)")
plt.ylabel("Frequency (number of orders)")
plt.title("Customer RFM Scatter")

plt.colorbar(
    label="RFM Score"
)

plt.tight_layout()

plt.savefig(
    CHARTS_DIR / "rfm_scatter.png",
    dpi=140
)

plt.close()

# -----------------------------
# Chart 4: Monetary Distribution
# -----------------------------
plt.figure()

sns.boxplot(
    data=rfm,
    x="Segment",
    y="Monetary",
    hue="Segment",
    palette="Set2",
    legend=False
)

plt.xticks(rotation=30)

plt.title("Monetary Value Distribution by Segment")
plt.xlabel("Customer Segment")
plt.ylabel("Total Spend (Rs.)")

plt.tight_layout()

plt.savefig(
    CHARTS_DIR / "segment_monetary_box.png",
    dpi=140
)

plt.close()

# -----------------------------
# Chart 5: Segment by Region
# -----------------------------
region_seg = (
    rfm.groupby(
        ["Region", "Segment"]
    )
    .size()
    .reset_index(name="Count")
)

pivot = (
    region_seg
    .pivot(
        index="Region",
        columns="Segment",
        values="Count"
    )
    .fillna(0)
)

plt.figure(figsize=(11, 6))

pivot.plot(
    kind="bar",
    stacked=True,
    colormap="tab10",
    ax=plt.gca()
)

plt.title("Customer Segment Distribution by Region")
plt.ylabel("Number of Customers")
plt.xlabel("Region")

plt.xticks(rotation=0)

plt.tight_layout()

plt.savefig(
    CHARTS_DIR / "segment_by_region.png",
    dpi=140
)

plt.close()

# -----------------------------
# Dashboard Data
# -----------------------------
dashboard_data = {
    "seg_summary":
        seg_summary.round(1).to_dict(
            orient="records"
        ),

    "region_segment":
        region_seg.to_dict(
            orient="records"
        ),

    "rfm_scatter":
        rfm[
            [
                "CustomerID",
                "Recency",
                "Frequency",
                "Monetary",
                "RFM_Score",
                "Segment"
            ]
        ].to_dict(
            orient="records"
        ),

    "total_customers":
        int(len(rfm)),

    "total_revenue":
        float(rfm["Monetary"].sum())
}

# -----------------------------
# Save dashboard JSON
# -----------------------------
dashboard_file = DASHBOARD_DIR / "data.json"

with open(
    dashboard_file,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        dashboard_data,
        f,
        indent=2,
        default=str
    )

# -----------------------------
# Final Output
# -----------------------------
print("\n===================================")
print("CUSTOMER SEGMENTATION COMPLETED")
print("===================================")

print(
    "Total customers segmented:",
    len(rfm)
)

print(
    "Total revenue:",
    round(rfm["Monetary"].sum(), 2)
)

print(
    "RFM file:",
    rfm_file
)

print(
    "Dashboard data:",
    dashboard_file
)

print(
    "Charts saved in:",
    CHARTS_DIR
)

print("\nProject completed successfully!")