import base64
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path
from data_processor import get_processed_data, compute_kpis

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="European Bank Churn Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY       = "#0D1B2A"
NAVY_MID   = "#1A2F45"
NAVY_LIGHT = "#1E3A5F"
ECB_BLUE   = "#003087"
ECB_GOLD   = "#F5B800"
ACCENT     = "#3B82F6"
BLUE  = "#4C9BE8"
RED        = "#EF4444"
GREEN      = "#10B981"
AMBER      = "#F59E0B"
MUTED      = "#94A3B8"
CARD_BG    = "#132338"
BORDER     = "#1E3A5F"
TEXT_MAIN  = "#F1F5F9"
TEXT_SUB   = "#94A3B8"

# Plotly shared layout defaults
PLOT_BG    = "rgba(13,27,42,0)"
PAPER_BG   = "rgba(13,27,42,0)"
FONT_COLOR = "#CBD5E1"
GRID_COLOR = "#1E3A5F"

# ══════════════════════════════════════════════
# GLOBAL CSS INJECTION
# ══════════════════════════════════════════════
st.markdown(f"""
<style>
/* ── Module section headers ─────────────────── */
.module-header {{
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 0 6px 0;
    border-bottom: 2px solid {ECB_GOLD};
    margin-bottom: 20px;
}}
.module-header .icon {{
    font-size: 22px;
}}
.module-header .title {{
    font-family: 'Playfair Display', serif;
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 0.02em;
}}
.module-header .subtitle {{
    font-size: 12px;
    color: {MUTED};
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-left: auto;
}}

/* ── Footer ──────────────────────────────────── */
.footer {{
    text-align: center;
    padding: 24px 0 12px 0;
    font-size: 12px;
    color: {MUTED};
    letter-spacing: 0.06em;
    border-top: 1px solid {BORDER};
    margin-top: 32px;
}}
.footer span {{
    color: {ECB_GOLD};
}}

</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# LOAD DATA  (cached so it runs only once)
# ─────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent

@st.cache_data
def load_data():
    return get_processed_data(BASE_DIR.parent/"European_Bank.csv")

@st.cache_data
def get_logo_b64():
    try:
        with open(BASE_DIR.parent/"Logo.jpg", "rb") as f:
            return base64.b64encode(f.read()).decode()
    except FileNotFoundError:
        return None

df_full  = load_data()
logo_b64 = get_logo_b64()

# ══════════════════════════════════════════════
# SIDEBAR – GLOBAL FILTERS
# ══════════════════════════════════════════════
with st.sidebar:
    # Logo
    if logo_b64:
        st.markdown(
            f"<div style='text-align:center;padding:12px 0 8px 0;'>"
            f"<img src='data:image/jpeg;base64,{logo_b64}' "
            f"style='width:160px;border-radius:10px;'/></div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f"<div style='text-align:center;font-size:36px;padding:16px;'>🏦</div>",
                    unsafe_allow_html=True)

    st.markdown(
        f"<div style='text-align:center;font-family:Playfair Display,serif;"
        f"font-size:15px;font-weight:600;"
        f"letter-spacing:0.04em;padding-bottom:4px;'>Churn Analytics</div>"
        f"<div style='text-align:center;font-size:11px;"
        f"letter-spacing:0.08em;text-transform:uppercase;'>European Retail Banking</div>",
        unsafe_allow_html=True,
    )

    st.markdown("<hr style='margin:16px 0;'>", unsafe_allow_html=True)

    st.markdown(" ")
    st.markdown(f"<div class='sidebar-section'>🌍 Geography</div>", unsafe_allow_html=True)
    selected_geo = st.multiselect(
        "", options=df_full["Geography"].cat.categories.tolist(),
        default=df_full["Geography"].cat.categories.tolist(),
        label_visibility="collapsed",
    )

    st.markdown(" ")
    st.markdown(f"<div class='sidebar-section'>👤 Gender</div>", unsafe_allow_html=True)
    selected_gender = st.multiselect(
        "", options=df_full["Gender"].cat.categories.tolist(),
        default=df_full["Gender"].cat.categories.tolist(),
        label_visibility="collapsed",
    )

    st.markdown(" ")
    st.markdown(f"<div class='sidebar-section'>🎂 Age Group</div>", unsafe_allow_html=True)
    selected_age = st.multiselect(
        "", options=df_full["AgeGroup"].cat.categories.tolist(),
        default=df_full["AgeGroup"].cat.categories.tolist(),
        label_visibility="collapsed",
    )

    st.markdown(" ")
    st.markdown(f"<div class='sidebar-section'>⚡ Member Activity</div>", unsafe_allow_html=True)
    active_filter = st.radio(
        "", options=["All", "Active Only", "Inactive Only"],
        index=0, label_visibility="collapsed",
    )

    st.markdown("<hr style='margin:16px 0;'>", unsafe_allow_html=True)
    st.markdown(
        f"<div style='font-size:13px;color:{MUTED};text-align:center;line-height:1.6;'>"
        f"<span  style='color:{ECB_GOLD}'>European Central Bank</span><br>"
        f"10,000 customer records<br>"
        f"France · Germany · Spain</div><br>",
        unsafe_allow_html=True,
    )

# ── Apply filters ────────────────────────────────────────────
df = df_full.copy()

if selected_geo:
    df = df[df["Geography"].isin(selected_geo)]
if selected_gender:
    df = df[df["Gender"].isin(selected_gender)]
if selected_age:
    df = df[df["AgeGroup"].isin(selected_age)]
if active_filter == "Active Only":
    df = df[df["IsActiveMember"] == 1]
elif active_filter == "Inactive Only":
    df = df[df["IsActiveMember"] == 0]

# Re-compute KPIs on filtered data
kpis = compute_kpis(df)

# ══════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════
st.markdown(
    "<h1 style='text-align:center;color:#1A3C6E;'>🏦 European Central Bank Customer Churn Analytics</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align:center;color:grey;font-size:15px;'>"
    "Segmentation-driven churn intelligence for European retail banking"
    "</p>",
    unsafe_allow_html=True,
)
st.markdown(" ")

# ══════════════════════════════════════════════
# MODULE 1 – OVERALL CHURN SUMMARY
# ══════════════════════════════════════════════
# st.subheader("📊 Module 1: Overall Churn Summary")
# st.markdown("---")
st.markdown("""
<div class='module-header'>
    <span class='icon'>📊</span>
    <span class='title'>Overall Churn Summary</span>
    <span class='subtitle'>Module 01</span>
</div>
""", unsafe_allow_html=True)

col1, col2, col3, col4, col5 = st.columns(5)

def kpi_card(col, title, value, delta=None, color=None):
    with col:
        st.metric(label=title, value=value, delta=delta)

kpi_card(col1, "Total Customers",    f"{kpis['total_customers']:,}")
kpi_card(col2, "Churned Customers",  f"{kpis['total_churned']:,}")
kpi_card(col3, "Overall Churn Rate", f"{kpis['overall_churn_rate']}%")
kpi_card(col4, "HV Churn Ratio",     f"{kpis['hv_churn_ratio']}%")
kpi_card(col5, "Revenue at Risk",    f"£{kpis['revenue_at_risk']/1e6:.2f}M")


st.markdown("")
k1, k2, k3 = st.columns(3)

# Segment Churn Rate - highest churn segment as headline
seg_churn = df.groupby("AgeGroup", observed=True)["Exited"].mean().mul(100).round(1)
top_seg   = seg_churn.idxmax()
top_rate  = seg_churn.max()
k1.metric("Segment Churn Rate (Peak)", f"{top_rate}%",
          delta=f"Highest: Age {top_seg}", delta_color="inverse")

# Geographic Risk Index - highest risk country
geo_risk    = kpis["geo_risk_index"]
top_country = max(geo_risk, key=geo_risk.get)
top_geo     = geo_risk[top_country]
k2.metric("Geographic Risk Index", f"{top_geo}%",
          delta=f"Highest risk: {top_country}", delta_color="inverse")

# Engagement Drop Indicator: gap between inactive and active churn
gap = round(kpis["inactive_churn"] - kpis["active_churn"], 1)
k3.metric("Engagement Drop Indicator",
          f"{kpis['inactive_churn']}% inactive",
          delta=f"+{gap}% vs active members", delta_color="inverse")

st.markdown("")

# ── Donut + Engagement side by side ──────────────────────────
c1, c2 = st.columns(2)

with c1:
    retained = kpis["total_customers"] - kpis["total_churned"]
    fig_donut = go.Figure(go.Pie(
        labels=["Retained", "Churned"],
        values=[retained, kpis["total_churned"]],
        hole=0.55,
        marker_colors=[BLUE, RED],
        textinfo="label+percent",
        textfont_size=13,
    ))
    fig_donut.update_layout(
        title="Churn vs Retained Split",
        showlegend=False,
        margin=dict(t=80, b=10, l=10, r=10),
        height=320,
    )
    st.plotly_chart(fig_donut, use_container_width=True)

with c2:
    engagement = pd.DataFrame({
        "Status": ["Active Members", "Inactive Members"],
        "Churn Rate (%)": [kpis["active_churn"], kpis["inactive_churn"]]
    })
    fig_eng = px.bar(
        engagement, x="Status", y="Churn Rate (%)",
        color="Status", color_discrete_map={
            "Active Members": BLUE, "Inactive Members": RED
        },
        title="Engagement Drop Indicator",
        text="Churn Rate (%)",
    )
    fig_eng.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig_eng.update_layout(showlegend=False, height=320,
                          margin=dict(t=80, b=10, l=10, r=10))
    fig_eng.update_yaxes(range=[0, engagement["Churn Rate (%)"].max() * 1.15])
    st.plotly_chart(fig_eng, use_container_width=True)
st.markdown(" ")

# ══════════════════════════════════════════════
# MODULE 2 – GEOGRAPHY-WISE CHURN
# ══════════════════════════════════════════════
# st.subheader("🌍 Module 2: Geography-wise Churn Visualisation")
st.markdown("""
<div class='module-header'>
    <span class='icon'>🌍</span>
    <span class='title'>Geography wise Churn Visualisation</span>
    <span class='subtitle'>Module 02</span>
</div>
""", unsafe_allow_html=True)

c1, c2 = st.columns(2)

with c1:
    # Churn rate by country
    geo_data = (
        df.groupby("Geography", observed=True)["Exited"]
        .agg(Count="count", Churned="sum")
        .reset_index()
    )
    geo_data["Churn Rate (%)"] = (geo_data["Churned"] / geo_data["Count"] * 100).round(1)

    fig_geo = px.bar(
        geo_data, x="Geography", y="Churn Rate (%)",
        color="Churn Rate (%)",
        color_continuous_scale=["#4C9BE8", "#E84C4C"],
        text="Churn Rate (%)",
        title="Geographic Risk Index: Churn Rate by Country",
    )
    fig_geo.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig_geo.update_layout(height=380, coloraxis_showscale=False,
                          margin=dict(t=60, b=10, l=10, r=10))
    fig_geo.update_yaxes(range=[0, geo_data["Churn Rate (%)"].max() * 1.15])
    st.plotly_chart(fig_geo, use_container_width=True)

with c2:
    # Churned count by country
    fig_geo2 = px.bar(
        geo_data, x="Geography", y="Churned",
        color="Geography",
        color_discrete_sequence=[BLUE, "#F4A460", RED],
        text="Churned",
        title="Total Churned Customers by Country",
    )
    fig_geo2.update_traces(textposition="outside")
    fig_geo2.update_layout(height=380, showlegend=False,
                           margin=dict(t=60, b=10, l=10, r=10))
    fig_geo2.update_yaxes(range=[0, geo_data["Churned"].max() * 1.15])
    st.plotly_chart(fig_geo2, use_container_width=True)

# Geo × Age heatmap
geo_age = (
    df.groupby(["Geography", "AgeGroup"], observed=True)["Exited"]
    .mean().mul(100).round(1).reset_index()
)
geo_age.columns = ["Geography", "AgeGroup", "Churn Rate (%)"]
pivot = geo_age.pivot(index="AgeGroup", columns="Geography", values="Churn Rate (%)")

fig_heat = px.imshow(
    pivot,
    color_continuous_scale=["#EBF5FB", "#E84C4C"],
    text_auto=True,
    title="Churn Rate Heatmap: Geography × Age Group",
    aspect="auto",
)
fig_heat.update_layout(height=320, margin=dict(t=60, b=10, l=10, r=10))
fig_heat.update_yaxes(range=[0, geo_data["Churned"].max() * 1.15])
st.plotly_chart(fig_heat, use_container_width=True)
st.markdown(" ")

# ══════════════════════════════════════════════
# MODULE 3 – AGE & TENURE CHURN COMPARISON
# ══════════════════════════════════════════════
# st.subheader("🎂 Module 3: Age & Tenure Churn Comparison")
st.markdown("""
<div class='module-header'>
    <span class='icon'>🎂</span>
    <span class='title'>Age & Tenure Churn Comparison</span>
    <span class='subtitle'>Module 03</span>
</div>
""", unsafe_allow_html=True)

c1, c2 = st.columns(2)

with c1:
    age_data = (
        df.groupby("AgeGroup", observed=True)["Exited"]
        .agg(Count="count", Churned="sum")
        .reset_index()
    )
    age_data["Churn Rate (%)"] = (age_data["Churned"] / age_data["Count"] * 100).round(1)

    fig_age = px.bar(
        age_data, x="AgeGroup", y="Churn Rate (%)",
        color="Churn Rate (%)",
        color_continuous_scale=["#4C9BE8", "#E84C4C"],
        text="Churn Rate (%)",
        title="Churn Rate by Age Group",
    )
    fig_age.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig_age.update_layout(height=370, coloraxis_showscale=False,
                          margin=dict(t=80, b=10, l=10, r=10))
    fig_age.update_yaxes(range=[0, age_data["Churn Rate (%)"].max() * 1.15])
    st.plotly_chart(fig_age, use_container_width=True)

with c2:
    tenure_data = (
        df.groupby("TenureGroup", observed=True)["Exited"]
        .agg(Count="count", Churned="sum")
        .reset_index()
    )
    tenure_data["Churn Rate (%)"] = (tenure_data["Churned"] / tenure_data["Count"] * 100).round(1)

    fig_tenure = px.line(
        tenure_data, x="TenureGroup", y="Churn Rate (%)",
        markers=True,
        title="Churn Rate across Tenure Groups",
        color_discrete_sequence=[RED],
    )
    fig_tenure.update_traces(line_width=3, marker_size=10)
    fig_tenure.update_layout(height=370, margin=dict(t=80, b=10, l=10, r=10))
    st.plotly_chart(fig_tenure, use_container_width=True)

# Gender × Geography churn comparison
gender_geo = (
    df.groupby(["Gender", "Geography"], observed=True)["Exited"]
    .mean().mul(100).round(1).reset_index()
)
gender_geo.columns = ["Gender", "Geography", "Churn Rate (%)"]

fig_gg = px.bar(
    gender_geo, x="Geography", y="Churn Rate (%)",
    color="Gender", barmode="group",
    color_discrete_map={"Male": BLUE, "Female": "#FF69B4"},
    text="Churn Rate (%)",
    title="Churn Rate by Gender × Geography",
)
fig_gg.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
fig_gg.update_layout(height=350, margin=dict(t=80, b=10, l=10, r=10))
fig_gg.update_yaxes(range=[0, gender_geo["Churn Rate (%)"].max() * 1.15])
st.plotly_chart(fig_gg, use_container_width=True)

# Credit Band comparison
credit_data = (
    df.groupby("CreditBand", observed=True)["Exited"]
    .agg(Count="count", Churned="sum")
    .reset_index()
)
credit_data["Churn Rate (%)"] = (credit_data["Churned"] / credit_data["Count"] * 100).round(1)

fig_credit = px.bar(
    credit_data, x="CreditBand", y="Churn Rate (%)",
    color="CreditBand",
    color_discrete_sequence=["#E84C4C", "#F4A460", "#4C9BE8"],
    text="Churn Rate (%)",
    title="Churn Rate by Credit Score Band",
)
fig_credit.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
fig_credit.update_layout(height=350, showlegend=False,
                         margin=dict(t=80, b=10, l=10, r=10))
fig_credit.update_yaxes(range=[0, credit_data["Churn Rate (%)"].max() * 1.15])
st.plotly_chart(fig_credit, use_container_width=True)
st.markdown(" ")

# ══════════════════════════════════════════════
# MODULE 4 – HIGH-VALUE CUSTOMER CHURN EXPLORER
# ══════════════════════════════════════════════
# st.subheader("💎 Module 4: High-Value Customer Churn Explorer")
st.markdown("""
<div class='module-header'>
    <span class='icon'>💎</span>
    <span class='title'>High-Value Customer Churn Explorer</span>
    <span class='subtitle'>Module 04</span>
</div>
""", unsafe_allow_html=True)

# Dynamic balance threshold slider
max_balance = int(df["Balance"].max())
threshold = st.slider(
    "Set High-Value Balance Threshold (£)",
    min_value=0,
    max_value=max_balance,
    value=int(df["Balance"].quantile(0.75)),
    step=5000,
    format="£%d",
)

hv_df      = df[df["Balance"] >= threshold]
hv_churned = hv_df[hv_df["Exited"] == 1]
hv_rate    = hv_churned.shape[0] / hv_df.shape[0] * 100 if len(hv_df) > 0 else 0
rev_risk   = hv_churned["Balance"].sum()

# Dynamic KPI row
k1, k2, k3, k4 = st.columns(4)
k1.metric("HV Customers",      f"{len(hv_df):,}")
k2.metric("HV Churned",        f"{len(hv_churned):,}")
k3.metric("HV Churn Rate",     f"{hv_rate:.1f}%")
k4.metric("Revenue at Risk",   f"£{rev_risk/1e6:.2f}M")

c1, c2 = st.columns(2)

with c1:
    # HV churn by geography
    hv_geo = (
        hv_df.groupby("Geography", observed=True)["Exited"]
        .agg(Count="count", Churned="sum")
        .reset_index()
    )
    hv_geo["Churn Rate (%)"] = (hv_geo["Churned"] / hv_geo["Count"] * 100).round(1)

    fig_hv_geo = px.bar(
        hv_geo, x="Geography", y="Churn Rate (%)",
        color="Geography",
        color_discrete_sequence=[BLUE, "#F4A460", RED],
        text="Churn Rate (%)",
        title="High-Value Churn Rate by Country",
    )
    fig_hv_geo.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig_hv_geo.update_layout(height=360, showlegend=False,
                              margin=dict(t=50, b=10, l=10, r=10))
    st.plotly_chart(fig_hv_geo, use_container_width=True)

with c2:
    # HV churn by age group
    hv_age = (
        hv_df.groupby("AgeGroup", observed=True)["Exited"]
        .agg(Count="count", Churned="sum")
        .reset_index()
    )
    hv_age["Churn Rate (%)"] = (hv_age["Churned"] / hv_age["Count"] * 100).round(1)

    fig_hv_age = px.bar(
        hv_age, x="AgeGroup", y="Churn Rate (%)",
        color="Churn Rate (%)",
        color_continuous_scale=["#4C9BE8", "#E84C4C"],
        text="Churn Rate (%)",
        title="High-Value Churn Rate by Age Group",
    )
    fig_hv_age.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig_hv_age.update_layout(height=360, coloraxis_showscale=False,
                              margin=dict(t=50, b=10, l=10, r=10))
    st.plotly_chart(fig_hv_age, use_container_width=True)

# Scatter: Balance vs Salary
fig_scatter = px.scatter(
    hv_df,
    x="EstimatedSalary", y="Balance",
    color=hv_df["Exited"].map({0: "Retained", 1: "Churned"}),
    color_discrete_map={"Retained": BLUE, "Churned": RED},
    opacity=0.6,
    title="High-Value Customers: Balance vs Estimated Salary (by Churn Status)",
    labels={"color": "Status", "EstimatedSalary": "Estimated Salary (£)", "Balance": "Account Balance (£)"},
    hover_data=["Age", "Geography", "NumOfProducts"],
)
fig_scatter.update_layout(height=420, margin=dict(t=60, b=20, l=10, r=10))
st.plotly_chart(fig_scatter, use_container_width=True)

# Raw data drill-down
with st.expander("📋 View Filtered High-Value Customer Data"):
    st.dataframe(
        hv_churned[["Age", "Geography", "Gender", "CreditScore",
                    "Balance", "EstimatedSalary", "NumOfProducts",
                    "IsActiveMember", "TenureGroup", "AgeGroup"]].reset_index(drop=True),
        use_container_width=True,
    )


# ── Footer ────────────────────────────────────
st.markdown(f"""
<div class='footer'>
    <span>European Central Bank</span> · Customer Churn Analytics Dashboard ·
    Built with Streamlit & Plotly · 10,000 customer records ·
    France · Germany · Spain
</div>
""", unsafe_allow_html=True)
# st.caption("🏦 European Bank Churn Analytics · Built with Streamlit & Plotly · Data: 10,000 customer records")