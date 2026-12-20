import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Mysuru Public Bus Tracking System",
    page_icon="🚌",
    layout="wide"
)

st.title("🚌 Mysuru Public Bus Tracking System")

@st.cache_resource
def connect_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

try:
    supabase = connect_supabase()
    response = supabase.table("buses").select("*").limit(1).execute()
    st.success("Database connected successfully!")
except Exception:
    st.error("Database connection failed. Please check your Streamlit Secrets.")

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose an option",
    [
        "Home",
        "Search Bus",
        "Report Delay",
        "Feedback",
        "Driver Login",
        "Admin Login"
    ]
)

if page == "Home":
    st.header("Welcome to Mysuru Bus Tracking")
    st.write("Find bus information, routes and timings.")

elif page == "Search Bus":
    st.header("Search for a Bus")

elif page == "Report Delay":
    st.header("Report Bus Delay")

elif page == "Feedback":
    st.header("Submit Feedback")

elif page == "Driver Login":
    st.header("Driver Login")

elif page == "Admin Login":
    st.header("Admin Login")
