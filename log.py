
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Machine Sales Dashboard",
    page_icon="🚜",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}
[data-testid="stMetric"] {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #E5EAF2;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}
[data-testid="stMetricLabel"] {
    color: #64748B;
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: #173B65;
    font-weight: 700;
}
h1 {
    color: #173B65;
    font-weight: 800;
}
h2, h3 {
    color: #173B65;
}
section[data-testid="stSidebar"] {
    background-color: #173B65;
}
section[data-testid="stSidebar"] * {
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    df = pd.read_excel("bok.xlsx", sheet_name="Sheet1")

    df.columns = df.columns.astype(str).str.strip().str.lower()

    df = df.rename(columns={
        "costmer name": "customer_name",
        "machin": "machine"
    })

    required = ["date", "customer_name", "city", "machine", "price"]

    missing = [c for c in required if c not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df["date"] = pd.to_datetime(
        df["date"], dayfirst=True, errors="coerce"
    )

    df["price"] = pd.to_numeric(
        df["price"], errors="coerce"
    )

    df = df.dropna(subset=["date", "price"])

    for col in ["customer_name", "city", "machine"]:
        df[col] = df[col].astype(str).str.strip().str.title()

    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Excel loading error: {e}")
    st.stop()

# ---------------- SIDEBAR ----------------
st.sidebar.title("🚜 MACHINE SALES")
st.sidebar.write("Analytics Dashboard")
st.sidebar.divider()

st.sidebar.subheader("📊 Dashboard Filters")

cities = st.sidebar.multiselect(
    "Select City",
    options=sorted(df["city"].unique()),
    default=sorted(df["city"].unique())
)

machines = st.sidebar.multiselect(
    "Select Machine",
    options=sorted(df["machine"].unique()),
    default=sorted(df["machine"].unique())
)

customers = st.sidebar.multiselect(
    "Select Customer",
    options=sorted(df["customer_name"].unique()),
    default=sorted(df["customer_name"].unique())
)

# Apply filters
filtered_df = df[
    (df["city"].isin(cities)) &
    (df["machine"].isin(machines)) &
    (df["customer_name"].isin(customers))
].copy()

# ---------------- HEADER ----------------
st.title("🚜 Machine Sales Analytics")
st.write("Professional Machine Sales & Customer Performance Dashboard")

st.divider()

if filtered_df.empty:
    st.warning("No data available. Please change your filters.")
    st.stop()

# ---------------- KPI CARDS ----------------
total_revenue = filtered_df["price"].sum()
total_customers = filtered_df["customer_name"].nunique()
total_machines = filtered_df["machine"].nunique()
total_cities = filtered_df["city"].nunique()

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "💰 Total Revenue",
    f"₹{total_revenue:,.0f}"
)

c2.metric(
    "👥 Total Customers",
    total_customers
)

c3.metric(
    "🚜 Machine Types",
    total_machines
)

c4.metric(
    "🏙️ Total Cities",
    total_cities
)

st.divider()

# ---------------- MACHINE SALES ----------------
st.subheader("📊 Machine Performance")

machine_sales = (
    filtered_df.groupby("machine", as_index=False)["price"]
    .sum()
    .sort_values("price", ascending=False)
)

city_sales = (
    filtered_df.groupby("city", as_index=False)["price"]
    .sum()
    .sort_values("price", ascending=False)
)

col1, col2 = st.columns(2)

with col1:
    fig1 = px.bar(
        machine_sales,
        x="machine",
        y="price",
        color="machine",
        text_auto=",.0f",
        title="Machine Wise Revenue",
        template="plotly_white"
    )

    fig1.update_layout(
        showlegend=False,
        xaxis_title="Machine",
        yaxis_title="Revenue (₹)",
        margin=dict(t=60, b=20)
    )

    st.plotly_chart(fig1, use_container_width=True)

with col2:
    fig2 = px.pie(
        city_sales,
        names="city",
        values="price",
        hole=0.55,
        title="City Wise Revenue",
        template="plotly_white"
    )

    fig2.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(fig2, use_container_width=True)

# ---------------- DAILY SALES ----------------
st.divider()
st.subheader("📈 Daily Sales Trend")

daily_sales = (
    filtered_df.groupby("date", as_index=False)["price"]
    .sum()
    .sort_values("date")
)

fig3 = px.line(
    daily_sales,
    x="date",
    y="price",
    markers=True,
    title="Daily Revenue Analysis",
    template="plotly_white"
)

fig3.update_traces(
    line=dict(width=3),
    marker=dict(size=9)
)

fig3.update_layout(
    xaxis_title="Date",
    yaxis_title="Revenue (₹)"
)

st.plotly_chart(fig3, use_container_width=True)

# ---------------- CUSTOMER ANALYSIS ----------------
st.divider()
st.subheader("👥 Customer Sales Analysis")

customer_sales = (
    filtered_df.groupby("customer_name", as_index=False)["price"]
    .sum()
    .sort_values("price", ascending=False)
)

fig4 = px.bar(
    customer_sales,
    x="customer_name",
    y="price",
    color="price",
    title="Customer Wise Revenue",
    template="plotly_white",
    text_auto=",.0f"
)

st.plotly_chart(fig4, use_container_width=True)

# ---------------- DATA TABLE ----------------
st.divider()
st.subheader("📋 Complete Sales Records")

st.dataframe(
    filtered_df.sort_values("date", ascending=False),
    use_container_width=True,
    hide_index=True
)

# ---------------- DOWNLOAD ----------------
csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "📥 Download Sales Report",
    data=csv,
    file_name="machine_sales_report.csv",
    mime="text/csv"
)

st.success("✅ Machine Sales Dashboard Loaded Successfully!")
