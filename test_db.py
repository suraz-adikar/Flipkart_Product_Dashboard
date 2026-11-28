
from utils.db_connection import get_connection

try:
    connection = get_connection()

    print("MySQL connection successful!")

    cursor = connection.cursor()

    cursor.execute("SHOW TABLES")

    tables = cursor.fetchall()

    print("\nTables in flipkart_db:")

    for table in tables:
        print(table[0])

    cursor.close()

except Exception as e:
    print("Database connection failed:", e)
