
import streamlit as st
import plotly.express as px

from utils.data_loader import load_mysql_data, sidebar_filters, add_refresh_button


# Page configuration
st.set_page_config(
    page_title="Category Analysis",
    page_icon="📂",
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
    Category <span class="flipkart-yellow">Analysis</span> 📂
</div>

<div class="flipkart-subtitle">
    Explore product categories, subcategories, pricing,
    discounts and inventory distribution.
</div>

<div class="flipkart-line"></div>
""", unsafe_allow_html=True)


add_refresh_button()
# Load dataset and apply filters
df = load_mysql_data()
df = sidebar_filters(df)

if df.empty:
    st.warning("No products found. Please adjust your filters.")
    st.stop()


# Category-wise summary
category_summary = (
    df.groupby("category")
    .agg(
        total_products=("product_id", "count"),
        average_price=("discount_price", "mean"),
        average_discount=("discount_percentage", "mean"),
        average_rating=("rating", "mean"),
        total_reviews=("num_reviews", "sum")
    )
    .reset_index()
)


# ==========================================
# PROFESSIONAL CATEGORY KPI CARDS
# ==========================================

st.subheader("📊 Category Overview")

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

col1.metric("Total Categories", df["category"].nunique())
col2.metric("Total Products", f"{len(df):,}")
col3.metric("Average Selling Price", f"₹{df['discount_price'].mean():,.2f}")
col4.metric("Average Rating", f"{df['rating'].mean():.2f} ⭐")

st.divider()


# Products by category
st.subheader("📦 Product Distribution by Category")

fig1 = px.bar(
    category_summary.sort_values("total_products", ascending=False),
    x="category",
    y="total_products",
    color="category",
    text_auto=True,
    title="Number of Products in Each Category"
)

st.plotly_chart(fig1, use_container_width=True)


# Pricing and discount analysis
st.subheader("💰 Category-wise Pricing and Discounts")

col1, col2 = st.columns(2)

with col1:
    fig2 = px.bar(
        category_summary,
        x="category",
        y="average_price",
        color="category",
        text_auto=".2s",
        title="Average Selling Price by Category"
    )
    fig2.update_yaxes(title="Average Selling Price (₹)")
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    fig3 = px.bar(
        category_summary,
        x="category",
        y="average_discount",
        color="category",
        text_auto=".2f",
        title="Average Discount by Category"
    )
    fig3.update_yaxes(title="Average Discount (%)")
    st.plotly_chart(fig3, use_container_width=True)


# Ratings analysis
st.subheader("⭐ Category-wise Customer Ratings")

fig4 = px.bar(
    category_summary,
    x="category",
    y="average_rating",
    color="category",
    text_auto=".2f",
    title="Average Customer Rating by Category"
)

fig4.update_yaxes(title="Average Rating", range=[0, 5])
st.plotly_chart(fig4, use_container_width=True)


# Subcategory analysis
st.subheader("📋 Top 10 Subcategories by Product Count")

subcategory_summary = (
    df.groupby(["category", "sub_category"])
    .size()
    .reset_index(name="total_products")
    .sort_values("total_products", ascending=False)
    .head(10)
)

fig5 = px.bar(
    subcategory_summary,
    x="total_products",
    y="sub_category",
    color="category",
    orientation="h",
    text="total_products",
    title="Top 10 Subcategories"
)

fig5.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig5, use_container_width=True)


# Stock availability
st.subheader("📦 Stock Availability by Category")

stock_summary = (
    df.groupby(["category", "stock_status"])
    .size()
    .reset_index(name="total_products")
)

fig6 = px.bar(
    stock_summary,
    x="category",
    y="total_products",
    color="stock_status",
    barmode="stack",
    title="Stock Distribution Across Categories"
)

st.plotly_chart(fig6, use_container_width=True)


# Category summary table
st.subheader("📑 Detailed Category Summary")

display_summary = category_summary.copy()

display_summary.columns = [
    "Category",
    "Total Products",
    "Average Selling Price (₹)",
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
st.subheader("💡 Category Business Insights")

largest_category = category_summary.loc[
    category_summary["total_products"].idxmax()
]

highest_rated_category = category_summary.loc[
    category_summary["average_rating"].idxmax()
]

highest_discount_category = category_summary.loc[
    category_summary["average_discount"].idxmax()
]

col1, col2, col3 = st.columns(3)

col1.info(
    f"**Largest Category**\n\n"
    f"{largest_category['category']}\n\n"
    f"{largest_category['total_products']:,} products"
)

col2.success(
    f"**Highest Rated Category**\n\n"
    f"{highest_rated_category['category']}\n\n"
    f"{highest_rated_category['average_rating']:.2f} ⭐"
)

col3.warning(
    f"**Highest Discount Category**\n\n"
    f"{highest_discount_category['category']}\n\n"
    f"{highest_discount_category['average_discount']:.2f}%"
)
