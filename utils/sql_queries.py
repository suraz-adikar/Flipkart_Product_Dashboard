
import pandas as pd

from utils.db_connection import get_connection


def run_query(query, params=None):
    """
    Execute a SQL query and return the result as a Pandas DataFrame.
    """

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(query, params or ())
        results = cursor.fetchall()

        return pd.DataFrame(results)

    finally:
        cursor.close()


def load_products_from_mysql():
    """
    Load product data with category and subcategory information.
    """

    query = """
        SELECT
            p.product_id,
            p.product_name,
            c.category_name AS category,
            c.sub_category_name AS sub_category,
            p.brand,
            p.retail_price,
            p.discount_price,
            p.discount_percentage,
            p.discount_amount,
            p.price_difference,
            p.rating,
            p.num_reviews,
            p.seller_name,
            p.stock_status,
            p.rating_category

        FROM flipkart_products p

        LEFT JOIN category_catalog c
            ON p.category_id = c.category_id
    """

    return run_query(query)


def load_seller_performance():
    """
    Load seller performance records.
    """

    query = """
        SELECT
            performance_id,
            product_id,
            seller_name,
            product_name,
            rating,
            num_reviews,
            stock_status,
            rating_category

        FROM seller_performance
    """

    return run_query(query)

