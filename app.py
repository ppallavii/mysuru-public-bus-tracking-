import streamlit as st
import streamlit.components.v1 as components
import folium
import json
from pathlib import Path
from datetime import datetime
from streamlit_folium import st_folium
from supabase import create_client

# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="Mysuru Public Bus Tracking System",
    page_icon="🚌",
    layout="wide"
)

# ==========================================
# DATABASE CONNECTION
# ==========================================

@st.cache_resource
def connect_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = connect_supabase()

# ==========================================
# SESSION SETTINGS
# ==========================================

defaults = {
    "user_client": None,
    "user_role": None,
    "user_email": None,
    "assigned_bus": None,
    "driver_token": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# WEBSITE HEADER
# ==========================================

st.title("🚌 Mysuru Public Bus Tracking System")

st.write(
    "Track public buses in Mysuru, check routes, "
    "view bus locations and report delays."
)

st.divider()

# ==========================================
# NAVIGATION
# ==========================================

st.sidebar.title("🚌 Navigation")

page = st.sidebar.radio(
    "Select an option",
    [
        "Home",
        "Search Bus",
        "Report Delay",
        "Feedback",
        "Driver Login",
        "Admin Login"
    ]
)

# ==========================================
# HOME
# ==========================================

if page == "Home":

    st.header("Welcome to Mysuru Bus Tracking")

    st.write("Available Bus Information")

    try:
        response = (
            supabase.table("buses")
            .select("*")
            .order("bus_number")
            .execute()
        )

        if response.data:

            st.dataframe(
                response.data,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No buses available.")

    except Exception:
        st.error("Unable to load bus information.")

# ==========================================
# SEARCH BUS
# ==========================================

elif page == "Search Bus":

    st.header("🔍 Search Bus")

    bus_number = st.text_input("Enter Bus Number")

    if st.button("Search Bus"):

        if bus_number.strip():

            try:

                response = (
                    supabase.table("buses")
                    .select("*")
                    .eq(
                        "bus_number",
                        bus_number.strip().upper()
                    )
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

                    st.divider()

                    st.subheader("📍 Live Bus Location")

                    location_response = (
                        supabase.table("bus_locations")
                        .select("*")
                        .eq("bus_id", bus["id"])
                        .execute()
                    )

                    if location_response.data:

                        location = location_response.data[0]

                        latitude = location["latitude"]
                        longitude = location["longitude"]

                        st.success("Latest GPS location available.")

                        st.write(
                            "Last Updated:",
                            location["updated_at"]
                        )

                        bus_map = folium.Map(
                            location=[latitude, longitude],
                            zoom_start=15
                        )

                        folium.Marker(
                            [latitude, longitude],
                            tooltip=bus["bus_number"],
                            popup="Current Bus Location",
                            icon=folium.Icon(
                                color="red",
                                icon="bus",
                                prefix="fa"
                            )
                        ).add_to(bus_map)

                        st_folium(
                            bus_map,
                            width=750,
                            height=450
                        )

                        st.caption(
                            "Search again to retrieve the latest saved location."
                        )

                    else:

                        st.warning(
                            "The driver has not shared GPS location yet."
                        )

                else:

                    st.warning("Bus not found.")

            except Exception:

                st.error("Unable to search for the bus.")

        else:

            st.warning("Please enter a bus number.")

# ==========================================
# REPORT DELAY
# ==========================================

elif page == "Report Delay":

    st.header("⏰ Report Bus Delay")

    bus_number = st.text_input("Bus Number")

    description = st.text_area(
        "Describe the delay"
    )

    if st.button("Submit Delay Report"):

        if bus_number.strip():

            try:

                supabase.table("delay_reports").insert({
                    "bus_number": bus_number.strip().upper(),
                    "description": description
                }).execute()

                st.success("Delay report submitted successfully!")

            except Exception:

                st.error("Unable to submit delay report.")

        else:

            st.warning("Enter the bus number.")

# ==========================================
# FEEDBACK
# ==========================================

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

# ==========================================
# DRIVER LOGIN
# ==========================================

elif page == "Driver Login":

    st.header("🧑‍✈️ Driver Login")

    if st.session_state.user_role != "driver":

        email = st.text_input("Driver Email")

        password = st.text_input(
            "Driver Password",
            type="password"
        )

        if st.button("Driver Login"):

            try:

                driver_client = create_client(
                    st.secrets["SUPABASE_URL"],
                    st.secrets["SUPABASE_KEY"]
                )

                login = driver_client.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                profile = (
                    driver_client.table("profiles")
                    .select("role, assigned_bus_id")
                    .eq("id", login.user.id)
                    .execute()
                )

                if (
                    profile.data
                    and profile.data[0]["role"] == "driver"
                    and profile.data[0]["assigned_bus_id"] is not None
                ):

                    st.session_state.user_client = driver_client

                    st.session_state.user_role = "driver"

                    st.session_state.user_email = email

                    st.session_state.assigned_bus = (
                        profile.data[0]["assigned_bus_id"]
                    )

                    st.session_state.driver_token = (
                        login.session.access_token
                    )

                    st.rerun()

                else:

                    driver_client.auth.sign_out()

                    st.error(
                        "This driver account is not assigned to a bus."
                    )

            except Exception:

                st.error(
                    "Login failed. Check your email and password."
                )

    else:

        driver_client = st.session_state.user_client

        st.success("Driver logged in successfully!")

        st.write(
            "Driver Email:",
            st.session_state.user_email
        )

        try:

            bus_response = (
                driver_client.table("buses")
                .select("*")
                .eq(
                    "id",
                    st.session_state.assigned_bus
                )
                .execute()
            )

            if bus_response.data:

                bus = bus_response.data[0]

                st.subheader("Your Assigned Bus")

                st.info(
                    f"Bus Number: {bus['bus_number']}"
                )

                st.write("Route:", bus["route"])

                st.divider()

                st.subheader("📍 Continuous GPS Tracking")

                st.write(
                    "Press START GPS and allow location permission."
                )

                gps_file = (
                    Path(__file__).parent / "gps_tracker.html"
                )

                if gps_file.exists():

                    html_code = gps_file.read_text(
                        encoding="utf-8"
                    )

                    html_code = html_code.replace(
                        '"__SUPABASE_URL__"',
                        json.dumps(st.secrets["SUPABASE_URL"])
                    )

                    html_code = html_code.replace(
                        '"__SUPABASE_KEY__"',
                        json.dumps(st.secrets["SUPABASE_KEY"])
                    )

                    html_code = html_code.replace(
                        '"__ACCESS_TOKEN__"',
                        json.dumps(
                            st.session_state.driver_token
                        )
                    )

                    html_code = html_code.replace(
                        "__BUS_ID__",
                        str(bus["id"])
                    )

                    components.html(
                        html_code,
                        height=300,
                        scrolling=False
                    )

                else:

                    st.error(
                        "gps_tracker.html file not found in GitHub."
                    )

            else:

                st.error("Assigned bus not found.")

        except Exception:

            st.error("Unable to load driver information.")

        if st.button("Driver Logout"):

            driver_client.auth.sign_out()

            st.session_state.user_client = None
            st.session_state.user_role = None
            st.session_state.user_email = None
            st.session_state.assigned_bus = None
            st.session_state.driver_token = None

            st.rerun()

# ==========================================
# ADMIN LOGIN
# ==========================================

elif page == "Admin Login":

    st.header("🔐 Admin Login")

    if st.session_state.user_role != "admin":

        email = st.text_input("Admin Email")

        password = st.text_input(
            "Admin Password",
            type="password"
        )

        if st.button("Admin Login"):

            try:

                admin_client = create_client(
                    st.secrets["SUPABASE_URL"],
                    st.secrets["SUPABASE_KEY"]
                )

                login = admin_client.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                profile = (
                    admin_client.table("profiles")
                    .select("role")
                    .eq("id", login.user.id)
                    .execute()
                )

                if (
                    profile.data
                    and profile.data[0]["role"] == "admin"
                ):

                    st.session_state.user_client = admin_client
                    st.session_state.user_role = "admin"
                    st.session_state.user_email = email

                    st.rerun()

                else:

                    admin_client.auth.sign_out()

                    st.error("Admin permission not found.")

            except Exception:

                st.error("Invalid Admin email or password.")

    else:

        admin_client = st.session_state.user_client

        st.success("Welcome Administrator!")

        if st.button("Admin Logout"):

            admin_client.auth.sign_out()

            st.session_state.user_client = None
            st.session_state.user_role = None
            st.session_state.user_email = None
            st.session_state.assigned_bus = None
            st.session_state.driver_token = None

            st.rerun()

        st.divider()

        operation = st.selectbox(
            "Select Operation",
            [
                "Add Bus",
                "Edit Bus",
                "Delete Bus"
            ]
        )

        # ----------------------------------
        # ADD BUS
        # ----------------------------------

        if operation == "Add Bus":

            st.subheader("Add New Bus")

            number = st.text_input("Bus Number")
            start = st.text_input("Starting Point")
            destination = st.text_input("Destination")
            route = st.text_area("Route")

            departure = st.time_input("Departure Time")
            arrival = st.time_input("Arrival Time")

            if st.button("Add Bus"):

                if all([
                    number.strip(),
                    start.strip(),
                    destination.strip(),
                    route.strip()
                ]):

                    try:

                        admin_client.table("buses").insert({
                            "bus_number": number.strip().upper(),
                            "starting_point": start,
                            "destination": destination,
                            "route": route,
                            "departure_time": str(departure),
                            "arrival_time": str(arrival)
                        }).execute()

                        st.success("Bus added successfully!")

                    except Exception:

                        st.error(
                            "Unable to add bus. Check for duplicate bus numbers."
                        )

                else:

                    st.warning("Fill all bus details.")

        # ----------------------------------
        # EDIT BUS
        # ----------------------------------

        elif operation == "Edit Bus":

            st.subheader("Edit Bus Information")

            response = (
                admin_client.table("buses")
                .select("*")
                .execute()
            )

            if response.data:

                bus_numbers = [
                    bus["bus_number"]
                    for bus in response.data
                ]

                selected = st.selectbox(
                    "Select Bus",
                    bus_numbers
                )

                bus = next(
                    item for item in response.data
                    if item["bus_number"] == selected
                )

                number = st.text_input(
                    "Bus Number",
                    bus["bus_number"]
                )

                start = st.text_input(
                    "Starting Point",
                    bus["starting_point"]
                )

                destination = st.text_input(
                    "Destination",
                    bus["destination"]
                )

                route = st.text_area(
                    "Route",
                    bus["route"]
                )

                departure = st.time_input(
                    "Departure Time",
                    datetime.strptime(
                        bus["departure_time"][:8],
                        "%H:%M:%S"
                    ).time()
                )

                arrival = st.time_input(
                    "Arrival Time",
                    datetime.strptime(
                        bus["arrival_time"][:8],
                        "%H:%M:%S"
                    ).time()
                )

                if st.button("Update Bus"):

                    try:

                        admin_client.table("buses").update({
                            "bus_number": number.strip().upper(),
                            "starting_point": start,
                            "destination": destination,
                            "route": route,
                            "departure_time": str(departure),
                            "arrival_time": str(arrival)
                        }).eq(
                            "id",
                            bus["id"]
                        ).execute()

                        st.success("Bus updated successfully!")

                    except Exception:

                        st.error("Unable to update bus.")

            else:

                st.info("No buses available.")

        # ----------------------------------
        # DELETE BUS
        # ----------------------------------

        elif operation == "Delete Bus":

            st.subheader("Delete Bus")

            response = (
                admin_client.table("buses")
                .select("*")
                .execute()
            )

            if response.data:

                numbers = [
                    bus["bus_number"]
                    for bus in response.data
                ]

                selected = st.selectbox(
                    "Select Bus to Delete",
                    numbers
                )

                confirm = st.checkbox(
                    "I confirm that I want to delete this bus."
                )

                if st.button("Delete Bus"):

                    if confirm:

                        try:

                            admin_client.table("buses").delete().eq(
                                "bus_number",
                                selected
                            ).execute()

                            st.success("Bus deleted successfully!")

                        except Exception:

                            st.error("Unable to delete bus.")

                    else:

                        st.warning("Please confirm before deleting.")
