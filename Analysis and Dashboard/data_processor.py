import pandas as pd
import numpy as np


# ─────────────────────────────────────────────
# STEP 1 – LOAD & VALIDATE
# ─────────────────────────────────────────────
def load_and_validate(filepath: str) -> pd.DataFrame:
    df = pd.read_csv(filepath)

    print("=" * 55)
    print("DATA INGESTION & VALIDATION")
    print("=" * 55)
    print(f"\n  Rows loaded     : {len(df):,}")
    print(f"  Columns         : {len(df.columns)}")
    print(f"\n  Column list     : {list(df.columns)}")

    # ── Null check ──────────────────────────────────────────
    nulls = df.isnull().sum()
    print("\n Null values per column ──")
    print(nulls[nulls >= 0].to_string())

    # ── Binary field validation ──────────────────────────────
    binary_cols = ["HasCrCard", "IsActiveMember", "Exited"]
    print("\n  ── Binary field validation ──")
    for col in binary_cols:
        unique_vals = sorted(df[col].unique())
        status = "✓ OK" if set(unique_vals) <= {0, 1} else "✗ ISSUE"
        print(f"  {col:<20} unique={unique_vals}  {status}")

    # ── Geography check ──────────────────────────────────────
    geo_vals = sorted(df["Geography"].unique())
    print(f"\n Geography values : {geo_vals}")

    # ── NumOfProducts check ──────────────────────────────────
    prod_vals = sorted(df["NumOfProducts"].unique())
    print(f" NumOfProducts    : {prod_vals}")

    print("\n  Validation complete.\n")
    return df


# ─────────────────────────────────────────────
# STEP 2 – CLEAN & PREPARE
# ─────────────────────────────────────────────

def clean_and_prepare(df: pd.DataFrame) -> pd.DataFrame:
    """
    - Drop non-analytical columns
    - Cast types
    - Engineer segmentation columns
    """
    print("=" * 55)
    print("DATA CLEANING & PREPARATION")
    print("=" * 55)

    # Drop columns with no analytical value
    drop_cols = [c for c in ["Surname", "CustomerId", "Year"] if c in df.columns]
    df = df.drop(columns=drop_cols)
    print(f"\n  Dropped columns : {drop_cols}")

    # Cast categoricals
    df["Geography"] = df["Geography"].astype("category")
    df["Gender"]    = df["Gender"].astype("category")

    # ── AGE GROUPS ───────────────────────────────────────────
    age_bins   = [0, 30, 45, 60, 120]
    age_labels = ["<30", "30–45", "46–60", "60+"]
    df["AgeGroup"] = pd.cut(df["Age"], bins=age_bins,
                            labels=age_labels, right=True)

    # ── CREDIT SCORE BANDS ───────────────────────────────────
    cs_bins   = [299, 579, 719, 850]
    cs_labels = ["Low (300–579)", "Medium (580–719)", "High (720–850)"]
    df["CreditBand"] = pd.cut(df["CreditScore"], bins=cs_bins,
                              labels=cs_labels, right=True)

    # ── TENURE GROUPS ────────────────────────────────────────
    tenure_bins   = [-1, 2, 6, 10]
    tenure_labels = ["New (0–2 yrs)", "Mid-term (3–6 yrs)", "Long-term (7+ yrs)"]
    df["TenureGroup"] = pd.cut(df["Tenure"], bins=tenure_bins,
                               labels=tenure_labels, right=True)

    # ── BALANCE SEGMENTS ─────────────────────────────────────
    balance_median = df.loc[df["Balance"] > 0, "Balance"].median()

    def balance_segment(bal):
        if bal == 0:
            return "Zero Balance"
        elif bal <= balance_median:
            return "Low Balance"
        else:
            return "High Balance"

    df["BalanceSegment"] = df["Balance"].apply(balance_segment)
    df["BalanceSegment"] = pd.Categorical(
        df["BalanceSegment"],
        categories=["Zero Balance", "Low Balance", "High Balance"],
        ordered=True
    )

    # ── HIGH-VALUE FLAG (top 25% by Balance) ─────────────────
    balance_75th = df["Balance"].quantile(0.75)
    df["IsHighValue"] = (df["Balance"] >= balance_75th).astype(int)

    print(f"\n  Balance median (non-zero) : £{balance_median:,.0f}")
    print(f"  High-value threshold (P75): £{balance_75th:,.0f}")
    print(f"\n  New derived columns added :")
    new_cols = ["AgeGroup", "CreditBand", "TenureGroup", "BalanceSegment", "IsHighValue"]
    for c in new_cols:
        print(f"    • {c}")

    print("\n  Cleaning complete.\n")
    return df


# ─────────────────────────────────────────────
# PUBLIC HELPER – load everything in one call
# ─────────────────────────────────────────────

def get_processed_data(filepath: str) -> pd.DataFrame:
    """Convenience wrapper used by app.py and eda.py."""
    df = load_and_validate(filepath)
    df = clean_and_prepare(df)
    return df


# ─────────────────────────────────────────────
# STEP 3 – SEGMENTATION SUMMARY (console only)
# ─────────────────────────────────────────────

def segmentation_overview(df: pd.DataFrame):
    """Print segment sizes and churn rates for all 5 dimensions."""
    print("=" * 55)
    print("CUSTOMER SEGMENTATION OVERVIEW")
    print("=" * 55)

    segments = {
        "Geography"     : "Geography",
        "Age Group"     : "AgeGroup",
        "Credit Band"   : "CreditBand",
        "Tenure Group"  : "TenureGroup",
        "Bal. Segment"  : "BalanceSegment",
    }

    for label, col in segments.items():
        grp = df.groupby(col, observed=True)["Exited"].agg(
            Count="count", Churned="sum"
        )
        grp["Churn %"] = (grp["Churned"] / grp["Count"] * 100).round(1)
        grp["Share %"] = (grp["Count"] / len(df) * 100).round(1)
        print(f"\n  ── {label} ──")
        print(grp.to_string())
    print()


# ─────────────────────────────────────────────
# STEP 7 – KPI COMPUTATION
# ─────────────────────────────────────────────

def compute_kpis(df: pd.DataFrame) -> dict:
    """
    Returns a dictionary of all 5 KPIs defined in the BRD.
    Used by both eda.py (print) and app.py (display).
    """
    total       = len(df)
    churned     = df["Exited"].sum()
    overall_rate = churned / total * 100

    # Geographic Risk Index — churn rate per country
    geo_risk = (
        df.groupby("Geography", observed=True)["Exited"]
        .mean()
        .mul(100)
        .round(1)
        .to_dict()
    )

    # High-Value Churn Ratio
    hv_df   = df[df["IsHighValue"] == 1]
    hv_churn = hv_df["Exited"].mean() * 100

    # Engagement Drop Indicator — churn rate among inactive members
    inactive_churn = df[df["IsActiveMember"] == 0]["Exited"].mean() * 100
    active_churn   = df[df["IsActiveMember"] == 1]["Exited"].mean() * 100

    # Revenue at risk — sum of balances of churned high-value customers
    revenue_at_risk = df[(df["IsHighValue"] == 1) & (df["Exited"] == 1)]["Balance"].sum()

    return {
        "total_customers"   : total,
        "total_churned"     : int(churned),
        "overall_churn_rate": round(overall_rate, 2),
        "geo_risk_index"    : geo_risk,
        "hv_churn_ratio"    : round(hv_churn, 2),
        "inactive_churn"    : round(inactive_churn, 2),
        "active_churn"      : round(active_churn, 2),
        "revenue_at_risk"   : round(revenue_at_risk, 2),
    }
