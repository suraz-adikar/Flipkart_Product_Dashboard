
import sys
from pathlib import Path

# Add the main project folder to Python's import path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

import streamlit as st
import pandas as pd

from utils.data_loader import load_mysql_data


st.set_page_config(
    page_title="Data Explorer",
    page_icon="🔎",
    layout="wide"
)

st.title("🔎 Product Data Explorer")
st.write("Explore, filter, and download product records from the MySQL database.")

# Load data
df = load_mysql_data()

if df.empty:
    st.warning("No product data found in the database.")
    st.stop()

# Sidebar filters
st.sidebar.header("Data Explorer Filters")

# Category filter
categories = sorted(df["category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Select Category",
    categories,
    default=categories
)

# Stock status filter
stock_statuses = sorted(df["stock_status"].dropna().unique().tolist())
selected_stock = st.sidebar.multiselect(
    "Select Stock Status",
    stock_statuses,
    default=stock_statuses
)

# Rating filter
min_rating = float(df["rating"].min())
max_rating = float(df["rating"].max())

rating_range = st.sidebar.slider(
    "Select Rating Range",
    min_value=min_rating,
    max_value=max_rating,
    value=(min_rating, max_rating),
    step=0.1
)

# Apply filters
filtered_df = df[
    (df["category"].isin(selected_categories)) &
    (df["stock_status"].isin(selected_stock)) &
    (df["rating"].between(rating_range[0], rating_range[1]))
]

# Results summary
col1, col2 = st.columns(2)

with col1:
    st.metric("Total Products", f"{len(df):,}")

with col2:
    st.metric("Filtered Products", f"{len(filtered_df):,}")

st.divider()

# Display filtered data
st.subheader("Filtered Product Records")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# Download filtered data
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data as CSV",
    data=csv_data,
    file_name="flipkart_filtered_products.csv",
    mime="text/csv"
)
