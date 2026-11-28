
import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data_loader import load_mysql_data, sidebar_filters, add_refresh_button


# Page configuration
st.set_page_config(
    page_title="Brand Analysis",
    page_icon="🏷️",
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
    Brand <span class="flipkart-yellow">Analysis</span> 🏷️
</div>

<div class="flipkart-subtitle">
    Analyze brand performance, product listings, pricing,
    discounts and customer engagement.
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


# Brand-wise summary
brand_summary = (
    df.groupby("brand")
    .agg(
        total_products=("product_id", "count"),
        average_price=("discount_price", "mean"),
        average_retail_price=("retail_price", "mean"),
        average_discount=("discount_percentage", "mean"),
        average_rating=("rating", "mean"),
        total_reviews=("num_reviews", "sum")
    )
    .reset_index()
)



# ==========================================
# PROFESSIONAL BRAND KPI CARDS
# ==========================================

st.subheader("📊 Brand Overview")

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

col1.metric("Total Brands", df["brand"].nunique())
col2.metric("Total Products", f"{len(df):,}")
col3.metric("Average Brand Rating", f"{df['rating'].mean():.2f} ⭐")
col4.metric("Average Discount", f"{df['discount_percentage'].mean():.2f}%")


st.divider()


# Top 10 brands by product count
st.subheader("🏆 Top 10 Brands by Product Count")

top_brands = (
    brand_summary
    .nlargest(10, "total_products")
    .sort_values("total_products", ascending=True)
)

fig1 = px.bar(
    top_brands,
    x="total_products",
    y="brand",
    orientation="h",
    color="total_products",
    text="total_products",
    title="Brands with the Most Product Listings"
)

st.plotly_chart(fig1, use_container_width=True)


# Brand pricing analysis
st.subheader("💰 Brand-wise Pricing Analysis")

top_price_brands = brand_summary.nlargest(10, "total_products")

fig2 = px.bar(
    top_price_brands,
    x="brand",
    y="average_price",
    color="brand",
    text_auto=".2s",
    title="Average Selling Price of Top 10 Brands"
)

fig2.update_yaxes(title="Average Selling Price (₹)")
st.plotly_chart(fig2, use_container_width=True)


# Brand ratings
st.subheader("⭐ Brand Rating Analysis")

top_rating_brands = (
    brand_summary[brand_summary["total_products"] >= 2]
    .nlargest(10, "average_rating")
)

fig3 = px.bar(
    top_rating_brands,
    x="brand",
    y="average_rating",
    color="brand",
    text_auto=".2f",
    title="Top 10 Highest Rated Brands (Minimum 2 Products)"
)

fig3.update_yaxes(title="Average Rating", range=[0, 5])
st.plotly_chart(fig3, use_container_width=True)


# Brand discount comparison
st.subheader("🎯 Brand-wise Discount Analysis")

top_discount_brands = brand_summary.nlargest(10, "average_discount")

fig4 = px.bar(
    top_discount_brands,
    x="brand",
    y="average_discount",
    color="brand",
    text_auto=".2f",
    title="Top 10 Brands by Average Discount"
)

fig4.update_yaxes(title="Average Discount (%)")
st.plotly_chart(fig4, use_container_width=True)


# Most reviewed products
st.subheader("📝 Most Reviewed Products by Brand")

top_reviewed = (
    df.nlargest(10, "num_reviews")
    [["brand", "product_name", "rating", "num_reviews", "discount_price"]]
)

st.dataframe(
    top_reviewed,
    use_container_width=True,
    hide_index=True
)


# Brand explorer
st.subheader("🔍 Brand Explorer")

brand_list = sorted(df["brand"].dropna().unique())

selected_brand = st.selectbox(
    "Select a Brand",
    brand_list
)

selected_brand_data = df[df["brand"] == selected_brand]

col1, col2, col3 = st.columns(3)

col1.metric("Products", f"{len(selected_brand_data):,}")
col2.metric(
    "Average Rating",
    f"{selected_brand_data['rating'].mean():.2f} ⭐"
)
col3.metric(
    "Average Selling Price",
    f"₹{selected_brand_data['discount_price'].mean():,.2f}"
)

st.dataframe(
    selected_brand_data[
        [
            "product_name",
            "category",
            "sub_category",
            "retail_price",
            "discount_price",
            "discount_percentage",
            "rating",
            "num_reviews"
        ]
    ],
    use_container_width=True,
    hide_index=True
)


# Complete brand performance table
st.subheader("📑 Brand Performance Summary")

display_summary = brand_summary.sort_values(
    "total_products",
    ascending=False
).copy()

display_summary.columns = [
    "Brand",
    "Total Products",
    "Average Selling Price (₹)",
    "Average Retail Price (₹)",
    "Average Discount (%)",
    "Average Rating",
    "Total Reviews"
]

st.dataframe(
    display_summary.round(2),
    use_container_width=True,
    hide_index=True
)


# Business insights
st.subheader("💡 Brand Business Insights")

leading_brand = brand_summary.loc[
    brand_summary["total_products"].idxmax()
]

highest_rated_brand = brand_summary.loc[
    brand_summary["average_rating"].idxmax()
]

highest_discount_brand = brand_summary.loc[
    brand_summary["average_discount"].idxmax()
]

col1, col2, col3 = st.columns(3)

col1.info(
    f"**Leading Brand**\n\n"
    f"{leading_brand['brand']}\n\n"
    f"{leading_brand['total_products']:,} products"
)

col2.success(
    f"**Highest Rated Brand**\n\n"
    f"{highest_rated_brand['brand']}\n\n"
    f"{highest_rated_brand['average_rating']:.2f} ⭐"
)

col3.warning(
    f"**Highest Average Discount**\n\n"
    f"{highest_discount_brand['brand']}\n\n"
    f"{highest_discount_brand['average_discount']:.2f}%"
)
