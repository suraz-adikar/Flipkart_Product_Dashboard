
import streamlit as st
import plotly.express as px

from utils.data_loader import load_mysql_data, sidebar_filters, add_refresh_button

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Product Analysis",
    page_icon="📦",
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
    Product <span class="flipkart-yellow">Analysis</span> 📦
</div>

<div class="flipkart-subtitle">
    Analyze individual product performance, customer ratings,
    reviews and selling prices.
</div>

<div class="flipkart-line"></div>
""", unsafe_allow_html=True)

# ==========================================
# LOAD DATA
# ==========================================

add_refresh_button()
df = load_mysql_data()

# Apply shared dashboard filters
df = sidebar_filters(df)

if df.empty:
    st.warning("No products match the selected filters.")
    st.stop()

# ==========================================
# KPI CARDS
# ==========================================

st.subheader("Product Performance KPIs")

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
average_rating = df["rating"].mean()
total_reviews = df["num_reviews"].sum()
average_price = df["discount_price"].mean()
average_discount = df["discount_percentage"].mean()

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Products", f"{total_products:,}")
c2.metric("Average Rating", f"{average_rating:.2f} ⭐")
c3.metric("Total Reviews", f"{total_reviews:,}")
c4.metric("Average Selling Price", f"₹{average_price:,.2f}")
c5.metric("Average Discount", f"{average_discount:.2f}%")

st.divider()

# ==========================================
# TOP PRODUCTS BY REVIEWS
# ==========================================

st.header("Top Performing Products")

col1, col2 = st.columns(2)

with col1:

    st.subheader("Top 10 Most Reviewed Products")

    top_reviewed = (
        df.nlargest(10, "num_reviews")
    )

    fig = px.bar(
        top_reviewed,
        x="num_reviews",
        y="product_name",
        orientation="h",
        color="num_reviews",
        text="num_reviews",
        title="Products with Most Customer Reviews"
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    st.subheader("Top 10 Highest Rated Products")

    top_rated = (
        df.sort_values(
            ["rating", "num_reviews"],
            ascending=[False, False]
        )
        .head(10)
    )

    fig = px.bar(
        top_rated,
        x="rating",
        y="product_name",
        orientation="h",
        color="rating",
        text_auto=".2f",
        title="Highest Rated Products"
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ==========================================
# RATING DISTRIBUTION
# ==========================================

st.header("Customer Rating Analysis")

col1, col2 = st.columns(2)

with col1:

    st.subheader("Rating Distribution")

    fig = px.histogram(
        df,
        x="rating",
        nbins=20,
        title="Distribution of Product Ratings"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    st.subheader("Products by Rating Category")

    rating_data = (
        df["rating_category"]
        .value_counts()
        .reset_index()
    )

    rating_data.columns = ["rating_category", "product_count"]

    fig = px.pie(
        rating_data,
        names="rating_category",
        values="product_count",
        hole=0.45,
        title="Rating Category Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ==========================================
# PRODUCT SEARCH
# ==========================================

st.header("Product Explorer")

search = st.text_input(
    "Search by Product Name",
    placeholder="Enter a product name..."
)

product_results = df.copy()

if search:
    product_results = product_results[
        product_results["product_name"].str.contains(
            search,
            case=False,
            na=False,
            regex=False
        )
    ]

st.caption(f"Found {len(product_results):,} products")

st.dataframe(
    product_results[
        [
            "product_id",
            "product_name",
            "brand",
            "category",
            "sub_category",
            "retail_price",
            "discount_price",
            "rating",
            "num_reviews",
            "seller_name"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

# ==========================================
# BUSINESS INSIGHTS
# ==========================================

st.divider()

st.header("Product Business Insights")

best_reviewed = df.loc[df["num_reviews"].idxmax()]
highest_rated = df.loc[df["rating"].idxmax()]

col1, col2 = st.columns(2)

with col1:

    st.info(
        f"""
        **Most Reviewed Product**

        {best_reviewed['product_name']}

        Customer Reviews: {best_reviewed['num_reviews']:,}
        """
    )

with col2:

    st.success(
        f"""
        **Highest Rated Product**

        {highest_rated['product_name']}

        Rating: {highest_rated['rating']:.2f} ⭐
        """
    )
