import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from pathlib import Path
from data_processor import get_processed_data, segmentation_overview, compute_kpis

# ══════════════════════════════════════════════
# CONFIG — all folder paths in one place
# ══════════════════════════════════════════════
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH   = BASE_DIR.parent/"European_Bank.csv"
CHARTS_DIR  = BASE_DIR.parent / "outputs" / "charts"
REPORTS_DIR = BASE_DIR.parent / "outputs" / "reports"

os.makedirs(CHARTS_DIR,  exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

# Chart colours
BLUE  = "#4C9BE8"
RED   = "#E84C4C"
BG    = "#F7F9FC"
AMBER = "#F4A460"

# Excel colours (no # prefix, required by openpyxl)
XL_NAVY         = "1A3C6E"
XL_DARK_BLUE    = "2E5FA3"
XL_MID_BLUE     = "4C9BE8"
XL_LIGHT_BLUE   = "D6E8FA"
XL_RED          = "C0392B"
XL_LIGHT_RED    = "FADBD8"
XL_ORANGE       = "E67E22"
XL_LIGHT_ORANGE = "FDEBD0"
XL_GREEN        = "1E8449"
XL_LIGHT_GREEN  = "D5F5E3"
XL_WHITE        = "FFFFFF"
XL_GREY         = "F2F4F7"
XL_BLACK        = "000000"

sns.set_theme(style="whitegrid", font_scale=1.1)


# ══════════════════════════════════════════════
# HELPER FUNCTIONS
# ══════════════════════════════════════════════

def save_chart(fig, filename):
    path = os.path.join(CHARTS_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"    + Chart saved  ->  {path}")

# Excel helpers
def xl_fill(hex_color):
    return PatternFill("solid", start_color=hex_color, fgColor=hex_color)

def xl_font(bold=False, color=XL_BLACK, size=11, italic=False):
    return Font(name="Arial", bold=bold, color=color, size=size, italic=italic)

def xl_align(h="left", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)

def xl_border():
    s = Side(style="thin")
    return Border(left=s, right=s, top=s, bottom=s)

def xl_header_row(ws, row, col_start, col_end, bg=XL_DARK_BLUE):
    for col in range(col_start, col_end + 1):
        c = ws.cell(row=row, column=col)
        c.fill      = xl_fill(bg)
        c.font      = xl_font(bold=True, color=XL_WHITE, size=11)
        c.alignment = xl_align("center")
        c.border    = xl_border()

def xl_section_title(ws, row, col, text, span_end, bg=XL_NAVY):
    c = ws.cell(row=row, column=col, value=text)
    c.fill      = xl_fill(bg)
    c.font      = xl_font(bold=True, color=XL_WHITE, size=13)
    c.alignment = xl_align("left")
    c.border    = xl_border()
    ws.merge_cells(start_row=row, start_column=col,
                   end_row=row,   end_column=span_end)
    ws.row_dimensions[row].height = 24

def xl_set_widths(ws, widths):
    for col_letter, width in widths.items():
        ws.column_dimensions[col_letter].width = width


# ══════════════════════════════════════════════
# LOAD & PROCESS DATA
# ══════════════════════════════════════════════
print("\n" + "=" * 60)
print("  EUROPEAN BANK - CHURN ANALYTICS PIPELINE")
print("=" * 60)
print(f"\n  Started : {datetime.now().strftime('%Y-%m-%d  %H:%M:%S')}")
print(f"  Dataset : {DATA_PATH}\n")

df   = get_processed_data(DATA_PATH)
kpis = compute_kpis(df)
segmentation_overview(df)


# ══════════════════════════════════════════════
# STEP 4 - CHURN DISTRIBUTION ANALYSIS
# ══════════════════════════════════════════════
print("=" * 60)
print("CHURN DISTRIBUTION ANALYSIS")
print("=" * 60)
print(f"\n  Overall churn rate : {kpis['overall_churn_rate']}%")
print(f"  Total customers    : {kpis['total_customers']:,}")
print(f"  Total churned      : {kpis['total_churned']:,}\n")

# 4a Overall churn donut
fig, ax = plt.subplots(figsize=(5, 5), facecolor=BG)
ax.set_facecolor(BG)
ax.pie(
    [kpis["total_customers"] - kpis["total_churned"], kpis["total_churned"]],
    labels=["Retained", "Churned"],
    colors=[BLUE, RED],
    autopct="%1.1f%%", startangle=90,
    wedgeprops=dict(width=0.55),
    textprops={"fontsize": 12},
)
ax.set_title("Overall Churn vs Retained", fontsize=14, fontweight="bold", pad=15)
save_chart(fig, "4a_overall_churn_donut.png")

# 4b Segment-wise churn rates
seg_cols = {
    "Geography"    : "Geography",
    "Age Group"    : "AgeGroup",
    "Credit Band"  : "CreditBand",
    "Tenure Group" : "TenureGroup",
    "Balance Seg." : "BalanceSegment",
}
fig, axes = plt.subplots(2, 3, figsize=(18, 10), facecolor=BG)
fig.suptitle("Churn Rate (%) by Customer Segment",
             fontsize=16, fontweight="bold", y=1.01)
axes = axes.flatten()
for idx, (label, col) in enumerate(seg_cols.items()):
    ax = axes[idx]
    ax.set_facecolor(BG)
    grp = df.groupby(col, observed=True)["Exited"].mean().mul(100).reset_index()
    grp.columns = [col, "Churn Rate"]
    bars = ax.bar(grp[col].astype(str), grp["Churn Rate"],
                  color=RED, edgecolor="white", linewidth=0.8)
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.5,
                f"{bar.get_height():.1f}%",
                ha="center", va="bottom", fontsize=9)
    ax.set_title(label, fontsize=12, fontweight="bold")
    ax.set_ylabel("Churn Rate (%)")
    ax.set_ylim(0, grp["Churn Rate"].max() * 1.25)
    ax.tick_params(axis="x", rotation=15)
axes[-1].set_visible(False)
fig.tight_layout()
save_chart(fig, "4b_segment_churn_rates.png")

# 4c Churned vs Retained average profile
profile_cols = ["CreditScore", "Age", "Tenure", "Balance",
                "NumOfProducts", "EstimatedSalary"]
profile = df.groupby("Exited")[profile_cols].mean().T
profile.columns = ["Retained", "Churned"]
profile["Diff %"] = (
    (profile["Churned"] - profile["Retained"]) / profile["Retained"] * 100
).round(1)
print("  -- Churned vs Retained Average Profile --")
print(profile.to_string())

fig, ax = plt.subplots(figsize=(9, 5), facecolor=BG)
ax.set_facecolor(BG)
x, w = range(len(profile_cols)), 0.35
ax.bar([i - w/2 for i in x], profile["Retained"],
       width=w, label="Retained", color=BLUE)
ax.bar([i + w/2 for i in x], profile["Churned"],
       width=w, label="Churned",  color=RED)
ax.set_xticks(list(x))
ax.set_xticklabels(profile_cols, rotation=15, ha="right")
ax.set_title("Average Profile: Churned vs Retained Customers",
             fontsize=13, fontweight="bold")
ax.legend()
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
fig.tight_layout()
save_chart(fig, "4c_churned_vs_retained_profile.png")


# ══════════════════════════════════════════════
# STEP 5 - COMPARATIVE DEMOGRAPHIC ANALYSIS
# ══════════════════════════════════════════════
print("\n" + "=" * 60)
print("COMPARATIVE DEMOGRAPHIC ANALYSIS")
print("=" * 60)

# 5a Gender churn
gender_churn = (df.groupby("Gender", observed=True)["Exited"]
                .mean().mul(100).round(1))
print(f"\n  Gender churn rates:\n{gender_churn.to_string()}")

fig, ax = plt.subplots(figsize=(5, 4), facecolor=BG)
ax.set_facecolor(BG)
bars = ax.bar(gender_churn.index.astype(str), gender_churn.values,
              color=[BLUE, RED], edgecolor="white")
for bar in bars:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f"{bar.get_height():.1f}%", ha="center", fontsize=11)
ax.set_title("Churn Rate by Gender", fontsize=13, fontweight="bold")
ax.set_ylabel("Churn Rate (%)")
ax.set_ylim(0, gender_churn.max() * 1.3)
fig.tight_layout()
save_chart(fig, "5a_gender_churn.png")

# 5b Geography x Age interaction
geo_age = (df.groupby(["Geography", "AgeGroup"], observed=True)["Exited"]
           .mean().mul(100).round(1).reset_index())
geo_age.columns = ["Geography", "AgeGroup", "ChurnRate"]

fig, ax = plt.subplots(figsize=(10, 5), facecolor=BG)
ax.set_facecolor(BG)
for geo, color in zip(df["Geography"].cat.categories, [BLUE, AMBER, RED]):
    sub = geo_age[geo_age["Geography"] == geo]
    ax.plot(sub["AgeGroup"].astype(str), sub["ChurnRate"],
            marker="o", linewidth=2, label=geo, color=color)
ax.set_title("Churn Rate: Geography x Age Group", fontsize=13, fontweight="bold")
ax.set_ylabel("Churn Rate (%)")
ax.set_xlabel("Age Group")
ax.legend(title="Country")
fig.tight_layout()
save_chart(fig, "5b_geo_age_interaction.png")

# 5c Credit band churn
cs_churn = (df.groupby("CreditBand", observed=True)["Exited"]
            .mean().mul(100).round(1))
print(f"\n  Churn by Credit Band:\n{cs_churn.to_string()}")

fig, ax = plt.subplots(figsize=(6, 4), facecolor=BG)
ax.set_facecolor(BG)
bars = ax.bar(cs_churn.index.astype(str), cs_churn.values,
              color=[RED, AMBER, BLUE], edgecolor="white")
for bar in bars:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
            f"{bar.get_height():.1f}%", ha="center", fontsize=10)
ax.set_title("Churn Rate by Credit Score Band", fontsize=13, fontweight="bold")
ax.set_ylabel("Churn Rate (%)")
ax.set_ylim(0, cs_churn.max() * 1.3)
fig.tight_layout()
save_chart(fig, "5c_credit_band_churn.png")


# ══════════════════════════════════════════════
# STEP 6 - HIGH-VALUE CUSTOMER CHURN ANALYSIS
# ══════════════════════════════════════════════
print("\n" + "=" * 60)
print("HIGH-VALUE CUSTOMER CHURN ANALYSIS")
print("=" * 60)

hv_df      = df[df["IsHighValue"] == 1]
hv_churned = hv_df[hv_df["Exited"] == 1]

print(f"\n  High-value customers : {len(hv_df):,}")
print(f"  High-value churned   : {len(hv_churned):,}")
print(f"  HV churn rate        : {kpis['hv_churn_ratio']}%")
print(f"  Revenue at risk      : GBP {kpis['revenue_at_risk']:,.0f}\n")

# 6a HV vs Standard churn
hv_rates = df.groupby("IsHighValue")["Exited"].mean().mul(100).round(1)
fig, ax  = plt.subplots(figsize=(5, 4), facecolor=BG)
ax.set_facecolor(BG)
bars = ax.bar(["Standard", "High-Value"], hv_rates.values,
              color=[BLUE, RED], edgecolor="white")
for bar in bars:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f"{bar.get_height():.1f}%", ha="center", fontsize=11)
ax.set_title("Churn: Standard vs High-Value Customers",
             fontsize=12, fontweight="bold")
ax.set_ylabel("Churn Rate (%)")
ax.set_ylim(0, hv_rates.max() * 1.35)
fig.tight_layout()
save_chart(fig, "6a_hv_vs_standard_churn.png")

# 6b HV churn by Geography
hv_geo_grp = (hv_df.groupby("Geography", observed=True)["Exited"]
              .agg(Count="count", Churned="sum"))
hv_geo_grp["Churn %"] = (
    hv_geo_grp["Churned"] / hv_geo_grp["Count"] * 100).round(1)
print(f"  HV Churn by Geography:\n{hv_geo_grp.to_string()}\n")

fig, ax = plt.subplots(figsize=(6, 4), facecolor=BG)
ax.set_facecolor(BG)
bars = ax.bar(hv_geo_grp.index.astype(str), hv_geo_grp["Churn %"],
              color=RED, edgecolor="white")
for bar in bars:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f"{bar.get_height():.1f}%", ha="center", fontsize=10)
ax.set_title("High-Value Customer Churn by Country",
             fontsize=12, fontweight="bold")
ax.set_ylabel("Churn Rate (%)")
fig.tight_layout()
save_chart(fig, "6b_hv_churn_by_geography.png")

# 6c Balance vs Salary scatter
fig, ax = plt.subplots(figsize=(8, 5), facecolor=BG)
ax.set_facecolor(BG)
ax.scatter(hv_df[hv_df["Exited"]==0]["EstimatedSalary"],
           hv_df[hv_df["Exited"]==0]["Balance"],
           alpha=0.4, color=BLUE, label="HV Retained", s=20)
ax.scatter(hv_churned["EstimatedSalary"], hv_churned["Balance"],
           alpha=0.6, color=RED, label="HV Churned", s=25)
ax.set_xlabel("Estimated Salary (GBP)")
ax.set_ylabel("Account Balance (GBP)")
ax.set_title("High-Value Customers: Balance vs Salary (Churn Status)",
             fontsize=12, fontweight="bold")
ax.legend()
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}K"))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}K"))
fig.tight_layout()
save_chart(fig, "6c_hv_balance_salary_scatter.png")


# ══════════════════════════════════════════════
# STEP 7 - KPI CONSOLE SUMMARY
# ══════════════════════════════════════════════
print("\n" + "=" * 60)
print("KPI SUMMARY")
print("=" * 60)
print(f"""
  Overall Churn Rate     : {kpis['overall_churn_rate']}%
  Total Customers        : {kpis['total_customers']:,}
  Total Churned          : {kpis['total_churned']:,}
  High-Value Churn Ratio : {kpis['hv_churn_ratio']}%
  Inactive Member Churn  : {kpis['inactive_churn']}%
  Active Member Churn    : {kpis['active_churn']}%
  Revenue at Risk        : GBP {kpis['revenue_at_risk']:,.0f}

  Geographic Risk Index:""")
for country, rate in kpis["geo_risk_index"].items():
    print(f"    {country:<12} {rate}%")


# ══════════════════════════════════════════════
# EXCEL REPORT
# ══════════════════════════════════════════════
print("\n" + "=" * 60)
print("  GENERATING EXCEL REPORT")
print("=" * 60 + "\n")

wb       = Workbook()
wb.remove(wb.active)
run_date = datetime.now().strftime("%d %b %Y")


# ── Sheet 1: KPI Summary ─────────────────────
ws1 = wb.create_sheet("KPI Summary")
ws1.sheet_view.showGridLines = False

ws1.row_dimensions[1].height = 40
ws1.merge_cells("A1:F1")
c = ws1["A1"]
c.value     = "European Bank - Customer Churn Analytics"
c.fill      = xl_fill(XL_NAVY)
c.font      = xl_font(bold=True, color=XL_WHITE, size=16)
c.alignment = xl_align("center", "center")

ws1.row_dimensions[2].height = 18
ws1.merge_cells("A2:F2")
c = ws1["A2"]
c.value     = f"KPI Summary Report  |  10,000 Customer Records  |  Generated {run_date}"
c.fill      = xl_fill(XL_DARK_BLUE)
c.font      = xl_font(italic=True, color=XL_WHITE, size=10)
c.alignment = xl_align("center", "center")

xl_section_title(ws1, 4, 1, "  KEY PERFORMANCE INDICATORS", 6)
xl_header_row(ws1, 5, 1, 3, bg=XL_MID_BLUE)
ws1.cell(row=5, column=1, value="KPI Name")
ws1.cell(row=5, column=2, value="Value")
ws1.cell(row=5, column=3, value="Notes")

kpi_rows = [
    ("Overall Churn Rate",     f"{kpis['overall_churn_rate']}%",
     "1 in 5 customers left",              XL_LIGHT_RED,    XL_RED),
    ("Total Customers",        f"{kpis['total_customers']:,}",
     "Full dataset size",                  XL_LIGHT_BLUE,   XL_DARK_BLUE),
    ("Total Churned",          f"{kpis['total_churned']:,}",
     "Customers who exited",               XL_LIGHT_RED,    XL_RED),
    ("High-Value Churn Ratio", f"{kpis['hv_churn_ratio']}%",
     "Top-25% balance customers",          XL_LIGHT_ORANGE, XL_ORANGE),
    ("Revenue at Risk",        f"GBP {kpis['revenue_at_risk']:,.0f}",
     "Balance of churned HV customers",    XL_LIGHT_RED,    XL_RED),
    ("Inactive Member Churn",  f"{kpis['inactive_churn']}%",
     "Disengaged segment churn rate",      XL_LIGHT_ORANGE, XL_ORANGE),
    ("Active Member Churn",    f"{kpis['active_churn']}%",
     "Engaged segment churn rate",         XL_LIGHT_GREEN,  XL_GREEN),
]
for i, (name, value, note, bg, tc) in enumerate(kpi_rows, start=6):
    ws1.row_dimensions[i].height = 22
    for c_idx, (val, align, bold) in enumerate(
        [(name, "left", True), (value, "center", True), (note, "left", False)], start=1):
        c = ws1.cell(row=i, column=c_idx, value=val)
        c.fill      = xl_fill(bg)
        c.font      = xl_font(bold=bold, size=11,
                              color=(tc if c_idx == 2 else XL_BLACK))
        c.alignment = xl_align(align)
        c.border    = xl_border()

xl_section_title(ws1, 14, 1, "  GEOGRAPHIC RISK INDEX", 6, bg=XL_DARK_BLUE)
xl_header_row(ws1, 15, 1, 2, bg=XL_MID_BLUE)
ws1.cell(row=15, column=1, value="Country")
ws1.cell(row=15, column=2, value="Churn Rate (%)")

for i, (country, rate) in enumerate(kpis["geo_risk_index"].items(), start=16):
    bg = (XL_LIGHT_RED    if rate > 25
          else XL_LIGHT_ORANGE if rate > 18
          else XL_LIGHT_GREEN)
    ws1.row_dimensions[i].height = 20
    for c_idx, (val, align) in enumerate(
            [(country, "left"), (f"{rate}%", "center")], start=1):
        c = ws1.cell(row=i, column=c_idx, value=val)
        c.fill      = xl_fill(bg)
        c.font      = xl_font(bold=True, size=11)
        c.alignment = xl_align(align)
        c.border    = xl_border()

xl_set_widths(ws1, {"A": 34, "B": 22, "C": 36})


# ── Sheet 2: Segmentation ────────────────────
ws2 = wb.create_sheet("Segmentation")
ws2.sheet_view.showGridLines = False
xl_section_title(ws2, 1, 1, "  CHURN RATE BY CUSTOMER SEGMENT", 7)

seg_headers = ["Segment Dimension", "Group", "Total Customers",
               "Churned", "Retained", "Churn Rate (%)", "Share of Total (%)"]
xl_header_row(ws2, 3, 1, len(seg_headers))
for col, h in enumerate(seg_headers, 1):
    ws2.cell(row=3, column=col, value=h)

seg_configs = [
    ("Geography",      "Geography"),
    ("Age Group",      "AgeGroup"),
    ("Credit Band",    "CreditBand"),
    ("Tenure Group",   "TenureGroup"),
    ("Balance Segment","BalanceSegment"),
]
current_row = 4
for seg_label, col_name in seg_configs:
    grp = df.groupby(col_name, observed=True)["Exited"].agg(
        Count="count", Churned="sum").reset_index()
    grp["Retained"] = grp["Count"] - grp["Churned"]
    grp["Rate"]     = (grp["Churned"] / grp["Count"] * 100).round(1)
    grp["Share"]    = (grp["Count"]   / len(df) * 100).round(1)

    for _, row_d in grp.iterrows():
        rate    = row_d["Rate"]
        rate_bg = (XL_LIGHT_RED    if rate > 28
                   else XL_LIGHT_ORANGE if rate > 20
                   else XL_LIGHT_GREEN)
        alt_bg  = XL_GREY if current_row % 2 == 0 else XL_WHITE
        vals    = [seg_label, str(row_d[col_name]),
                   row_d["Count"], row_d["Churned"], row_d["Retained"],
                   f"{rate}%", f"{row_d['Share']}%"]
        for c_idx, v in enumerate(vals, 1):
            c = ws2.cell(row=current_row, column=c_idx, value=v)
            c.fill      = xl_fill(rate_bg if c_idx == 6 else alt_bg)
            c.font      = xl_font(
                bold=(c_idx == 6), size=10,
                color=(XL_RED if (c_idx == 6 and rate > 28) else XL_BLACK))
            c.alignment = xl_align("center" if c_idx > 2 else "left")
            c.border    = xl_border()
        ws2.row_dimensions[current_row].height = 18
        current_row += 1

xl_set_widths(ws2, {"A": 22, "B": 22, "C": 18, "D": 14,
                    "E": 14,  "F": 16, "G": 20})


# ── Sheet 3: Demographics ────────────────────
ws3 = wb.create_sheet("Demographics")
ws3.sheet_view.showGridLines = False

xl_section_title(ws3, 1, 1, "  CHURN BY GENDER", 5)
xl_header_row(ws3, 2, 1, 4)
for col, h in enumerate(["Gender", "Total", "Churned", "Churn Rate (%)"], 1):
    ws3.cell(row=2, column=col, value=h)

g_grp = df.groupby("Gender", observed=True)["Exited"].agg(
    Count="count", Churned="sum").reset_index()
g_grp["Rate"] = (g_grp["Churned"] / g_grp["Count"] * 100).round(1)
for i, (_, row_d) in enumerate(g_grp.iterrows(), start=3):
    for c_idx, (v, align) in enumerate(
        [(str(row_d["Gender"]), "left"), (row_d["Count"], "center"),
         (row_d["Churned"], "center"),   (f"{row_d['Rate']}%", "center")], start=1):
        c = ws3.cell(row=i, column=c_idx, value=v)
        c.fill      = xl_fill(XL_GREY if i % 2 == 0 else XL_WHITE)
        c.font      = xl_font(size=10)
        c.alignment = xl_align(align)
        c.border    = xl_border()

xl_section_title(ws3, 7, 1, "  CHURN RATE - GEOGRAPHY x AGE GROUP", 6,
                 bg=XL_DARK_BLUE)
xl_header_row(ws3, 8, 1, 5, bg=XL_MID_BLUE)
for col, h in enumerate(
        ["Country", "Age Group", "Total", "Churned", "Churn Rate (%)"], 1):
    ws3.cell(row=8, column=col, value=h)

ga_xl = df.groupby(["Geography", "AgeGroup"], observed=True)["Exited"].agg(
    Count="count", Churned="sum").reset_index()
ga_xl["Rate"] = (ga_xl["Churned"] / ga_xl["Count"] * 100).round(1)
for i, (_, row_d) in enumerate(ga_xl.iterrows(), start=9):
    rate    = row_d["Rate"]
    rate_bg = (XL_LIGHT_RED    if rate > 35
               else XL_LIGHT_ORANGE if rate > 20
               else XL_LIGHT_GREEN)
    vals = [str(row_d["Geography"]), str(row_d["AgeGroup"]),
            row_d["Count"], row_d["Churned"], f"{rate}%"]
    for c_idx, v in enumerate(vals, 1):
        c = ws3.cell(row=i, column=c_idx, value=v)
        c.fill      = xl_fill(rate_bg if c_idx == 5
                              else (XL_GREY if i % 2 == 0 else XL_WHITE))
        c.font      = xl_font(size=10, bold=(c_idx == 5),
                              color=(XL_RED if (c_idx==5 and rate>35) else XL_BLACK))
        c.alignment = xl_align("center" if c_idx > 2 else "left")
        c.border    = xl_border()

cr_start = 9 + len(ga_xl) + 2
xl_section_title(ws3, cr_start, 1, "  CHURN BY CREDIT SCORE BAND", 5,
                 bg=XL_DARK_BLUE)
xl_header_row(ws3, cr_start+1, 1, 4, bg=XL_MID_BLUE)
for col, h in enumerate(["Credit Band", "Total", "Churned", "Churn Rate (%)"], 1):
    ws3.cell(row=cr_start+1, column=col, value=h)

cr_grp = df.groupby("CreditBand", observed=True)["Exited"].agg(
    Count="count", Churned="sum").reset_index()
cr_grp["Rate"] = (cr_grp["Churned"] / cr_grp["Count"] * 100).round(1)
for i, (_, row_d) in enumerate(cr_grp.iterrows(), start=cr_start+2):
    for c_idx, (v, align) in enumerate(
        [(str(row_d["CreditBand"]), "left"), (row_d["Count"], "center"),
         (row_d["Churned"], "center"),       (f"{row_d['Rate']}%", "center")], start=1):
        c = ws3.cell(row=i, column=c_idx, value=v)
        c.fill      = xl_fill(XL_GREY if i % 2 == 0 else XL_WHITE)
        c.font      = xl_font(size=10)
        c.alignment = xl_align(align)
        c.border    = xl_border()

xl_set_widths(ws3, {"A": 24, "B": 18, "C": 14, "D": 14, "E": 18})


# ── Sheet 4: High-Value Analysis ─────────────
ws4 = wb.create_sheet("High-Value Analysis")
ws4.sheet_view.showGridLines = False

hv_xl      = df[df["IsHighValue"] == 1]
hvc_xl     = hv_xl[hv_xl["Exited"] == 1]
hv_rate_xl = len(hvc_xl) / len(hv_xl) * 100
rev_xl     = hvc_xl["Balance"].sum()

xl_section_title(ws4, 1, 1, "  HIGH-VALUE CUSTOMER CHURN ANALYSIS", 6)
xl_header_row(ws4, 3, 1, 2)
ws4.cell(row=3, column=1, value="Metric")
ws4.cell(row=3, column=2, value="Value")

hv_summary = [
    ("High-Value Threshold (P75)",  f"GBP {df['Balance'].quantile(0.75):,.0f}"),
    ("Total High-Value Customers",  f"{len(hv_xl):,}"),
    ("High-Value Churned",          f"{len(hvc_xl):,}"),
    ("HV Churn Rate",               f"{hv_rate_xl:.1f}%"),
    ("Revenue at Risk",             f"GBP {rev_xl:,.0f}"),
    ("Avg Balance (HV Churned)",    f"GBP {hvc_xl['Balance'].mean():,.0f}"),
    ("Avg Salary (HV Churned)",     f"GBP {hvc_xl['EstimatedSalary'].mean():,.0f}"),
]
for i, (metric, value) in enumerate(hv_summary, start=4):
    bg = (XL_LIGHT_RED  if any(k in metric for k in ["Risk", "Churned"])
          else XL_LIGHT_BLUE)
    tc = (XL_RED if any(k in metric for k in ["Risk", "Rate"]) else XL_BLACK)
    ws4.row_dimensions[i].height = 20
    for c_idx, (v, align) in enumerate(
            [(metric, "left"), (value, "center")], start=1):
        c = ws4.cell(row=i, column=c_idx, value=v)
        c.fill      = xl_fill(bg)
        c.font      = xl_font(bold=True, size=11,
                              color=(tc if c_idx == 2 else XL_BLACK))
        c.alignment = xl_align(align)
        c.border    = xl_border()

xl_section_title(ws4, 13, 1, "  HIGH-VALUE CHURN BY COUNTRY", 5,
                 bg=XL_DARK_BLUE)
xl_header_row(ws4, 14, 1, 5, bg=XL_MID_BLUE)
for col, h in enumerate(
        ["Country", "HV Customers", "HV Churned",
         "Churn Rate (%)", "Revenue at Risk (GBP)"], 1):
    ws4.cell(row=14, column=col, value=h)

hv_geo_xl = hv_xl.groupby("Geography", observed=True).apply(
    lambda x: pd.Series({
        "Count":   len(x),
        "Churned": x["Exited"].sum(),
        "Rate":    round(x["Exited"].mean() * 100, 1),
        "RevRisk": x.loc[x["Exited"] == 1, "Balance"].sum()
    })
).reset_index()

for i, (_, row_d) in enumerate(hv_geo_xl.iterrows(), start=15):
    rate    = row_d["Rate"]
    rate_bg = (XL_LIGHT_RED    if rate > 28
               else XL_LIGHT_ORANGE if rate > 20
               else XL_LIGHT_GREEN)
    alt_bg  = XL_GREY if i % 2 == 0 else XL_WHITE
    vals    = [str(row_d["Geography"]), int(row_d["Count"]),
               int(row_d["Churned"]),  f"{rate}%",
               f"GBP {row_d['RevRisk']:,.0f}"]
    for c_idx, v in enumerate(vals, 1):
        c = ws4.cell(row=i, column=c_idx, value=v)
        c.fill      = xl_fill(rate_bg if c_idx in (4, 5) else alt_bg)
        c.font      = xl_font(
            size=10, bold=(c_idx in (4, 5)),
            color=(XL_RED if (c_idx == 4 and rate > 28) else XL_BLACK))
        c.alignment = xl_align("center" if c_idx > 1 else "left")
        c.border    = xl_border()

xl_set_widths(ws4, {"A": 30, "B": 22, "C": 18, "D": 18, "E": 26})


# ── Sheet 5: Raw Segments ────────────────────
ws5 = wb.create_sheet("Raw Segments")
ws5.sheet_view.showGridLines = False

export_cols = [
    "CreditScore", "Geography", "Gender", "Age", "AgeGroup",
    "Tenure", "TenureGroup", "Balance", "BalanceSegment",
    "NumOfProducts", "HasCrCard", "IsActiveMember",
    "EstimatedSalary", "CreditBand", "IsHighValue", "Exited"
]
xl_section_title(ws5, 1, 1, "  FULL CUSTOMER SEGMENT DATA TABLE",
                 len(export_cols))
xl_header_row(ws5, 3, 1, len(export_cols))
for col_idx, col_name in enumerate(export_cols, 1):
    ws5.cell(row=3, column=col_idx, value=col_name)

export_df = df[export_cols].copy()
for row_idx, row_data in enumerate(export_df.itertuples(index=False), start=4):
    alt = row_idx % 2 == 0
    for col_idx, value in enumerate(row_data, 1):
        c = ws5.cell(row=row_idx, column=col_idx, value=value)
        c.fill      = xl_fill(XL_GREY if alt else XL_WHITE)
        c.font      = xl_font(size=9)
        c.alignment = xl_align("center")
        c.border    = xl_border()

for i, col_name in enumerate(export_cols):
    ws5.column_dimensions[get_column_letter(i+1)].width = max(len(col_name)+4, 12)
ws5.freeze_panes = "A4"


# ── Save workbook ────────────────────────────
report_name = f"Churn_Analysis_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
report_path = os.path.join(REPORTS_DIR, report_name)
wb.save(report_path)
print(f"    + Report saved ->  {report_path}")
print(f"      Sheets: {', '.join(wb.sheetnames)}")


# ══════════════════════════════════════════════
# FINAL SUMMARY
# ══════════════════════════════════════════════
print(f"""
{'=' * 60}
  PIPELINE COMPLETE  —  {datetime.now().strftime('%H:%M:%S')}
{'=' * 60}

  outputs/
  ├── charts/
  │   ├── 4a_overall_churn_donut.png
  │   ├── 4b_segment_churn_rates.png
  │   ├── 4c_churned_vs_retained_profile.png
  │   ├── 5a_gender_churn.png
  │   ├── 5b_geo_age_interaction.png
  │   ├── 5c_credit_band_churn.png
  │   ├── 6a_hv_vs_standard_churn.png
  │   ├── 6b_hv_churn_by_geography.png
  │   └── 6c_hv_balance_salary_scatter.png
  │
  └── reports/
      └── {report_name}
""")