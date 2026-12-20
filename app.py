import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Mysuru Public Bus Tracking System",
    page_icon="🚌",
    layout="wide"
)

# DATABASE CONNECTION

def connect_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = connect_supabase()

# SESSION

if "admin_client" not in st.session_state:
    st.session_state.admin_client = None

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False


# TITLE

st.title("🚌 Mysuru Public Bus Tracking System")

st.write(
    "Find bus information, routes and timings in Mysuru."
)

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


# HOME

if page == "Home":

    st.header("Welcome to Mysuru Bus Tracking")

    st.subheader("Available Bus Information")

    response = supabase.table("buses").select("*").execute()

    if response.data:
        st.dataframe(
            response.data,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No buses available yet.")


# SEARCH BUS

elif page == "Search Bus":

    st.header("Search Bus")

    bus_number = st.text_input("Enter Bus Number")

    if st.button("Search"):

        response = (
            supabase.table("buses")
            .select("*")
            .eq("bus_number", bus_number)
            .execute()
        )

        if response.data:

            bus = response.data[0]

            st.success("Bus Found!")

            st.write("Bus Number:", bus["bus_number"])
            st.write("Starting Point:", bus["starting_point"])
            st.write("Destination:", bus["destination"])
            st.write("Route:", bus["route"])
            st.write("Departure:", bus["departure_time"])
            st.write("Arrival:", bus["arrival_time"])

        else:
            st.warning("Bus not found.")


# REPORT DELAY

elif page == "Report Delay":

    st.header("Report Bus Delay")

    bus_number = st.text_input("Bus Number")
    description = st.text_area("Describe the delay")

    if st.button("Submit Report"):

        if bus_number:

            supabase.table("delay_reports").insert({
                "bus_number": bus_number,
                "description": description
            }).execute()

            st.success("Report submitted successfully!")

        else:
            st.warning("Enter a bus number.")


# FEEDBACK

elif page == "Feedback":

    st.header("Passenger Feedback")

    message = st.text_area("Enter your feedback")

    if st.button("Submit Feedback"):

        if message.strip():

            supabase.table("feedback").insert({
                "message": message
            }).execute()

            st.success("Thank you for your feedback!")

        else:
            st.warning("Enter your feedback.")


# DRIVER LOGIN - TO BE IMPLEMENTED

elif page == "Driver Login":

    st.header("Driver Login")

    st.info("Driver authentication and GPS tracking will be added next.")


# ADMIN LOGIN AND DASHBOARD

elif page == "Admin Login":

    st.header("Admin Login")

    if not st.session_state.admin_logged_in:

        email = st.text_input("Admin Email")

        password = st.text_input(
            "Admin Password",
            type="password"
        )

        if st.button("Login"):

            try:
                admin_client = connect_supabase()

                admin_client.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                profile = (
                    admin_client.table("profiles")
                    .select("role")
                    .execute()
                )

                if profile.data and profile.data[0]["role"] == "admin":

                    st.session_state.admin_client = admin_client
                    st.session_state.admin_logged_in = True

                    st.success("Admin login successful!")
                    st.rerun()

                else:
                    admin_client.auth.sign_out()
                    st.error("You do not have Admin permission.")

            except Exception:
                st.error("Invalid email or password.")

    else:

        admin_client = st.session_state.admin_client

        st.success("Welcome, Administrator!")

        if st.button("Logout"):

            admin_client.auth.sign_out()

            st.session_state.admin_client = None
            st.session_state.admin_logged_in = False

            st.rerun()

        st.divider()

        admin_option = st.selectbox(
            "Choose an operation",
            ["Add Bus", "Edit Bus", "Delete Bus"]
        )

        # ADD BUS

        if admin_option == "Add Bus":

            st.subheader("Add New Bus")

            bus_number = st.text_input("Bus Number")
            starting = st.text_input("Starting Point")
            destination = st.text_input("Destination")
            route = st.text_area("Route")
            departure = st.time_input("Departure Time")
            arrival = st.time_input("Arrival Time")

            if st.button("Add Bus"):

                try:
                    admin_client.table("buses").insert({
                        "bus_number": bus_number,
                        "starting_point": starting,
                        "destination": destination,
                        "route": route,
                        "departure_time": str(departure),
                        "arrival_time": str(arrival)
                    }).execute()

                    st.success("Bus added successfully!")

                except Exception:
                    st.error("Unable to add bus. Check the bus number.")

        # EDIT BUS

        elif admin_option == "Edit Bus":

            st.subheader("Edit Bus Information")

            buses = (
                admin_client.table("buses")
                .select("*")
                .execute()
            )

            if buses.data:

                bus_numbers = [
                    bus["bus_number"] for bus in buses.data
                ]

                selected_bus = st.selectbox(
                    "Select Bus",
                    bus_numbers
                )

                bus = next(
                    b for b in buses.data
                    if b["bus_number"] == selected_bus
                )

                new_number = st.text_input(
                    "Bus Number",
                    value=bus["bus_number"]
                )

                new_start = st.text_input(
                    "Starting Point",
                    value=bus["starting_point"]
                )

                new_destination = st.text_input(
                    "Destination",
                    value=bus["destination"]
                )

                new_route = st.text_area(
                    "Route",
                    value=bus["route"]
                )

                new_departure = st.time_input(
                    "Departure Time",
                    value=__import__("datetime").time.fromisoformat(
                        bus["departure_time"]
                    )
                )

                new_arrival = st.time_input(
                    "Arrival Time",
                    value=__import__("datetime").time.fromisoformat(
                        bus["arrival_time"]
                    )
                )

                if st.button("Update Bus"):

                    try:
                        admin_client.table("buses").update({
                            "bus_number": new_number,
                            "starting_point": new_start,
                            "destination": new_destination,
                            "route": new_route,
                            "departure_time": str(new_departure),
                            "arrival_time": str(new_arrival)
                        }).eq("id", bus["id"]).execute()

                        st.success("Bus updated successfully!")

                    except Exception:
                        st.error("Unable to update bus.")

            else:
                st.info("No buses available to edit.")

        # DELETE BUS

        elif admin_option == "Delete Bus":

            st.subheader("Delete Bus")

            buses = (
                admin_client.table("buses")
                .select("*")
                .execute()
            )

            if buses.data:

                bus_numbers = [
                    bus["bus_number"] for bus in buses.data
                ]

                selected_bus = st.selectbox(
                    "Select Bus to Delete",
                    bus_numbers
                )

                if st.button("Delete Bus"):

                    try:
                        admin_client.table("buses").delete().eq(
                            "bus_number", selected_bus
                        ).execute()

                        st.success("Bus deleted successfully!")

                    except Exception:
                        st.error("Unable to delete bus.")

            else:
                st.info("No buses available to delete.")
