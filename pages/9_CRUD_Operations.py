
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

import streamlit as st
import pandas as pd

from utils.db_connection import get_connection

st.set_page_config(
    page_title="CRUD Operations",
    page_icon="🛠️",
    layout="wide"
)

st.title("🛠️ Product Management")
st.write("Create, view, update and delete products directly in MySQL.")

connection = get_connection()

# Clear any pending results from previous queries
connection.consume_results()


# ==========================================
# LOAD PRODUCT DATA
# ==========================================

def load_products():

    query = """
        SELECT
            p.product_id,
            p.product_name,
            c.category_name AS category,
            c.sub_category_name AS sub_category,
            p.brand,
            p.retail_price,
            p.discount_price,
            p.rating,
            p.seller_name,
            p.stock_status
        FROM flipkart_products p
        LEFT JOIN category_catalog c
            ON p.category_id = c.category_id
        ORDER BY p.product_id
    """

    cursor = connection.cursor(
        dictionary=True,
        buffered=True
    )

    try:
        cursor.execute(query)
        return pd.DataFrame(cursor.fetchall())
    finally:
        cursor.close()


df = load_products()


# ==========================================
# SUCCESS MESSAGES
# ==========================================

if st.session_state.get("create_success", False):
    st.success("Product added successfully!")
    st.session_state["create_success"] = False

if st.session_state.get("update_success", False):
    st.success("Product updated successfully!")
    st.session_state["update_success"] = False

if st.session_state.get("delete_success", False):
    deleted_id = st.session_state.get("deleted_product_id")
    st.success(f"Product {deleted_id} deleted successfully!")
    st.session_state["delete_success"] = False


# ==========================================
# TOP NAVIGATION
# ==========================================

st.divider()


# ==========================================
# TOP NAVIGATION BUTTONS
# ==========================================

if "crud_operation" not in st.session_state:
    st.session_state["crud_operation"] = "Read"

st.subheader("Choose an Operation")

# Style only the four navigation buttons
st.markdown("""
<style>
.st-key-crud_nav button {
    background-color: #D62828 !important;
    color: white !important;
    border: 1px solid #D62828 !important;
    border-radius: 8px !important;
    min-height: 48px;
    font-weight: 600 !important;
}

.st-key-crud_nav button p {
    color: white !important;
}

.st-key-crud_nav button:hover {
    background-color: #A91D1D !important;
    border-color: #A91D1D !important;
}
</style>
""", unsafe_allow_html=True)

with st.container(key="crud_nav"):

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("📋 Read", use_container_width=True):
            st.session_state["crud_operation"] = "Read"

    with col2:
        if st.button("➕ Create", use_container_width=True):
            st.session_state["crud_operation"] = "Create"

    with col3:
        if st.button("✏️ Update", use_container_width=True):
            st.session_state["crud_operation"] = "Update"

    with col4:
        if st.button("🗑️ Delete", use_container_width=True):
            st.session_state["crud_operation"] = "Delete"

operation = st.session_state["crud_operation"]

st.divider()
# ==========================================
# READ
# ==========================================

if operation == "Read":

    st.subheader("📋 View Product Records")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Products", f"{len(df):,}")

    with col2:
        st.metric(
            "Unique Brands",
            f"{df['brand'].nunique():,}" if not df.empty else "0"
        )


# ==========================================
# CREATE
# ==========================================

elif operation == "Create":

    st.subheader("➕ Add New Product")

    category_cursor = connection.cursor(
        dictionary=True,
        buffered=True
    )

    try:
        category_cursor.execute("""
            SELECT category_id, category_name, sub_category_name
            FROM category_catalog
            ORDER BY category_name, sub_category_name
        """)

        categories = category_cursor.fetchall()

    finally:
        category_cursor.close()

    category_options = {
        f"{item['category_name']} - {item['sub_category_name']} (ID: {item['category_id']})":
        item["category_id"]
        for item in categories
    }

    if not categories:
        st.error("No categories available.")

    else:

        with st.form("add_product_form"):

            product_id = st.number_input(
                "Product ID",
                min_value=1,
                step=1
            )

            product_name = st.text_input("Product Name")

            selected_category = st.selectbox(
                "Category",
                list(category_options.keys())
            )

            brand = st.text_input("Brand")

            retail_price = st.number_input(
                "Retail Price",
                min_value=0.0,
                step=100.0
            )

            discount_price = st.number_input(
                "Discount Price",
                min_value=0.0,
                step=100.0
            )

            rating = st.number_input(
                "Rating",
                min_value=0.0,
                max_value=5.0,
                step=0.1
            )

            seller_name = st.text_input("Seller Name")

            stock_status = st.selectbox(
                "Stock Status",
                ["In Stock", "Out of Stock"]
            )

            submit_product = st.form_submit_button(
                "Add Product",
                use_container_width=True
            )

            if submit_product:

                if not product_name.strip():
                    st.error("Product name cannot be empty.")

                elif discount_price > retail_price:
                    st.error("Discount price cannot exceed retail price.")

                else:

                    insert_cursor = connection.cursor(buffered=True)

                    try:
                        insert_cursor.execute("""
                            INSERT INTO flipkart_products
                            (
                                product_id,
                                product_name,
                                category_id,
                                brand,
                                retail_price,
                                discount_price,
                                rating,
                                seller_name,
                                stock_status
                            )
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """, (
                            int(product_id),
                            product_name.strip(),
                            category_options[selected_category],
                            brand.strip() or None,
                            retail_price,
                            discount_price,
                            rating,
                            seller_name.strip() or None,
                            stock_status
                        ))

                        connection.commit()

                        st.session_state["create_success"] = True
                        st.rerun()

                    except Exception as e:
                        connection.rollback()
                        st.error(f"Could not add product: {e}")

                    finally:
                        insert_cursor.close()


# ==========================================
# UPDATE
# ==========================================

elif operation == "Update":

    st.subheader("✏️ Update Existing Product")

    if not df.empty:

        product_options = {
            f"{row['product_name']} (ID: {row['product_id']})":
            int(row["product_id"])
            for _, row in df.iterrows()
        }

        selected_label = st.selectbox(
            "Select Product",
            list(product_options.keys()),
            key="update_product_select"
        )

        selected_id = product_options[selected_label]

        selected_product = df[
            df["product_id"] == selected_id
        ].iloc[0]

        with st.form("update_product_form"):

            updated_name = st.text_input(
                "Product Name",
                value=str(selected_product["product_name"])
            )

            updated_brand = st.text_input(
                "Brand",
                value=str(selected_product["brand"])
                if pd.notna(selected_product["brand"]) else ""
            )

            updated_retail = st.number_input(
                "Retail Price",
                min_value=0.0,
                value=float(selected_product["retail_price"])
                if pd.notna(selected_product["retail_price"]) else 0.0,
                step=100.0
            )

            updated_discount = st.number_input(
                "Discount Price",
                min_value=0.0,
                value=float(selected_product["discount_price"])
                if pd.notna(selected_product["discount_price"]) else 0.0,
                step=100.0
            )

            updated_rating = st.number_input(
                "Rating",
                min_value=0.0,
                max_value=5.0,
                value=float(selected_product["rating"])
                if pd.notna(selected_product["rating"]) else 0.0,
                step=0.1
            )

            updated_seller = st.text_input(
                "Seller Name",
                value=str(selected_product["seller_name"])
                if pd.notna(selected_product["seller_name"]) else ""
            )

            stock_options = ["In Stock", "Out of Stock"]

            current_stock = selected_product["stock_status"]

            if pd.notna(current_stock) and current_stock not in stock_options:
                stock_options.append(current_stock)

            updated_stock = st.selectbox(
                "Stock Status",
                stock_options,
                index=stock_options.index(current_stock)
                if current_stock in stock_options else 0
            )

            update_button = st.form_submit_button(
                "Update Product",
                use_container_width=True
            )

            if update_button:

                if not updated_name.strip():
                    st.error("Product name cannot be empty.")

                elif updated_discount > updated_retail:
                    st.error("Discount price cannot exceed retail price.")

                else:

                    update_cursor = connection.cursor(buffered=True)

                    try:
                        update_cursor.execute("""
                            UPDATE flipkart_products
                            SET
                                product_name = %s,
                                brand = %s,
                                retail_price = %s,
                                discount_price = %s,
                                rating = %s,
                                seller_name = %s,
                                stock_status = %s
                            WHERE product_id = %s
                        """, (
                            updated_name.strip(),
                            updated_brand.strip() or None,
                            updated_retail,
                            updated_discount,
                            updated_rating,
                            updated_seller.strip() or None,
                            updated_stock,
                            selected_id
                        ))

                        connection.commit()

                        st.session_state["update_success"] = True
                        st.rerun()

                    except Exception as e:
                        connection.rollback()
                        st.error(f"Could not update product: {e}")

                    finally:
                        update_cursor.close()

    else:
        st.info("No products available to update.")


# ==========================================
# DELETE
# ==========================================

elif operation == "Delete":

    st.subheader("🗑️ Delete Product")

    if not df.empty:

        delete_options = {
            f"{row['product_name']} (ID: {row['product_id']})":
            int(row["product_id"])
            for _, row in df.iterrows()
        }

        selected_delete_label = st.selectbox(
            "Select Product to Delete",
            list(delete_options.keys()),
            key="delete_product_select"
        )

        selected_delete_id = delete_options[selected_delete_label]

        st.warning(
            f"You are about to delete product ID: {selected_delete_id}"
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this product.",
            key="confirm_delete"
        )

        if st.button(
            "Delete Product",
            type="primary",
            use_container_width=True
        ):

            if not confirm_delete:
                st.error("Please confirm before deleting.")

            else:

                delete_cursor = connection.cursor(buffered=True)

                try:
                    delete_cursor.execute("""
                        DELETE FROM flipkart_products
                        WHERE product_id = %s
                    """, (selected_delete_id,))

                    connection.commit()

                    st.session_state["delete_success"] = True
                    st.session_state["deleted_product_id"] = selected_delete_id

                    st.rerun()

                except Exception as e:
                    connection.rollback()
                    st.error(f"Could not delete product: {e}")

                finally:
                    delete_cursor.close()

    else:
        st.info("No products available to delete.")


# ==========================================
# PRODUCT TABLE - ALWAYS VISIBLE AT BOTTOM
# ==========================================

st.divider()

st.subheader("📊 All Product Records")

st.metric("Total Products in Database", f"{len(df):,}")

if not df.empty:

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No product records found.")
