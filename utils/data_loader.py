
import streamlit as st
import pandas as pd
from pathlib import Path

# Get the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset location
DATA_PATH = BASE_DIR / "data" / "other_products_cleaned.csv"


# Load dataset
@st.cache_data
def load_data():

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "product_id",
        "product_name",
        "category",
        "sub_category",
        "brand",
        "retail_price",
        "discount_price",
        "discount_percentage",
        "discount_amount",
        "price_difference",
        "rating",
        "num_reviews",
        "seller_name",
        "stock_status",
        "rating_category"
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    return df



@st.cache_data(ttl=60)
def load_mysql_data():
    """
    Load product data directly from MySQL.
    Cache results for 10 minutes.
    """

    from utils.sql_queries import load_products_from_mysql

    df = load_products_from_mysql()

    # Convert numeric columns to numeric data types
    numeric_columns = [
        "product_id",
        "retail_price",
        "discount_price",
        "discount_percentage",
        "discount_amount",
        "price_difference",
        "rating",
        "num_reviews"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    return df



def sidebar_filters(df):

    # ==========================================
    # SIDEBAR FILTER STYLING
    # ==========================================

    st.sidebar.markdown("""
    <style>
    section[data-testid="stSidebar"] {
        background-color: #151515;
    }

    section[data-testid="stSidebar"] h2 {
        color: #2874F0;
        font-size: 23px;
        font-weight: 800;
    }

    section[data-testid="stSidebar"] label {
        color: #E6E6E6;
        font-weight: 600;
    }

    section[data-testid="stSidebar"] [data-baseweb="select"] > div {
        background-color: #202020;
        border: 1px solid #383838;
        border-radius: 8px;
    }

    section[data-testid="stSidebar"] [data-baseweb="tag"] {
        background-color: #2874F0;
        color: white;
    }

    section[data-testid="stSidebar"] [data-testid="stSlider"] {
        padding-top: 5px;
        padding-bottom: 10px;
    }

    section[data-testid="stSidebar"] hr {
        border-color: #383838;
    }

    section[data-testid="stSidebar"] [data-testid="stMetric"] {
        background-color: #202020;
        border: 1px solid #383838;
        padding: 14px;
        border-radius: 10px;
    }

    section[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
        color: #B8B8B8;
    }

    section[data-testid="stSidebar"] [data-testid="stMetricValue"] {
        color: #FFE500;
        font-size: 26px;
        font-weight: 800;
    }

    .filter-heading {
        color: #2874F0;
        font-size: 23px;
        font-weight: 800;
        margin-bottom: 4px;
    }

    .filter-description {
        color: #B8B8B8;
        font-size: 12px;
        margin-bottom: 16px;
    }

    .filter-summary-title {
        color: #FFE500;
        font-size: 17px;
        font-weight: 700;
        margin-top: 5px;
    }
    </style>
    """, unsafe_allow_html=True)

    # ==========================================
    # FILTER HEADER
    # ==========================================

    st.sidebar.markdown("""
    <div class="filter-heading">⚙️ Dashboard Filters</div>
    <div class="filter-description">
        Customize your product analysis using the filters below.
    </div>
    """, unsafe_allow_html=True)

    total_products = len(df)

    # ==========================================
    # 1. CATEGORY FILTER
    # ==========================================

    categories = sorted(df["category"].dropna().unique())

    selected_categories = st.sidebar.multiselect(
        "📂 Category",
        categories,
        default=categories,
        key="filter_category"
    )

    filtered = df[df["category"].isin(selected_categories)]

    if filtered.empty:
        st.sidebar.caption("⚠️ No products match the selected filters.")
        return filtered

    # ==========================================
    # 2. SUB-CATEGORY FILTER
    # ==========================================

    sub_categories = sorted(
        filtered["sub_category"].dropna().unique()
    )

    selected_sub_categories = st.sidebar.multiselect(
        "📁 Sub-Category",
        sub_categories,
        default=sub_categories,
        key="filter_sub_category"
    )

    filtered = filtered[
        filtered["sub_category"].isin(selected_sub_categories)
    ]

    if filtered.empty:
        st.sidebar.caption("⚠️ No products match the selected filters.")
        return filtered

    # ==========================================
    # 3. BRAND FILTER
    # ==========================================

    brands = sorted(filtered["brand"].dropna().unique())

    selected_brands = st.sidebar.multiselect(
        "🏷️ Brand",
        brands,
        default=brands,
        key="filter_brand"
    )

    filtered = filtered[filtered["brand"].isin(selected_brands)]

    if filtered.empty:
        st.sidebar.caption("⚠️ No products match the selected filters.")
        return filtered

    # ==========================================
    # 4. SELLER FILTER
    # ==========================================

    sellers = sorted(filtered["seller_name"].dropna().unique())

    selected_sellers = st.sidebar.multiselect(
        "🏪 Seller",
        sellers,
        default=sellers,
        key="filter_seller"
    )

    filtered = filtered[
        filtered["seller_name"].isin(selected_sellers)
    ]

    if filtered.empty:
        st.sidebar.caption("⚠️ No products match the selected filters.")
        return filtered

    # ==========================================
    # 5. RATING RANGE FILTER
    # ==========================================

    min_rating = float(filtered["rating"].min())
    max_rating = float(filtered["rating"].max())

    if min_rating < max_rating:

        rating_range = st.sidebar.slider(
            "⭐ Rating Range",
            min_value=min_rating,
            max_value=max_rating,
            value=(min_rating, max_rating),
            step=0.1,
            key="filter_rating"
        )

        filtered = filtered[
            filtered["rating"].between(
                rating_range[0],
                rating_range[1]
            )
        ]

    if filtered.empty:
        st.sidebar.caption("⚠️ No products match the selected filters.")
        return filtered

    # ==========================================
    # 6. SELLING PRICE RANGE FILTER
    # ==========================================

    min_price = float(filtered["discount_price"].min())
    max_price = float(filtered["discount_price"].max())

    if min_price < max_price:

        price_range = st.sidebar.slider(
            "💰 Selling Price Range (₹)",
            min_value=min_price,
            max_value=max_price,
            value=(min_price, max_price),
            key="filter_price"
        )

        filtered = filtered[
            filtered["discount_price"].between(
                price_range[0],
                price_range[1]
            )
        ]

    if filtered.empty:
        st.sidebar.caption("⚠️ No products match the selected filters.")
        return filtered

    # ==========================================
    # 7. DISCOUNT PERCENTAGE RANGE
    # ==========================================

    min_discount = float(filtered["discount_percentage"].min())
    max_discount = float(filtered["discount_percentage"].max())

    if min_discount < max_discount:

        discount_range = st.sidebar.slider(
            "🎯 Discount Percentage Range (%)",
            min_value=min_discount,
            max_value=max_discount,
            value=(min_discount, max_discount),
            key="filter_discount"
        )

        filtered = filtered[
            filtered["discount_percentage"].between(
                discount_range[0],
                discount_range[1]
            )
        ]

    # ==========================================
    # FILTER SUMMARY
    # ==========================================

    st.sidebar.divider()

    st.sidebar.markdown(
        '<div class="filter-summary-title">📊 Filter Summary</div>',
        unsafe_allow_html=True
    )

    st.sidebar.metric(
        "Products Found",
        f"{len(filtered):,}"
    )

    percentage = (
        (len(filtered) / total_products) * 100
        if total_products > 0 else 0
    )

    st.sidebar.progress(percentage / 100)

    st.sidebar.caption(
        f"{len(filtered):,} out of {total_products:,} products "
        f"({percentage:.1f}%)"
    )

    return filtered




def add_refresh_button():

    st.sidebar.divider()

    if st.sidebar.button("🔄 Refresh MySQL Data", use_container_width=True):

        st.cache_data.clear()

        st.rerun()