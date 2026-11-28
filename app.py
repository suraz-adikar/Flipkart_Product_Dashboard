
import streamlit as st

st.set_page_config(
    page_title="Flipkart Analytics Dashboard",
    page_icon="🛒",
    layout="wide"
)

# ==========================================
# PAGE NAVIGATION
# ==========================================

pages = {
    "Main": [
        st.Page(
            "pages/1_Overview.py",
            title="Dashboard",
            icon="📊",
            default=True
        ),
        st.Page(
            "pages/8_Data_Explorer.py",
            title="Data Explorer",
            icon="🔎"
        ),
        st.Page(
            "pages/9_CRUD_Operations.py",
            title="CRUD Operations",
            icon="🛠️"
        ),
        st.Page(
            "pages/10_SQL_Query_Explorer.py",
            title="SQL Query Explorer",
            icon="🧮"
        ),
    ],

    "Analysis": [
        st.Page(
            "pages/2_Product_Analysis.py",
            title="Product Analysis",
            icon="📦"
        ),
        st.Page(
            "pages/3_Category_Analysis.py",
            title="Category Analysis",
            icon="📂"
        ),
        st.Page(
            "pages/4_Brand_Analysis.py",
            title="Brand Analysis",
            icon="🏷️"
        ),
        st.Page(
            "pages/5_Pricing_Analysis.py",
            title="Pricing Analysis",
            icon="💰"
        ),
        st.Page(
            "pages/6_Discount_Analysis.py",
            title="Discount Analysis",
            icon="🎯"
        ),
        st.Page(
            "pages/7_Seller_Analysis.py",
            title="Seller Analysis",
            icon="🏪"
        ),
    ]
}

navigation = st.navigation(pages)

# ==========================================
# SIDEBAR BRANDING
# ==========================================


with st.sidebar:

    st.markdown("""
    <style>
    section[data-testid="stSidebar"] {
        background-color: #151515;
        border-right: 1px solid #303030;
    }

    section[data-testid="stSidebar"] h1 {
        color: #2874F0;
        font-size: 28px;
        font-weight: 800;
    }

    section[data-testid="stSidebar"] p {
        color: #B8B8B8;
    }

    section[data-testid="stSidebar"] hr {
        border-color: #383838;
    }

    [data-testid="stSidebarNav"] a[aria-current="page"] {
        background-color: #202F48;
        border-left: 4px solid #2874F0;
        border-radius: 6px;
    }

    [data-testid="stSidebarNav"] a:hover {
        background-color: #252525;
        color: #FFE500;
    }
    </style>
    """, unsafe_allow_html=True)

    st.title("🛒 Flipkart")
    st.caption("PRODUCT ANALYTICS PLATFORM")
    st.divider()


navigation.run()
