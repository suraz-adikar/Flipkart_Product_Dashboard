
import streamlit as st
import plotly.express as px

from utils.data_loader import load_mysql_data, sidebar_filters, add_refresh_button


# Page configuration
st.set_page_config(
    page_title="Pricing Analysis",
    page_icon="💰",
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
    Pricing <span class="flipkart-yellow">Analysis</span> 💰
</div>

<div class="flipkart-subtitle">
    Analyze product pricing, retail values, selling prices,
    discounts and customer savings.
</div>

<div class="flipkart-line"></div>
""", unsafe_allow_html=True)


add_refresh_button()
# Load dataset
df = load_mysql_data()

# Apply dashboard filters
df = sidebar_filters(df)

if df.empty:
    st.warning("No products match the selected filters.")
    st.stop()

# --------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------


# ==========================================
# PROFESSIONAL PRICING KPI CARDS
# ==========================================

st.subheader("Pricing Performance")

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


total_products = len(df)
avg_retail_price = df["retail_price"].mean()
avg_discount_price = df["discount_price"].mean()
avg_discount = df["discount_percentage"].mean()
total_savings = df["discount_amount"].sum()

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Products", f"{total_products:,}")
c2.metric("Average Retail Price", f"₹{avg_retail_price:,.2f}")
c3.metric("Average Selling Price", f"₹{avg_discount_price:,.2f}")
c4.metric("Average Discount", f"{avg_discount:.2f}%")
c5.metric("Total Savings", f"₹{total_savings:,.2f}")

st.divider()

# --------------------------------
# RETAIL PRICE VS DISCOUNT PRICE
# --------------------------------

st.subheader("Retail Price vs Discount Price")

price_comparison = (
    df.groupby("category")[
        ["retail_price", "discount_price"]
    ]
    .mean()
    .reset_index()
)

price_comparison = price_comparison.melt(
    id_vars="category",
    value_vars=["retail_price", "discount_price"],
    var_name="price_type",
    value_name="average_price"
)

fig = px.bar(
    price_comparison,
    x="category",
    y="average_price",
    color="price_type",
    barmode="group",
    title="Average Retail Price vs Selling Price"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------
# DISCOUNT DISTRIBUTION
# --------------------------------

col1, col2 = st.columns(2)

with col1:

    st.subheader("Discount Percentage Distribution")

    fig = px.histogram(
        df,
        x="discount_percentage",
        nbins=30,
        title="Distribution of Product Discounts"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    st.subheader("Average Discount by Category")

    discount_category = (
        df.groupby("category")["discount_percentage"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        discount_category,
        x="category",
        y="discount_percentage",
        color="category",
        text_auto=".2f",
        title="Average Discount Percentage"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------
# TOP 10 DISCOUNTED PRODUCTS
# --------------------------------

st.subheader("Top 10 Products by Discount Percentage")

top_discounted = (
    df.nlargest(10, "discount_percentage")[
        [
            "product_name",
            "brand",
            "retail_price",
            "discount_price",
            "discount_percentage"
        ]
    ]
)

fig = px.bar(
    top_discounted,
    x="discount_percentage",
    y="product_name",
    orientation="h",
    color="discount_percentage",
    title="Top 10 Highest Discounted Products",
    text_auto=".2f"
)

fig.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig, use_container_width=True)

# --------------------------------
# PRODUCT PRICING TABLE
# --------------------------------

st.subheader("Product Pricing Details")

st.dataframe(
    df[
        [
            "product_name",
            "brand",
            "category",
            "retail_price",
            "discount_price",
            "discount_percentage",
            "discount_amount"
        ]
    ].sort_values(
        "discount_percentage",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)
