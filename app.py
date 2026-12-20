import streamlit as st

st.set_page_config(
    page_title="Mysuru Public Bus Tracking System",
    page_icon="🚌",
    layout="wide"
)

st.title("🚌 Mysuru Public Bus Tracking System")

st.write("Welcome! Track public buses in Mysuru easily.")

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
