
import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data_loader import load_mysql_data, sidebar_filters, add_refresh_button


# Page configuration
st.set_page_config(
    page_title="Discount Analysis",
    page_icon="🎯",
    layout="wide"
)


# ==========================================
# FLIPKART-STYLE PAGE HEADER
# ==========================================

st.markdown("""
<style>
.flipkart-title {
    color: #FFFFFF;
    font-size: 32px;
    font-weight: 800;
    margin-bottom: 5px;
}

.flipkart-blue {
    color: #2874F0;
}

.flipkart-yellow {
    color: #FFE500;
}

.flipkart-subtitle {
    color: #B8B8B8;
    font-size: 15px;
    margin-top: 5px;
}

.flipkart-line {
    height: 4px;
    width: 100%;
    background: linear-gradient(
        90deg,
        #2874F0 75%,
        #FFE500 75%
    );
    border-radius: 5px;
    margin-top: 18px;
    margin-bottom: 22px;
}
</style>

<div class="flipkart-title">
    <span class="flipkart-blue">Flipkart</span>
    Discount <span class="flipkart-yellow">Analysis</span> 🎯
</div>

<div class="flipkart-subtitle">
    Explore discount strategies, product savings,
    discount levels and category-wise discount performance.
</div>

<div class="flipkart-line"></div>
""", unsafe_allow_html=True)


add_refresh_button()
# Load data and apply filters
df = load_mysql_data()
df = sidebar_filters(df)

if df.empty:
    st.warning("No products found. Please adjust your filters.")
    st.stop()


# Calculate discount metrics
total_products = len(df)
average_discount = df["discount_percentage"].mean()
total_savings = df["discount_amount"].sum()
highest_discount = df["discount_percentage"].max()
average_savings = df["discount_amount"].mean()



# ==========================================
# PROFESSIONAL DISCOUNT KPI CARDS
# ==========================================

st.subheader("📊 Discount Overview")

st.markdown("""
<style>
div[data-testid="stMetric"] {
    background-color: #202020;
    border: 1px solid #383838;
    padding: 20px 16px;
    border-radius: 12px;
    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.25);
}

div[data-testid="stMetricLabel"] {
    color: #B8B8B8;
    font-size: 14px;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF;
    font-size: 25px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Products", f"{total_products:,}")
col2.metric("Average Discount", f"{average_discount:.2f}%")
col3.metric("Total Customer Savings", f"₹{total_savings:,.2f}")
col4.metric("Highest Discount", f"{highest_discount:.2f}%")


st.divider()


# Discount distribution
st.subheader("📈 Discount Percentage Distribution")

fig1 = px.histogram(
    df,
    x="discount_percentage",
    nbins=30,
    title="Distribution of Product Discounts",
    labels={"discount_percentage": "Discount Percentage (%)"},
)

st.plotly_chart(fig1, use_container_width=True)


# Discount category segmentation
st.subheader("🎯 Discount Level Analysis")

df["discount_level"] = pd.cut(
    df["discount_percentage"],
    bins=[-float("inf"), 10, 25, 50, float("inf")],
    labels=["Low (0-10%)", "Medium (10-25%)", "High (25-50%)", "Very High (50%+)"],
    right=True
)

discount_level_summary = (
    df["discount_level"]
    .value_counts(sort=False)
    .reset_index()
)

discount_level_summary.columns = ["Discount Level", "Total Products"]

col1, col2 = st.columns(2)

with col1:
    fig2 = px.pie(
        discount_level_summary,
        names="Discount Level",
        values="Total Products",
        hole=0.45,
        title="Products by Discount Level"
    )
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    fig3 = px.bar(
        discount_level_summary,
        x="Discount Level",
        y="Total Products",
        color="Discount Level",
        text="Total Products",
        title="Product Count by Discount Level"
    )
    st.plotly_chart(fig3, use_container_width=True)


# Category-wise discount analysis
st.subheader("📂 Average Discount by Category")

category_discount = (
    df.groupby("category")["discount_percentage"]
    .mean()
    .reset_index()
    .sort_values("discount_percentage", ascending=False)
)

fig4 = px.bar(
    category_discount,
    x="category",
    y="discount_percentage",
    color="category",
    text_auto=".2f",
    title="Average Discount Percentage by Category"
)

fig4.update_yaxes(title="Average Discount (%)")
st.plotly_chart(fig4, use_container_width=True)


# Brand-wise discount analysis
st.subheader("🏷️ Top 10 Brands by Average Discount")

brand_discount = (
    df.groupby("brand")
    .agg(
        average_discount=("discount_percentage", "mean"),
        total_products=("product_id", "count")
    )
    .reset_index()
)

brand_discount = (
    brand_discount[brand_discount["total_products"] >= 2]
    .nlargest(10, "average_discount")
)

fig5 = px.bar(
    brand_discount,
    x="brand",
    y="average_discount",
    color="brand",
    text_auto=".2f",
    title="Brands Offering the Highest Average Discounts"
)

fig5.update_yaxes(title="Average Discount (%)")
st.plotly_chart(fig5, use_container_width=True)


# Discount vs rating relationship
st.subheader("⭐ Discount vs Customer Rating")

fig6 = px.scatter(
    df,
    x="discount_percentage",
    y="rating",
    color="category",
    hover_data=["product_name", "brand", "discount_price"],
    title="Relationship Between Discounts and Customer Ratings",
    opacity=0.6
)

st.plotly_chart(fig6, use_container_width=True)


# Top discounted products
st.subheader("🔥 Top 10 Highest Discounted Products")

top_discounted = (
    df.nlargest(10, "discount_percentage")
    [[
        "product_name",
        "brand",
        "category",
        "retail_price",
        "discount_price",
        "discount_percentage",
        "discount_amount",
        "rating"
    ]]
)

st.dataframe(
    top_discounted,
    use_container_width=True,
    hide_index=True
)


# Customer savings analysis
st.subheader("💰 Customer Savings Analysis")

col1, col2 = st.columns(2)

with col1:
    fig7 = px.box(
        df,
        x="category",
        y="discount_amount",
        color="category",
        title="Savings Distribution by Category"
    )
    fig7.update_yaxes(title="Discount Amount (₹)")
    st.plotly_chart(fig7, use_container_width=True)

with col2:
    fig8 = px.histogram(
        df,
        x="discount_amount",
        nbins=30,
        title="Distribution of Savings per Product"
    )
    fig8.update_xaxes(title="Discount Amount (₹)")
    st.plotly_chart(fig8, use_container_width=True)


# Discount summary table
st.subheader("📑 Discount Performance Summary")

discount_summary = (
    df.groupby("category")
    .agg(
        total_products=("product_id", "count"),
        average_discount=("discount_percentage", "mean"),
        maximum_discount=("discount_percentage", "max"),
        average_savings=("discount_amount", "mean"),
        total_savings=("discount_amount", "sum")
    )
    .reset_index()
)

discount_summary.columns = [
    "Category",
    "Total Products",
    "Average Discount (%)",
    "Maximum Discount (%)",
    "Average Savings (₹)",
    "Total Savings (₹)"
]

st.dataframe(
    discount_summary.round(2),
    use_container_width=True,
    hide_index=True
)


# Business insights
st.subheader("💡 Discount Business Insights")

highest_discount_category = discount_summary.loc[
    discount_summary["Average Discount (%)"].idxmax()
]

highest_savings_category = discount_summary.loc[
    discount_summary["Total Savings (₹)"].idxmax()
]

col1, col2, col3 = st.columns(3)

col1.info(
    f"**Average Discount**\n\n"
    f"{average_discount:.2f}%"
)

col2.success(
    f"**Highest Discount Category**\n\n"
    f"{highest_discount_category['Category']}\n\n"
    f"{highest_discount_category['Average Discount (%)']:.2f}%"
)

col3.warning(
    f"**Highest Total Savings Category**\n\n"
    f"{highest_savings_category['Category']}\n\n"
    f"₹{highest_savings_category['Total Savings (₹)']:,.2f}"
)
