
import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data_loader import load_mysql_data, sidebar_filters, add_refresh_button


# Page configuration
st.set_page_config(
    page_title="Seller Analysis",
    page_icon="🏪",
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
    Seller <span class="flipkart-yellow">Analysis</span> 🏪
</div>

<div class="flipkart-subtitle">
    Evaluate seller performance, product listings,
    pricing, customer ratings and inventory.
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


# Seller-wise performance summary
seller_summary = (
    df.groupby("seller_name")
    .agg(
        total_products=("product_id", "count"),
        average_price=("discount_price", "mean"),
        average_retail_price=("retail_price", "mean"),
        average_rating=("rating", "mean"),
        average_discount=("discount_percentage", "mean"),
        total_reviews=("num_reviews", "sum")
    )
    .reset_index()
)


# KPI metrics

# ==========================================
# PROFESSIONAL SELLER KPI CARDS
# ==========================================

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

col1.metric("Total Sellers", df["seller_name"].nunique())
col2.metric("Total Products", f"{len(df):,}")
col3.metric("Average Seller Rating", f"{df['rating'].mean():.2f} ⭐")
col4.metric("Average Selling Price", f"₹{df['discount_price'].mean():,.2f}")

st.divider()


# Top 10 sellers by product listings
st.subheader("🏆 Top 10 Sellers by Product Listings")

top_sellers = (
    seller_summary
    .nlargest(10, "total_products")
    .sort_values("total_products", ascending=True)
)

fig1 = px.bar(
    top_sellers,
    x="total_products",
    y="seller_name",
    orientation="h",
    color="total_products",
    text="total_products",
    title="Sellers with the Most Product Listings"
)

st.plotly_chart(fig1, use_container_width=True)


# Seller ratings
st.subheader("⭐ Seller-wise Rating Analysis")

top_rated_sellers = (
    seller_summary[seller_summary["total_products"] >= 2]
    .nlargest(10, "average_rating")
)

fig2 = px.bar(
    top_rated_sellers,
    x="seller_name",
    y="average_rating",
    color="seller_name",
    text_auto=".2f",
    title="Top 10 Sellers by Average Product Rating (Minimum 2 Products)"
)

fig2.update_yaxes(title="Average Rating", range=[0, 5])
st.plotly_chart(fig2, use_container_width=True)


# Seller pricing analysis
st.subheader("💰 Seller-wise Pricing Analysis")

fig3 = px.scatter(
    seller_summary,
    x="average_price",
    y="total_products",
    size="total_reviews",
    color="seller_name",
    hover_data=["average_rating", "average_discount"],
    title="Seller Product Listings vs Average Selling Price"
)

fig3.update_xaxes(title="Average Selling Price (₹)")
fig3.update_yaxes(title="Total Product Listings")
st.plotly_chart(fig3, use_container_width=True)


# Seller discount analysis
st.subheader("🎯 Seller-wise Discount Performance")

top_discount_sellers = seller_summary.nlargest(
    10, "average_discount"
)

fig4 = px.bar(
    top_discount_sellers,
    x="seller_name",
    y="average_discount",
    color="seller_name",
    text_auto=".2f",
    title="Top 10 Sellers by Average Discount"
)

fig4.update_yaxes(title="Average Discount (%)")
st.plotly_chart(fig4, use_container_width=True)


# Stock availability by seller
st.subheader("📦 Seller-wise Stock Availability")

stock_summary = (
    df.groupby(["seller_name", "stock_status"])
    .size()
    .reset_index(name="total_products")
)

top_stock_sellers = (
    seller_summary
    .nlargest(10, "total_products")["seller_name"]
)

stock_summary = stock_summary[
    stock_summary["seller_name"].isin(top_stock_sellers)
]

fig5 = px.bar(
    stock_summary,
    x="seller_name",
    y="total_products",
    color="stock_status",
    barmode="stack",
    title="Stock Distribution of Top 10 Sellers"
)

st.plotly_chart(fig5, use_container_width=True)


# Seller explorer
st.subheader("🔍 Seller Explorer")

seller_list = sorted(df["seller_name"].dropna().unique())

selected_seller = st.selectbox(
    "Select a Seller",
    seller_list
)

selected_seller_data = df[
    df["seller_name"] == selected_seller
]

col1, col2, col3 = st.columns(3)

col1.metric("Products Listed", f"{len(selected_seller_data):,}")
col2.metric(
    "Average Rating",
    f"{selected_seller_data['rating'].mean():.2f} ⭐"
)
col3.metric(
    "Average Discount",
    f"{selected_seller_data['discount_percentage'].mean():.2f}%"
)

st.dataframe(
    selected_seller_data[
        [
            "product_name",
            "brand",
            "category",
            "retail_price",
            "discount_price",
            "discount_percentage",
            "rating",
            "num_reviews",
            "stock_status"
        ]
    ],
    use_container_width=True,
    hide_index=True
)


# Complete seller performance table
st.subheader("📑 Seller Performance Summary")

display_summary = seller_summary.sort_values(
    "total_products",
    ascending=False
).copy()

display_summary.columns = [
    "Seller",
    "Total Products",
    "Average Selling Price (₹)",
    "Average Retail Price (₹)",
    "Average Rating",
    "Average Discount (%)",
    "Total Reviews"
]

st.dataframe(
    display_summary.round(2),
    use_container_width=True,
    hide_index=True
)


# Business insights
st.subheader("💡 Seller Business Insights")

leading_seller = seller_summary.loc[
    seller_summary["total_products"].idxmax()
]

highest_rated_seller = seller_summary.loc[
    seller_summary["average_rating"].idxmax()
]

highest_discount_seller = seller_summary.loc[
    seller_summary["average_discount"].idxmax()
]

col1, col2, col3 = st.columns(3)

col1.info(
    f"**Leading Seller**\n\n"
    f"{leading_seller['seller_name']}\n\n"
    f"{leading_seller['total_products']:,} products"
)

col2.success(
    f"**Highest Rated Seller**\n\n"
    f"{highest_rated_seller['seller_name']}\n\n"
    f"{highest_rated_seller['average_rating']:.2f} ⭐"
)

col3.warning(
    f"**Highest Average Discount**\n\n"
    f"{highest_discount_seller['seller_name']}\n\n"
    f"{highest_discount_seller['average_discount']:.2f}%"
)
