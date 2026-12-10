
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import zipfile

st.set_page_config(
    page_title="APL Logistics Dashboard",
    page_icon="📦",
    layout="wide"
)

# Corporate professional theme
st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
}
h1 {
    color: #12345A;
    font-weight: 800;
}
h2, h3 {
    color: #173B63;
    font-weight: 700;
}
[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #DCE5EF;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 3px 10px rgba(18, 52, 90, 0.06);
}
[data-testid="stMetricLabel"] {
    color: #52677F;
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: #12345A;
    font-weight: 800;
}
[data-testid="stSidebar"] {
    background-color: #EAF0F7;
}
hr {
    border-color: #DCE5EF;
}
[data-baseweb="tag"] {
    background-color: #12345A !important;
}
[data-baseweb="tag"] span {
    color: white !important;
}
[data-baseweb="select"] > div {
    border-color: #CBD7E5;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------
# LOAD DATASET FROM ZIP FILE
# --------------------------------

zip_path = os.path.join(
    os.path.dirname(__file__),
    "APL_Logistics_Supply_Chain_Project.zip"
)


@st.cache_data
def load_data(path):

    if not os.path.exists(path):
        raise FileNotFoundError(
            f"ZIP file not found: {path}. "
            "Please check that the ZIP file is uploaded to GitHub."
        )

    with zipfile.ZipFile(path, "r") as archive:

        csv_files = [
            name for name in archive.namelist()
            if os.path.basename(name) == "APL_Logistics_Cleaned.csv"
        ]

        if not csv_files:
            raise FileNotFoundError(
                "APL_Logistics_Cleaned.csv was not found inside the ZIP file."
            )

        with archive.open(csv_files[0]) as file:
            df = pd.read_csv(file, encoding="utf-8-sig")

    return df


df = load_data(zip_path)


# --------------------------------
# DASHBOARD HEADING
# --------------------------------

st.title("APL LOGISTICS")

st.subheader(
    "Interactive Supply Chain Analytics Dashboard"
)

st.caption(
    "Business Performance | Sales | Profitability | Delivery Analysis"
)

st.divider()


# --------------------------------
# SIDEBAR FILTERS
# --------------------------------

st.sidebar.header("Dashboard Filters")

market_options = sorted(
    df["Market"].dropna().unique()
)

region_options = sorted(
    df["Order Region"].dropna().unique()
)

segment_options = sorted(
    df["Customer Segment"].dropna().unique()
)

selected_markets = st.sidebar.multiselect(
    "Select Market",
    market_options,
    default=market_options
)

selected_regions = st.sidebar.multiselect(
    "Select Region",
    region_options,
    default=region_options
)

selected_segments = st.sidebar.multiselect(
    "Select Customer Segment",
    segment_options,
    default=segment_options
)

filtered_df = df[
    df["Market"].isin(selected_markets) &
    df["Order Region"].isin(selected_regions) &
    df["Customer Segment"].isin(selected_segments)
]


# --------------------------------
# KPI CALCULATIONS
# --------------------------------

total_sales = filtered_df["Sales"].sum()

total_profit = filtered_df[
    "Order Profit Per Order"
].sum()

total_customers = filtered_df[
    "Customer Id"
].nunique()

total_products = filtered_df[
    "Product Name"
].nunique()

avg_discount = (
    filtered_df["Order Item Discount Rate"].mean() * 100
)

late_risk = (
    filtered_df["Late_delivery_risk"].mean() * 100
)


# --------------------------------
# KPI CARDS
# --------------------------------

st.header("Key Performance Indicators")

c1, c2, c3 = st.columns(3)

c1.metric("Total Sales", f"${total_sales:,.2f}")
c2.metric("Total Profit", f"${total_profit:,.2f}")
c3.metric("Total Customers", f"{total_customers:,}")

c4, c5, c6 = st.columns(3)

c4.metric("Total Products", f"{total_products:,}")
c5.metric("Average Discount", f"{avg_discount:.2f}%")
c6.metric("Late Delivery Risk", f"{late_risk:.2f}%")

st.divider()


# --------------------------------
# SALES ANALYSIS
# --------------------------------

st.header("Sales Analysis")

sales_market = (
    filtered_df.groupby("Market", as_index=False)["Sales"]
    .sum()
    .sort_values("Sales", ascending=False)
)

fig1 = px.bar(
    sales_market,
    x="Market",
    y="Sales",
    title="Sales by Market",
    color_discrete_sequence=["#174A78"],
    template="plotly_white"
)

fig1.update_layout(
    template="plotly_white",
    font=dict(family="Arial", size=13, color="#173B63"),
    title_font=dict(size=20, color="#12345A"),
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(l=30, r=30, t=60, b=30),
    showlegend=False
)

fig1.update_traces(
    marker_line_color="white",
    marker_line_width=1
)

st.plotly_chart(fig1, use_container_width=True)


# --------------------------------
# PROFITABILITY ANALYSIS
# --------------------------------

st.header("Profitability Analysis")

profit_category = (
    filtered_df.groupby("Category Name", as_index=False)
    ["Order Profit Per Order"].sum()
    .sort_values("Order Profit Per Order", ascending=False)
    .head(10)
    .sort_values("Order Profit Per Order", ascending=True)
)

fig2 = px.bar(
    profit_category,
    x="Order Profit Per Order",
    y="Category Name",
    orientation="h",
    title="Top 10 Most Profitable Product Categories",
    template="plotly_white",
    color_discrete_sequence=["#174A78"],
    text_auto=".2s"
)

fig2.update_layout(
    font=dict(family="Arial", size=13, color="#173B63"),
    title_font=dict(size=20, color="#12345A"),
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(l=30, r=30, t=60, b=30),
    showlegend=False
)

st.plotly_chart(fig2, use_container_width=True)


# --------------------------------
# DELIVERY PERFORMANCE
# --------------------------------

st.header("Delivery Performance")

delivery_data = (
    filtered_df["Delivery Status"]
    .value_counts()
    .reset_index()
)

delivery_data.columns = [
    "Delivery Status",
    "Count"
]

fig3 = px.pie(
    delivery_data,
    names="Delivery Status",
    values="Count",
    title="Delivery Status Distribution",
    hole=0.4
)

fig3.update_layout(
    template="plotly_white",
    font=dict(family="Arial", size=13, color="#173B63"),
    title_font=dict(size=20, color="#12345A"),
    paper_bgcolor="white",
    margin=dict(l=30, r=30, t=60, b=30),
    legend_title_text="Delivery Status"
)

fig3.update_traces(
    marker=dict(line=dict(color="white", width=2)),
    textinfo="percent+label"
)

st.plotly_chart(fig3, use_container_width=True)

st.divider()


# --------------------------------
# BUSINESS INSIGHTS
# --------------------------------

st.header("Business Insights")

if not filtered_df.empty:

    top_market = (
        filtered_df.groupby("Market")["Sales"]
        .sum()
        .idxmax()
    )

    top_market_sales = (
        filtered_df.groupby("Market")["Sales"]
        .sum()
        .max()
    )

    top_category = (
        filtered_df.groupby("Category Name")
        ["Order Profit Per Order"]
        .sum()
        .idxmax()
    )

    top_category_profit = (
        filtered_df.groupby("Category Name")
        ["Order Profit Per Order"]
        .sum()
        .max()
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### Top Sales Market")

        st.success(f"{top_market}")

        st.metric(
            "Sales Generated",
            f"${top_market_sales:,.2f}"
        )

    with col2:

        st.markdown("### Most Profitable Category")

        st.success(f"{top_category}")

        st.metric(
            "Profit Generated",
            f"${top_category_profit:,.2f}"
        )

    st.markdown("### Delivery Observation")

    if late_risk >= 50:

        st.warning(
            f"Late delivery risk is {late_risk:.2f}%. "
            "Delivery performance needs attention."
        )

    else:

        st.info(
            f"Late delivery risk is {late_risk:.2f}%. "
            "Continue monitoring delivery performance."
        )

else:

    st.info(
        "No data available for the selected filters."
    )


# --------------------------------
# SHIPPING PERFORMANCE
# --------------------------------

st.divider()

st.header("Shipping Performance Analysis")

shipping_analysis = (
    filtered_df.groupby("Shipping Mode", as_index=False)
    .agg({
        "Days for shipping (real)": "mean",
        "Days for shipment (scheduled)": "mean"
    })
)

shipping_analysis = shipping_analysis.rename(
    columns={
        "Days for shipping (real)": "Actual Shipping Days",
        "Days for shipment (scheduled)": "Scheduled Shipping Days"
    }
)

shipping_chart = px.bar(
    shipping_analysis,
    x="Shipping Mode",
    y=[
        "Actual Shipping Days",
        "Scheduled Shipping Days"
    ],
    barmode="group",
    title="Actual vs Scheduled Shipping Days",
    color_discrete_sequence=[
        "#12345A",
        "#8AA6C1"
    ],
    template="plotly_white"
)

shipping_chart.update_layout(
    font=dict(family="Arial", size=13, color="#173B63"),
    title_font=dict(size=20, color="#12345A"),
    paper_bgcolor="white",
    plot_bgcolor="white"
)

st.plotly_chart(
    shipping_chart,
    use_container_width=True
)


# --------------------------------
# DOWNLOAD FILTERED DATA
# --------------------------------

st.divider()

st.header("Download Reports")

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8-sig")

st.download_button(
    label="Download Filtered Dataset (CSV)",
    data=csv_data,
    file_name="APL_Logistics_Filtered_Data.csv",
    mime="text/csv"
)


# --------------------------------
# DATASET PREVIEW
# --------------------------------

st.subheader("Filtered Dataset Preview")

st.dataframe(
    filtered_df.head(100),
    use_container_width=True
)

st.caption(
    "APL Logistics | Supply Chain Analytics Dashboard"
)
