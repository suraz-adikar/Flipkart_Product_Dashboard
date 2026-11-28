
from utils.sql_queries import (
    load_products_from_mysql,
    load_seller_performance
)

try:
    # Load product data
    df = load_products_from_mysql()

    print("\nMYSQL PRODUCT DATA")
    print("=" * 45)

    print("Total rows:", len(df))
    print("Total columns:", len(df.columns))

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst 5 records:")
    print(df.head())

    # Load seller performance
    seller_df = load_seller_performance()

    print("\nSELLER PERFORMANCE DATA")
    print("=" * 45)

    print("Total seller records:", len(seller_df))
    print("\nFirst 5 records:")
    print(seller_df.head())

    print("\nMYSQL DATA LOADING SUCCESSFUL!")

except Exception as e:
    print("\nMYSQL DATA LOADING FAILED!")
    print("Error:", e)
