
import sys
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

import streamlit as st
import pandas as pd

from utils.sql_queries import run_query
from utils.db_connection import get_connection


st.set_page_config(
    page_title="SQL Query Explorer",
    page_icon="🧮",
    layout="wide"
)

st.title("🧮 SQL Query Explorer")
st.write("Explore your Flipkart database using predefined SQL queries.")

st.divider()


# Available SQL queries
queries = {
    "View All Products": """
        SELECT *
        FROM flipkart_products
        LIMIT 100
    """,

    "Products by Category": """
        SELECT
            c.category_name,
            COUNT(p.product_id) AS total_products
        FROM flipkart_products p
        JOIN category_catalog c
            ON p.category_id = c.category_id
        GROUP BY c.category_name
        ORDER BY total_products DESC
    """,

    "Average Rating by Category": """
        SELECT
            c.category_name,
            ROUND(AVG(p.rating), 2) AS average_rating
        FROM flipkart_products p
        JOIN category_catalog c
            ON p.category_id = c.category_id
        GROUP BY c.category_name
        ORDER BY average_rating DESC
    """,

    "Top 10 Brands by Products": """
        SELECT
            brand,
            COUNT(*) AS total_products
        FROM flipkart_products
        WHERE brand IS NOT NULL
        GROUP BY brand
        ORDER BY total_products DESC
        LIMIT 10
    """,

    "Stock Status Distribution": """
        SELECT
            stock_status,
            COUNT(*) AS total_products
        FROM flipkart_products
        GROUP BY stock_status
        ORDER BY total_products DESC
    """
}

st.subheader("Choose a SQL Query")

selected_query = st.selectbox(
    "Select a query to execute:",
    list(queries.keys())
)


with st.expander("📝 View SQL Query"):
    st.code(
        queries[selected_query],
        language="sql"
    )


st.divider()

if st.button("▶️ Execute Query", type="primary"):

    try:
        result = run_query(queries[selected_query])

        st.success("Query executed successfully!")

        st.subheader("Query Results")

        st.dataframe(
            result,
            use_container_width=True,
            hide_index=True
        )

        st.metric("Total Rows Returned", f"{len(result):,}")


        csv = result.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Results as CSV",
            data=csv,
            file_name="sql_query_results.csv",
            mime="text/csv"
        )


    except Exception as e:
        st.error(f"Error executing query: {e}")


# ==========================================
# CUSTOM SQL QUERY EDITOR
# ==========================================

st.divider()

st.subheader("💻 Custom SQL Query Editor")

st.write("Write and execute your own SQL queries.")

custom_query = st.text_area(
    "Enter your SQL query:",
    placeholder="SELECT * FROM flipkart_products LIMIT 10;",
    height=180
)

if st.button("▶️ Run Custom Query"):

    query = custom_query.strip()

    # Check whether query is read-only
    forbidden_words = [
        "INSERT", "UPDATE", "DELETE", "DROP",
        "ALTER", "CREATE", "TRUNCATE", "REPLACE",
        "GRANT", "REVOKE", "CALL", "SET"
    ]

    if not query:
        st.warning("Please enter a SQL query.")

    elif not query.upper().startswith(("SELECT", "WITH")):
        st.error("Only SELECT and WITH queries are allowed.")

    elif ";" in query.rstrip(";"):
        st.error("Only one SQL statement is allowed.")

    elif re.search(
        r"\b(" + "|".join(forbidden_words) + r")\b",
        query.upper()
    ):
        st.error("This query contains a restricted SQL command.")

    elif re.search(
        r"\bINTO\s+(OUTFILE|DUMPFILE)\b|\bFOR\s+UPDATE\b",
        query.upper()
    ):
        st.error("This SQL operation is not allowed.")

    else:
        try:
            result = run_query(query)

            st.success("Custom query executed successfully!")

            st.subheader("Custom Query Results")

            st.dataframe(
                result,
                use_container_width=True,
                hide_index=True
            )

            st.metric("Total Rows Returned", f"{len(result):,}")

            csv = result.to_csv(index=False).encode("utf-8")

            st.download_button(
                "📥 Download Custom Results",
                data=csv,
                file_name="custom_sql_results.csv",
                mime="text/csv"
            )

        except Exception as e:
            st.error(f"SQL Error: {e}")
