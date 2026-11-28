
import streamlit as st
import plotly.express as px

from utils.data_loader import load_mysql_data, sidebar_filters, add_refresh_button

st.set_page_config(
    page_title="Business Overview",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# PROFESSIONAL PAGE HEADER
# ==========================================


# ==========================================
# FLIPKART-STYLE DASHBOARD HEADER
# ==========================================

st.markdown("""
<style>
.flipkart-title {
    color: #FFFFFF;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: 0.3px;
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
        #2874F0 0%,
        #2874F0 75%,
        #FFE500 75%,
        #FFE500 100%
    );
    border-radius: 5px;
    margin-top: 18px;
    margin-bottom: 22px;
}
</style>

<div class="flipkart-title">
    <span class="flipkart-blue">Flipkart</span>
    Product Analytics
    <span class="flipkart-yellow">&</span>
    Business Intelligence Dashboard
</div>

<div class="flipkart-subtitle">
    Your central platform for product insights, pricing intelligence,
    customer ratings and inventory performance.
</div>

<div class="flipkart-line"></div>
""", unsafe_allow_html=True)


# ==========================================
# REFRESH AND LOAD DATA
# ==========================================

add_refresh_button()

# Load dataset
df = load_mysql_data()

# Apply sidebar filters
df = sidebar_filters(df)

if df.empty:
    st.warning("No products match the selected filters.")
    st.stop()

# ==========================================
# KPI CALCULATIONS
# ==========================================

total_products = len(df)
avg_price = df["discount_price"].mean()
avg_rating = df["rating"].mean()
avg_discount = df["discount_percentage"].mean()
total_reviews = df["num_reviews"].sum()


# ==========================================
# PROFESSIONAL KPI CARDS
# ==========================================


st.subheader("Key Performance Indicators")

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

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    label="📦 Total Products",
    value=f"{total_products:,}"
)

c2.metric(
    label="💰 Average Selling Price",
    value=f"₹{avg_price:,.2f}"
)

c3.metric(
    label="⭐ Average Rating",
    value=f"{avg_rating:.2f} / 5"
)

c4.metric(
    label="🏷️ Average Discount",
    value=f"{avg_discount:.2f}%"
)

c5.metric(
    label="📝 Total Reviews",
    value=f"{total_reviews:,}"
)


st.divider()


# Products by category
col1, col2 = st.columns(2)

with col1:
    st.subheader("Products by Category")

    category_data = (
        df.groupby("category")
        .size()
        .reset_index(name="product_count")
    )

    fig = px.pie(
        category_data,
        names="category",
        values="product_count",
        hole=0.5,
        title="Category Distribution",
        color_discrete_sequence=[
            "#D62828",
            "#2878B5",
            "#20A39E",
            "#F4B942",
            "#9567C5"
        ]
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        marker=dict(
            line=dict(color="#101010", width=3)
        )
    )

    fig.update_layout(
        paper_bgcolor="#101010",
        plot_bgcolor="#101010",
        font=dict(color="#E6E6E6"),
        title=dict(font=dict(size=18, color="#FFFFFF")),
        legend=dict(font=dict(color="#E6E6E6")),
        margin=dict(t=55, b=20, l=20, r=20)
    )

    st.plotly_chart(
    fig,
    use_container_width=True,
    key="products_by_category_chart"
)

# Average rating by category
with col2:
    st.subheader("Average Rating by Category")

    rating_data = (
        df.groupby("category")["rating"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        rating_data,
        x="category",
        y="rating",
        color="category",
        text_auto=".2f"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# Top 10 brands
st.subheader("Top 10 Brands by Product Count")

brand_data = (
    df.groupby("brand")
    .size()
    .reset_index(name="product_count")
    .sort_values("product_count", ascending=False)
    .head(10)
)

fig = px.bar(
    brand_data,
    x="product_count",
    y="brand",
    orientation="h",
    text="product_count"
)

fig.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig, use_container_width=True)


# Stock distribution
st.subheader("Inventory Distribution")

stock_data = df["stock_status"].value_counts().reset_index()
stock_data.columns = ["stock_status", "count"]

fig = px.pie(
    stock_data,
    names="stock_status",
    values="count",
    hole=0.45,
    title="Stock Status Distribution",
    color_discrete_sequence=[
        "#D62828",
        "#2878B5",
        "#20A39E"
    ]
)

fig.update_traces(
    textposition="inside",
    textinfo="percent+label",
    marker=dict(
        line=dict(color="#101010", width=3)
    )
)

fig.update_layout(
    paper_bgcolor="#101010",
    plot_bgcolor="#101010",
    font=dict(color="#E6E6E6"),
    title=dict(font=dict(size=18, color="#FFFFFF")),
    legend=dict(font=dict(color="#E6E6E6")),
    margin=dict(t=55, b=20, l=20, r=20)
)

st.plotly_chart(
    fig,
    use_container_width=True,
    key="inventory_distribution_chart"
)


# ==========================================
# PRODUCT TABLE
# ==========================================

st.divider()

st.header("📦 Product Performance Details")

st.write("Explore products based on ratings, reviews and pricing.")

# Select table sorting method
sort_option = st.selectbox(
    "Sort Products By",
    [
        "Most Reviewed",
        "Highest Rated",
        "Highest Discount",
        "Lowest Selling Price"
    ]
)

# Sort dataset
if sort_option == "Most Reviewed":
    product_table = df.sort_values(
        "num_reviews", ascending=False
    )

elif sort_option == "Highest Rated":
    product_table = df.sort_values(
        "rating", ascending=False
    )

elif sort_option == "Highest Discount":
    product_table = df.sort_values(
        "discount_percentage", ascending=False
    )

else:
    product_table = df.sort_values(
        "discount_price", ascending=True
    )

# Display top 20 products

st.dataframe(
    product_table[
        [
            "product_name",
            "brand",
            "category",
            "retail_price",
            "discount_price",
            "discount_percentage",
            "rating",
            "num_reviews"
        ]
    ],
    use_container_width=True,
    hide_index=True,
    height=500,
    column_config={
        "product_name": st.column_config.TextColumn(
            "Product Name",
            width="large"
        ),
        "brand": st.column_config.TextColumn(
            "Brand",
            width="medium"
        ),
        "category": st.column_config.TextColumn(
            "Category"
        ),
        "retail_price": st.column_config.NumberColumn(
            "Retail Price",
            format="₹%.2f"
        ),
        "discount_price": st.column_config.NumberColumn(
            "Selling Price",
            format="₹%.2f"
        ),
        "discount_percentage": st.column_config.NumberColumn(
            "Discount",
            format="%.1f%%"
        ),
        "rating": st.column_config.NumberColumn(
            "Rating",
            format="%.2f ⭐"
        ),
        "num_reviews": st.column_config.NumberColumn(
            "Reviews",
            format="%d"
        )
    }
)



# ==========================================
# KEY BUSINESS INSIGHTS
# ==========================================

st.divider()

st.header("💡 Key Business Insights")

# Category with highest number of products
category_counts = df["category"].value_counts()

top_category = category_counts.idxmax()
top_category_count = category_counts.max()

# Highest average-rated category
category_ratings = df.groupby("category")["rating"].mean()

best_rated_category = category_ratings.idxmax()
best_rating = category_ratings.max()

# Brand with most products
brand_counts = df["brand"].value_counts()

top_brand = brand_counts.idxmax()
top_brand_count = brand_counts.max()

# Average discount
average_discount = df["discount_percentage"].mean()

# Stock distribution
stock_counts = df["stock_status"].value_counts()

most_common_stock = stock_counts.idxmax()
stock_count = stock_counts.max()

# Display insights
col1, col2 = st.columns(2)

with col1:
    st.info(
        f"""
        **Largest Product Category**

        {top_category} has the highest number of products,
        with {top_category_count:,} listings.
        """
    )

    st.success(
        f"""
        **Highest Rated Category**

        {best_rated_category} has the highest average
        rating of {best_rating:.2f} ⭐.
        """
    )

    st.warning(
        f"""
        **Leading Brand by Listings**

        {top_brand} has {top_brand_count:,} products.
        """
    )

with col2:
    st.info(
        f"""
        **Average Discount**

        Products have an average discount of
        {average_discount:.2f}%.
        """
    )

    st.success(
        f"""
        **Most Common Stock Status**

        {most_common_stock} accounts for
        {stock_count:,} products.
        """
    )


# ==========================================
# DASHBOARD FOOTER
# ==========================================

st.divider()

footer1, footer2, footer3 = st.columns(3)

with footer1:
    st.caption("🗄️ DATA SOURCE")
    st.write("MySQL | flipkart_db")

with footer2:
    st.caption("📦 PRODUCTS ANALYSED")
    st.write(f"{len(df):,} products")

with footer3:
    st.caption("⚙️ TECHNOLOGIES")
    st.write("Python | Streamlit | Plotly | MySQL")

st.divider()

st.markdown(
    "<center style='color: #777777; font-size: 12px;'>"
    "Flipkart Product Analytics & Business Intelligence Dashboard"
    " | Portfolio Project"
    "</center>",
    unsafe_allow_html=True
)
