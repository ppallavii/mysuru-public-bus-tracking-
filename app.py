import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Mysuru Public Bus Tracking System",
    page_icon="🚌",
    layout="wide"
)

# DATABASE CONNECTION

@st.cache_resource
def connect_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

try:
    supabase = connect_supabase()
    st.success("Database connected successfully!")
except Exception as e:
    st.error("Database connection failed. Check your Streamlit Secrets.")
    st.stop()


# WEBSITE TITLE

st.title("🚌 Mysuru Public Bus Tracking System")

st.write(
    "A smart public transportation system to find bus information "
    "and track buses in Mysuru."
)

st.divider()


# NAVIGATION

st.sidebar.title("🚌 Navigation")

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


# HOME PAGE

if page == "Home":

    st.header("Welcome to Mysuru Bus Tracking")

    st.write(
        "Find bus numbers, routes, starting points, destinations "
        "and timings."
    )

    st.subheader("Available Bus Information")

    try:
        response = supabase.table("buses").select("*").execute()

        if response.data:
            st.dataframe(
                response.data,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No buses have been added yet.")

    except Exception:
        st.error("Unable to load bus information.")


# SEARCH BUS PAGE

elif page == "Search Bus":

    st.header("🔍 Search Bus")

    bus_number = st.text_input("Enter Bus Number")

    if st.button("Search Bus"):

        if bus_number:

            try:
                response = (
                    supabase.table("buses")
                    .select("*")
                    .eq("bus_number", bus_number)
                    .execute()
                )

                if response.data:

                    bus = response.data[0]

                    st.success("Bus found!")

                    st.write("Bus Number:", bus["bus_number"])
                    st.write("Starting Point:", bus["starting_point"])
                    st.write("Destination:", bus["destination"])
                    st.write("Route:", bus["route"])
                    st.write("Departure:", bus["departure_time"])
                    st.write("Arrival:", bus["arrival_time"])

                else:
                    st.warning("Bus not found.")

            except Exception:
                st.error("Unable to search for the bus.")

        else:
            st.warning("Please enter a bus number.")


# REPORT DELAY PAGE

elif page == "Report Delay":

    st.header("⏰ Report Bus Delay")

    bus_number = st.text_input("Bus Number")
    description = st.text_area("Describe the delay")

    if st.button("Submit Delay Report"):

        if bus_number:

            try:
                supabase.table("delay_reports").insert({
                    "bus_number": bus_number,
                    "description": description
                }).execute()

                st.success("Delay report submitted successfully!")

            except Exception:
                st.error("Unable to submit your report.")

        else:
            st.warning("Please enter the bus number.")


# FEEDBACK PAGE

elif page == "Feedback":

    st.header("💬 Passenger Feedback")

    message = st.text_area("Enter your feedback")

    if st.button("Submit Feedback"):

        if message.strip():

            try:
                supabase.table("feedback").insert({
                    "message": message
                }).execute()

                st.success("Thank you for your feedback!")

            except Exception:
                st.error("Unable to submit feedback.")

        else:
            st.warning("Please enter your feedback.")


# DRIVER LOGIN PAGE

elif page == "Driver Login":

    st.header("🧑‍✈️ Driver Login")

    st.info("Driver login and GPS tracking will be implemented next.")

    driver_id = st.text_input("Driver ID")
    password = st.text_input("Password", type="password")

    st.button("Login")


# ADMIN LOGIN PAGE

elif page == "Admin Login":

    st.header("🔐 Admin Login")

    st.info("Admin authentication and bus management will be implemented next.")

    username = st.text_input("Admin Username")
    password = st.text_input("Admin Password", type="password")

    st.button("Login")
