
import streamlit as st
import mysql.connector


@st.cache_resource
def get_connection():

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=st.secrets["mysql"]["password"],
        database="flipkart_db",
        port=3306
    )

    return connection
