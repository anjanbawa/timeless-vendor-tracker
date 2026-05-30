"""
Project Cost & Vendor Tracking Automation
The Timeless Pictures — Jamshedpur, India
Author: Abhishek Anjan

Automates vendor spend tracking across 14 client projects:
  - Flags budget overruns per order
  - Monitors payment and delivery status
  - Ranks vendors by composite performance score
  - Generates a full management summary with charts
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings("ignore")
from datetime import datetime
from pathlib import Path

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

# ── 1. DATA ──────────────────────────────────────────────────────────────────

projects = pd.DataFrame({
    "Project_ID":   [f"TTP-{str(i).zfill(2)}" for i in range(1, 15)],
    "Client":       ["Apurv", "Pankaj Upadhyay", "Shivanand", "Manish Anand",
                     "Ankita Raj", "Apurv", "Apurv", "Arsalan", "Vicky Nayak",
                     "Sunita Devi", "Aditya Jha", "Nishant Singh",
                     "Khushbu Saw", "Raj Kishore Singh"],
    "Project_Type": ["Engagement Shoot", "Traditional Wedding", "Cinematic Wedding",
                     "Traditional Wedding", "Cinematic Engagement", "Cinematic Wedding",
                     "Haldi Shoot", "Traditional Wedding", "Cinematic Wedding",
                     "Cinematic Wedding", "Cinematic Wedding", "Cinematic Wedding",
                     "Cinematic Engagement", "Cinematic Wedding"],
    "Bill_Amount":  [25000, 30000, 65000, 35000, 17000, 87000, 9000,
                     40000, 90000, 60000, 5000, 145000, 25000, 120000],
    "Received":     [25000, 6000, 17000, 10000, 6000, 78000, 9000,
                     20000, 42000, 10000, 2000, 105000, 2000, 60000],
    "Work_Date":    ["02-Feb-2025", "17-Feb-2025", "30-Apr-2025", "08-Mar-2025",
                     "07-Mar-2025", "25-May-2025", "04-Jun-2025", "10-Aug-2025",
                     "27-Feb-2026", "29-Nov-2025", "24-Oct-2025", "06-Dec-2025",
                     "06-Feb-2026", "23-Feb-2026"],
})
projects["Balance"]      = projects["Bill_Amount"] - projects["Received"]
projects["Collection_%"] = (projects["Received"] / projects["Bill_Amount"] * 100).round(1)
projects["Work_Date"]    = pd.to_datetime(projects["Work_Date"], format="%d-%b-%Y")

vendors = pd.DataFrame({
    "Vendor_ID":      ["V001", "V002", "V003", "V004", "V005", "V006", "V007"],
    "Vendor_Name":    ["PrintPro Jamshedpur", "SnapAlbums India", "FrameWorks Studio",
                       "QuickPrint Co.", "LuxeAlbums Delhi", "CityFrame Prints",
                       "AlbumCraft India"],
    "Service_Type":   ["Album Printing", "Album Printing", "Framing & Mounts",
                       "Digital Prints", "Premium Albums", "Canvas Prints", "Photo Books"],
    "Rate_Per_Unit":  [9000, 10500, 4500, 3000, 16000, 4000, 7000],
    "Avg_Turnaround": [4, 5, 3, 2, 7, 3, 5],
    "Quality_Rating": [4.5, 4.2, 4.7, 4.3, 4.9, 4.1, 4.4],
    "Status":         ["Active", "Active", "Active", "Active", "Active", "On Hold", "Active"],
})

orders = pd.DataFrame({
    "Order_ID":    [f"ORD-{str(i).zfill(3)}" for i in range(1, 23)],
    "Project_ID":  ["TTP-01","TTP-02","TTP-02","TTP-03","TTP-03","TTP-04","TTP-04",
                    "TTP-06","TTP-06","TTP-08","TTP-08","TTP-09","TTP-09","TTP-10",
                    "TTP-10","TTP-12","TTP-12","TTP-12","TTP-13","TTP-14","TTP-14","TTP-14"],
    "Vendor_ID":   ["V004","V001","V003","V001","V005","V001","V003",
                    "V005","V002","V001","V003","V005","V002","V001",
                    "V007","V005","V001","V007","V002","V005","V001","V003"],
    "Units":       [1, 1, 2, 1, 1, 1, 2, 1, 1, 1, 2, 1, 1, 1,
                    1, 2, 1, 1, 1, 1, 1, 2],
    "Budgeted":    [3000, 9000, 9000, 9000, 16000, 9000, 9000,
                    16000, 10500, 9000, 9000, 16000, 10500, 9000,
                    7000, 32000, 9000, 7000, 10500, 16000, 9000, 9000],
    "Actual_Cost": [2800, 9000, 8500, 9200, 16000, 8800, 9000,
                    15800, 10500, 9000, 8700, 16200, 10500, 9000,
                    7000, 31500, 9200, 7000, 10500, 16000, 9100, 9000],
    "Payment_Status":  ["Paid","Paid","Paid","Paid","Paid","Paid","Paid",
                        "Paid","Paid","Paid","Paid","Paid","Paid","Paid",
                        "Paid","Paid","Paid","Paid","Pending","Paid","Paid","Pending"],
    "Delivery_Status": ["Delivered","Delivered","Delivered","Delivered","Delivered",
                        "Delivered","Delivered","Delivered","Delivered","Delivered",
                        "Delivered","Delivered","Delivered","Delivered","Delivered",
                        "Delivered","Delivered","Delivered","Pending","Delivered",
                        "Delivered","Pending"],
})
orders["Variance"]    = orders["Actual_Cost"] - orders["Budgeted"]
orders["Over_Budget"] = orders["Variance"] > 0

orders_full = (orders
    .merge(projects[["Project_ID","Client","Project_Type"]], on="Project_ID")
    .merge(vendors[["Vendor_ID","Vendor_Name","Service_Type"]], on="Vendor_ID"))

# ── 2. ANALYSIS ──────────────────────────────────────────────────────────────

def divider(char="─", width=65): print(char * width)

print()
divider("═")
print("  PROJECT COST & VENDOR TRACKING REPORT")
print("  The Timeless Pictures")
print(f"  Generated: {datetime.now().strftime('%d %b %Y, %H:%M')}")
divider("═")

# --- Payment Collection ---
print("\n💰  PAYMENT COLLECTION SUMMARY\n")
total_billed   = projects["Bill_Amount"].sum()
total_received = projects["Received"].sum()
total_pending  = projects["Balance"].sum()
rate           = total_received / total_billed * 100

print(f"  Total Billed    : ₹{total_billed:>10,.0f}")
print(f"  Total Received  : ₹{total_received:>10,.0f}  ({rate:.1f}% collected)")
print(f"  Total Pending   : ₹{total_pending:>10,.0f}  ({100-rate:.1f}% outstanding)")
print()
print(f"  {'Project ID':<10} {'Client':<20} {'Billed':>10} {'Received':>10} {'Balance':>10}")
divider()
for _, r in projects.sort_values("Balance", ascending=False).iterrows():
    flag = "  ⚠" if r["Balance"] > 20000 else ""
    print(f"  {r['Project_ID']:<10} {r['Client']:<20} "
          f"₹{r['Bill_Amount']:>8,.0f} ₹{r['Received']:>8,.0f} ₹{r['Balance']:>8,.0f}{flag}")

high_pending = projects[projects["Balance"] > 20000]
print(f"\n  ⚠  {len(high_pending)} projects with >₹20,000 outstanding — follow-up required")

# --- Vendor Spend ---
print("\n🏭  VENDOR SPEND SUMMARY\n")
vendor_summary = (orders_full
    .groupby(["Vendor_ID","Vendor_Name","Service_Type"])
    .agg(Orders=("Order_ID","count"), Total_Budgeted=("Budgeted","sum"), Total_Actual=("Actual_Cost","sum"))
    .reset_index())
vendor_summary["Variance"]   = vendor_summary["Total_Actual"] - vendor_summary["Total_Budgeted"]
vendor_summary["Variance_%"] = (vendor_summary["Variance"] / vendor_summary["Total_Budgeted"] * 100).round(1)
vendor_summary = vendor_summary.sort_values("Total_Actual", ascending=False)

print(f"  {'Vendor':<22} {'Service':<18} {'Orders':<7} {'Budgeted':>10} {'Actual':>10} {'Variance':>10}")
divider()
for _, r in vendor_summary.iterrows():
    flag = " 🔴" if r["Variance"] > 0 else " ✅"
    print(f"  {r['Vendor_Name']:<22} {r['Service_Type']:<18} {int(r['Orders']):<7} "
          f"₹{r['Total_Budgeted']:>8,.0f} ₹{r['Total_Actual']:>8,.0f} ₹{r['Variance']:>+8,.0f}{flag}")
tb, ta = vendor_summary["Total_Budgeted"].sum(), vendor_summary["Total_Actual"].sum()
print(f"\n  {'TOTAL':<47} ₹{tb:>8,.0f} ₹{ta:>8,.0f} ₹{ta-tb:>+8,.0f}")

# --- Budget Overruns ---
print("\n🚨  BUDGET OVERRUN DETECTION\n")
overruns = (orders_full[orders_full["Over_Budget"]]
    [["Order_ID","Project_ID","Client","Vendor_Name","Budgeted","Actual_Cost","Variance"]]
    .sort_values("Variance", ascending=False))

if len(overruns):
    print(f"  {len(overruns)} orders exceeded budget:\n")
    print(f"  {'Order':<10} {'Project':<10} {'Client':<18} {'Vendor':<22} {'Budgeted':>10} {'Actual':>10} {'Over By':>8}")
    divider()
    for _, r in overruns.iterrows():
        print(f"  {r['Order_ID']:<10} {r['Project_ID']:<10} {r['Client']:<18} "
              f"{r['Vendor_Name']:<22} ₹{r['Budgeted']:>8,.0f} ₹{r['Actual_Cost']:>8,.0f} ₹{r['Variance']:>+6,.0f}")
else:
    print("  ✅  No budget overruns detected.")

# --- Pending Deliveries ---
print("\n📦  PENDING VENDOR DELIVERIES\n")
pending = orders_full[orders_full["Delivery_Status"] == "Pending"][
    ["Order_ID","Project_ID","Client","Vendor_Name","Service_Type","Actual_Cost","Payment_Status"]]
if len(pending):
    print(f"  {len(pending)} orders pending delivery:\n")
    for _, r in pending.iterrows():
        pay = "💳 Paid" if r["Payment_Status"] == "Paid" else "⏳ Payment Pending"
        print(f"  {r['Order_ID']} | {r['Project_ID']} — {r['Client']:<18} | "
              f"{r['Vendor_Name']:<22} | ₹{r['Actual_Cost']:,.0f} | {pay}")

# --- Vendor Performance Ranking ---
print("\n⭐  VENDOR PERFORMANCE RANKING\n")
vperf = (vendors[vendors["Status"] == "Active"]
    .merge(vendor_summary[["Vendor_ID","Orders","Total_Actual","Variance_%"]], on="Vendor_ID", how="left")
    .fillna(0))
vperf["Score"] = (vperf["Quality_Rating"] * 0.5
                + (5 - vperf["Avg_Turnaround"] / 2) * 0.3
                + (5 - abs(vperf["Variance_%"]) / 10) * 0.2)
vperf = vperf.sort_values("Score", ascending=False)

print(f"  {'Rank':<5} {'Vendor':<22} {'Service':<18} {'Quality':>8} {'TAT(d)':>7} {'Orders':>7} {'Score':>7}")
divider()
medals = ["🥇", "🥈", "🥉"]
for i, (_, r) in enumerate(vperf.iterrows()):
    rank = medals[i] if i < 3 else f"  {i+1}."
    orders_label = int(r["Orders"]) if r["Orders"] > 0 else "-"
    print(f"  {rank:<5} {r['Vendor_Name']:<22} {r['Service_Type']:<18} "
          f"{r['Quality_Rating']:>8.1f} {r['Avg_Turnaround']:>7} {str(orders_label):>7} {r['Score']:>7.2f}")

# --- Recommendations ---
print("\n💡  AUTOMATED RECOMMENDATIONS\n")
print(f"  1. COLLECTIONS AT RISK")
print(f"     ₹{total_pending:,.0f} outstanding across {len(high_pending)} high-balance projects.")
print(f"     Priority follow-up: {', '.join(high_pending['Client'].tolist()[:3])}\n")
print(f"  2. TOP VENDOR: LuxeAlbums Delhi (Quality: 4.9/5)")
print(f"     Preferred for all Cinematic Wedding premium albums.\n")
print(f"  3. VENDOR ON HOLD: CityFrame Prints")
print(f"     Zero orders placed. Evaluate reactivation or replacement.\n")
print(f"  4. BUDGET CONTROL")
print(f"     {len(overruns)} of {len(orders)} orders ({len(overruns)/len(orders)*100:.0f}%) exceeded budget.")
print(f"     Negotiate fixed-rate contracts with PrintPro Jamshedpur.\n")
print(f"  5. PENDING DELIVERIES: {len(pending)} items")
print(f"     Chase: {', '.join(pending['Client'].tolist())}")
print(f"     Release final payment only after confirmed delivery.")

# ── 3. CHARTS ────────────────────────────────────────────────────────────────

NAVY  = "#1F4E79"
BLUE  = "#2E75B6"
GREEN = "#1E8449"
AMBER = "#D4AC0D"
RED   = "#C0392B"
GREY  = "#F8FAFC"

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle("Project Cost & Vendor Tracking Report\nThe Timeless Pictures — 2025",
             fontsize=15, fontweight="bold", color=NAVY, y=0.98)
fig.patch.set_facecolor(GREY)

# Chart 1: Payment Collection by Project
ax1 = axes[0, 0]
idx, w = range(len(projects)), 0.35
ax1.bar([i - w/2 for i in idx], projects["Bill_Amount"]/1000, w,
        label="Billed", color=BLUE, alpha=0.85, edgecolor="white")
ax1.bar([i + w/2 for i in idx], projects["Received"]/1000, w,
        label="Received", color=GREEN, alpha=0.85, edgecolor="white")
ax1.set_title("Payment Collection by Project (₹'000)", fontweight="bold", color=NAVY)
ax1.set_xticks(idx)
ax1.set_xticklabels([c.split()[0] for c in projects["Client"]], rotation=45, fontsize=8, ha="right")
ax1.set_ylabel("Amount (₹ Thousands)")
ax1.set_facecolor(GREY); ax1.grid(axis="y", linestyle="--", alpha=0.4); ax1.legend(fontsize=9)

# Chart 2: Vendor Spend — Budgeted vs Actual
ax2 = axes[0, 1]
vs = vendor_summary.sort_values("Total_Actual", ascending=True)
y  = range(len(vs))
ax2.barh([i - 0.2 for i in y], vs["Total_Budgeted"]/1000, 0.4,
         label="Budgeted", color=BLUE, alpha=0.85, edgecolor="white")
ax2.barh([i + 0.2 for i in y], vs["Total_Actual"]/1000, 0.4,
         label="Actual", color=AMBER, alpha=0.85, edgecolor="white")
ax2.set_yticks(list(y)); ax2.set_yticklabels(vs["Vendor_Name"], fontsize=8)
ax2.set_title("Vendor Spend: Budgeted vs Actual (₹'000)", fontweight="bold", color=NAVY)
ax2.set_xlabel("Amount (₹ Thousands)")
ax2.set_facecolor(GREY); ax2.grid(axis="x", linestyle="--", alpha=0.4); ax2.legend(fontsize=9)

# Chart 3: Outstanding Balance by Client
ax3 = axes[1, 0]
bal = projects[projects["Balance"] > 0].sort_values("Balance", ascending=False)
colors3 = [RED if b > 20000 else AMBER for b in bal["Balance"]]
bars3 = ax3.bar(range(len(bal)), bal["Balance"]/1000, color=colors3, edgecolor="white")
ax3.set_title("Outstanding Balance by Client (₹'000)", fontweight="bold", color=NAVY)
ax3.set_xticks(range(len(bal)))
ax3.set_xticklabels([c.split()[0] for c in bal["Client"]], rotation=45, fontsize=8, ha="right")
ax3.set_ylabel("Outstanding (₹ Thousands)")
ax3.set_facecolor(GREY); ax3.grid(axis="y", linestyle="--", alpha=0.4)
ax3.axhline(y=20, color=RED, linestyle="--", linewidth=1.2, label="₹20k threshold")
ax3.legend(fontsize=9)
for bar, val in zip(bars3, bal["Balance"]):
    ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
             f"₹{val/1000:.0f}k", ha="center", va="bottom", fontsize=8, fontweight="bold", color=NAVY)

# Chart 4: Vendor Quality vs Turnaround (Bubble)
ax4 = axes[1, 1]
active_v = (vendors[vendors["Status"] == "Active"]
    .merge(vendor_summary[["Vendor_ID","Orders","Total_Actual"]], on="Vendor_ID", how="left")
    .fillna(0))
scatter_colors = [GREEN if r >= 4.5 else (BLUE if r >= 4.2 else AMBER)
                  for r in active_v["Quality_Rating"]]
ax4.scatter(active_v["Avg_Turnaround"], active_v["Quality_Rating"],
            s=active_v["Total_Actual"]/50 + 100, c=scatter_colors,
            alpha=0.8, edgecolors="white", linewidth=1.5, zorder=3)
for _, r in active_v.iterrows():
    ax4.annotate(r["Vendor_Name"].split()[0],
                 (r["Avg_Turnaround"], r["Quality_Rating"]),
                 textcoords="offset points", xytext=(6, 4), fontsize=8, color=NAVY)
ax4.set_title("Vendor Quality vs Turnaround\n(bubble size = total spend)", fontweight="bold", color=NAVY)
ax4.set_xlabel("Avg Turnaround (Days)"); ax4.set_ylabel("Quality Rating (/ 5)")
ax4.set_facecolor(GREY); ax4.grid(linestyle="--", alpha=0.4)
ax4.set_xlim(0, 10); ax4.set_ylim(3.8, 5.2)

plt.tight_layout(rect=[0, 0, 1, 0.95])
chart_path = OUTPUT_DIR / "vendor_tracking_charts.png"
plt.savefig(chart_path, dpi=150, bbox_inches="tight", facecolor=GREY)
plt.close()

print(f"\n✅  Charts saved → {chart_path}")
divider("═")
print("  Report complete.")
divider("═")
print()
