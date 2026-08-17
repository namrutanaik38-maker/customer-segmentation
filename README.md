# 🧩 Customer Segmentation Analysis
**Kinetrexa Software Pvt. Ltd. — Data Analytics Internship (Task 2)**
Applicant: Namruta J N | Application ID: KTS020260717312

## Overview
Segments customers using **RFM analysis** (Recency, Frequency, Monetary) to identify valuable customer groups — Champions, Loyal Customers, At Risk, Needs Attention, Lost, and New Customers — for targeted marketing strategies.

## Project Structure
```
customer_segmentation/
├── data/
│   ├── sales_data_raw.csv
│   ├── customers.csv
│   └── rfm_segments.csv          # Final scored & labeled customer segments
├── notebooks/
│   └── Customer_Segmentation_Analysis.ipynb
├── charts/                       # Exported PNG charts
├── dashboard/
│   ├── index.html                # Interactive dashboard (Chart.js)
│   └── data.json
├── analysis.py                   # Full pipeline script
└── README.md
```

## Methodology
1. **Data Cleaning** — dedupe orders, remove invalid quantities, fill missing discounts.
2. **RFM Metrics** — Recency (days since last order), Frequency (# distinct orders), Monetary (total spend) per customer.
3. **RFM Scoring** — each metric scored 1–5 via quantile binning.
4. **Segment Labeling** — rule-based mapping of R/F/M scores to 6 business-friendly segments.
5. **Visualization & Recommendations** — segment sizes, revenue contribution, RFM scatter, regional distribution.

## Segments Identified
| Segment | Description |
|---|---|
| Champions | Most recent, frequent, highest spenders |
| Loyal Customers | Regular, consistent buyers |
| At Risk | Were frequent, haven't bought recently |
| Needs Attention | Mid-tier engagement across the board |
| Lost | Low recency, frequency, and spend |
| New Customers | Recent first-time buyers |

## How to Run
```bash
pip install pandas numpy matplotlib seaborn
python analysis.py          # regenerates rfm_segments.csv, charts, and dashboard/data.json
jupyter notebook notebooks/Customer_Segmentation_Analysis.ipynb
```
Open `dashboard/index.html` directly in a browser to explore the interactive dashboard.

## Deployment (per submission guidelines)
1. `git init && git add . && git commit -m "Customer Segmentation Analysis"`
2. Push to a **public GitHub repository**.
3. Deploy the `dashboard/` folder to **Vercel** or **Netlify**.
4. Submit the GitHub repo link, live URL, and a LinkedIn post for verification.

## Business Recommendations
- Reward **Champions** with loyalty perks and early access — they drive the highest revenue share.
- Nurture **Loyal Customers** with bundles/subscriptions to push them toward Champion status.
- Run **win-back campaigns** for **At Risk** customers before they churn completely.
- Use low-cost reactivation emails for **Lost** customers rather than heavy investment.
- Build a strong onboarding series for **New Customers** to increase early retention.

## Tech Stack
Python, Pandas, NumPy, Matplotlib, Seaborn, Chart.js, HTML/CSS/JS
