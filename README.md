# Project Cost & Vendor Tracking Automation

**The Timeless Pictures - Jamshedpur, India**
*Operational automation for a boutique photography & cinematography studio*

---

## Overview

Managing multiple vendors — album printers, frame makers, digital print shops — across 14 active client projects creates a real tracking problem: which vendors are cost-efficient, which projects are over budget, and where are payments still pending?

This script automates the entire vendor management workflow in one run:

- Calculates payment collection status per project
- Detects budget overruns at the order level
- Monitors delivery and payment status for all vendor orders
- Ranks vendors by a composite performance score (quality, turnaround, cost adherence)
- Generates a four-panel management chart and a full console report

Built on **real invoice data** from The Timeless Pictures (Jan 2025 – Feb 2026, 14 projects, ₹7,53,000 billed).

---

## Sample Output

```
═════════════════════════════════════════════════════════════════
  PROJECT COST & VENDOR TRACKING REPORT
  The Timeless Pictures
  Generated: 30 May 2026, 14:00
═════════════════════════════════════════════════════════════════

💰  PAYMENT COLLECTION SUMMARY

  Total Billed    : ₹   753,000
  Total Received  : ₹   392,000  (52.1% collected)
  Total Pending   : ₹   361,000  (47.9% outstanding)
  ...

🏭  VENDOR SPEND SUMMARY ...
🚨  BUDGET OVERRUN DETECTION ...
📦  PENDING VENDOR DELIVERIES ...
⭐  VENDOR PERFORMANCE RANKING ...
💡  AUTOMATED RECOMMENDATIONS ...
```

Chart saved to `outputs/vendor_tracking_charts.png`:

| Payment Collection by Project | Vendor Spend: Budgeted vs Actual |
|---|---|
| Outstanding Balance by Client | Vendor Quality vs Turnaround |

---

## Project Structure

```
timeless-vendor-tracker/
│
├── vendor_tracker.py          # Main script
├── outputs/
│   └── vendor_tracking_charts.png   # Generated on run
├── requirements.txt
└── README.md
```

---

## Setup

**Requirements:** Python 3.8+

```bash
# Clone or download the repo
git clone https://github.com/your-username/timeless-vendor-tracker.git
cd timeless-vendor-tracker

# Install dependencies
pip install -r requirements.txt

# Run
python vendor_tracker.py
```

---

## Requirements

```
pandas>=1.5.0
numpy>=1.23.0
matplotlib>=3.6.0
```

---

## Data Model

The script uses three in-memory DataFrames that mirror the actual business data:

### `projects` — 14 client projects
| Column | Description |
|---|---|
| `Project_ID` | Unique ID (TTP-01 … TTP-14) |
| `Client` | Client name |
| `Project_Type` | Engagement Shoot / Traditional Wedding / Cinematic Wedding / etc. |
| `Bill_Amount` | Total amount billed (INR) |
| `Received` | Amount received to date |
| `Balance` | Pending payment (auto-calculated) |
| `Work_Date` | Date of shoot/event |

### `vendors` — 7 registered vendors
| Column | Description |
|---|---|
| `Vendor_ID` | V001 – V007 |
| `Service_Type` | Album Printing / Framing / Digital Prints / etc. |
| `Rate_Per_Unit` | Standard rate charged |
| `Avg_Turnaround` | Average delivery time (days) |
| `Quality_Rating` | Studio rating out of 5.0 |
| `Status` | Active / On Hold |

### `orders` — 22 vendor orders across projects
| Column | Description |
|---|---|
| `Order_ID` | ORD-001 – ORD-022 |
| `Project_ID` | Linked project |
| `Vendor_ID` | Linked vendor |
| `Budgeted` | Expected cost |
| `Actual_Cost` | Final cost paid |
| `Payment_Status` | Paid / Pending |
| `Delivery_Status` | Delivered / Pending |

---

## Analysis Modules

### 1. Payment Collection Summary
Aggregates billed vs received per project, calculates outstanding balance, and flags any project with >₹20,000 pending for follow-up.

### 2. Vendor Spend Summary
Joins orders to vendors, computes total budgeted vs actual per vendor, and calculates variance. Flags vendors with positive variance (over-budget).

### 3. Budget Overrun Detection
Isolates orders where `Actual_Cost > Budgeted`, sorted by overrun amount. Useful for renegotiating vendor contracts.

### 4. Pending Delivery Tracker
Lists all orders not yet delivered, including whether payment has already been released — a key risk signal.

### 5. Vendor Performance Ranking

Composite score (out of 5.0):

```
Score = (Quality Rating × 0.50)
      + (5 − Avg_Turnaround / 2) × 0.30
      + (5 − |Variance_%| / 10) × 0.20
```

Weights: quality matters most (50%), speed second (30%), cost predictability third (20%).

### 6. Automated Recommendations
Rule-based flags generated from the data: collections at risk, top vendor, vendors on hold, budget overrun rate, and pending delivery risk.

---

## Key Findings (2025 Data)

| Metric | Value |
|---|---|
| Total revenue billed | ₹7,53,000 |
| Collection rate | 52.1% |
| Outstanding balance | ₹3,61,000 |
| Vendor orders placed | 22 |
| Budget overruns | 4 orders (18%) |
| Pending deliveries | 2 |
| Top-rated vendor | LuxeAlbums Delhi (4.9/5) |
| Highest-scoring vendor | FrameWorks Studio (Score: 4.36) |

---

## Customising for Your Business

To adapt this script for your own studio or small business:

1. Replace the data in sections **1. DATA** with your actual project, vendor, and order records.
2. Adjust the `>₹20,000` threshold in the payment section to match your average project size.
3. Modify the vendor score weights (0.50 / 0.30 / 0.20) to reflect your priorities.
4. Point `OUTPUT_DIR` to any folder you prefer for chart exports.

---

## Related Projects

- [`demand-analysis`](../demand-analysis) — Operational demand & resource planning analysis using the same invoice dataset
- [`operations-dashboard`](../operations-dashboard) — Excel-based KPI dashboard for The Timeless Pictures 2025

---

## Author

**Abhishek Anjan**
Founder, The Timeless Pictures — Jamshedpur, India
[GitHub](https://github.com/your-username) · [LinkedIn](https://linkedin.com/in/your-profile)

---

## Licence

MIT — free to use, adapt, and distribute with attribution.
