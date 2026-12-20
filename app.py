import streamlit as st
import folium
from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation
from supabase import create_client
from datetime import datetime, timezone

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Mysuru Public Bus Tracking System",
    page_icon="🚌",
    layout="wide"
)

# ---------------- DATABASE CONNECTION ----------------

@st.cache_resource
def connect_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = connect_supabase()

# ---------------- SESSION ----------------

if "user_client" not in st.session_state:
    st.session_state.user_client = None

if "user_role" not in st.session_state:
    st.session_state.user_role = None

if "user_email" not in st.session_state:
    st.session_state.user_email = None

if "assigned_bus" not in st.session_state:
    st.session_state.assigned_bus = None


# ---------------- TITLE ----------------

st.title("🚌 Mysuru Public Bus Tracking System")

st.write(
    "Track public buses, check routes and view "
    "the latest bus locations in Mysuru."
)

st.divider()

# ---------------- NAVIGATION ----------------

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


# ==================================================
# HOME
# ==================================================

if page == "Home":

    st.header("Welcome to Mysuru Bus Tracking")

    st.write("Available Bus Information")

    try:
        response = supabase.table("buses").select("*").execute()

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


# ==================================================
# SEARCH BUS
# ==================================================

elif page == "Search Bus":

    st.header("🔍 Search Bus")

    bus_number = st.text_input("Enter Bus Number")

    if st.button("Search Bus"):

        if bus_number.strip():

            try:
                response = (
                    supabase.table("buses")
                    .select("*")
                    .eq("bus_number", bus_number.strip().upper())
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

                    location_response = (
                        supabase.table("bus_locations")
                        .select("*")
                        .eq("bus_id", bus["id"])
                        .execute()
                    )

                    st.subheader("📍 Bus Location")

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
                            popup="Bus Location",
                            icon=folium.Icon(color="red", icon="bus")
                        ).add_to(bus_map)

                        st_folium(
                            bus_map,
                            width=700,
                            height=450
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
            st.warning("Enter a bus number.")


# ==================================================
# REPORT DELAY
# ==================================================

elif page == "Report Delay":

    st.header("⏰ Report Bus Delay")

    bus_number = st.text_input("Bus Number")
    description = st.text_area("Describe the delay")

    if st.button("Submit Delay Report"):

        if bus_number.strip():

            try:
                supabase.table("delay_reports").insert({
                    "bus_number": bus_number.strip().upper(),
                    "description": description
                }).execute()

                st.success("Delay report submitted!")

            except Exception:
                st.error("Unable to submit report.")

        else:
            st.warning("Enter a bus number.")


# ==================================================
# FEEDBACK
# ==================================================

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
            st.warning("Enter your feedback.")


# ==================================================
# DRIVER LOGIN AND GPS
# ==================================================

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

                user_id = login.user.id

                profile = (
                    driver_client.table("profiles")
                    .select("role, assigned_bus_id")
                    .eq("id", user_id)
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

                    st.success("Driver login successful!")
                    st.rerun()

                else:
                    driver_client.auth.sign_out()
                    st.error("Driver account is not assigned to a bus.")

            except Exception:
                st.error("Invalid driver email or password.")

    else:

        driver_client = st.session_state.user_client

        st.success("Driver logged in successfully!")

        st.write("Driver:", st.session_state.user_email)

        bus_response = (
            supabase.table("buses")
            .select("*")
            .eq("id", st.session_state.assigned_bus)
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

            st.subheader("📍 Share Your GPS Location")

            st.write(
                "Allow location access when your browser asks."
            )

            location = streamlit_geolocation()

            if (
                location
                and location.get("latitude") is not None
                and location.get("longitude") is not None
            ):

                latitude = location["latitude"]
                longitude = location["longitude"]

                try:

                    existing = (
                        driver_client.table("bus_locations")
                        .select("bus_id")
                        .eq("bus_id", st.session_state.assigned_bus)
                        .execute()
                    )

                    gps_data = {
                        "bus_id": st.session_state.assigned_bus,
                        "latitude": latitude,
                        "longitude": longitude,
                        "updated_at": datetime.now(
                            timezone.utc
                        ).isoformat()
                    }

                    if existing.data:

                        driver_client.table("bus_locations").update(
                            gps_data
                        ).eq(
                            "bus_id",
                            st.session_state.assigned_bus
                        ).execute()

                    else:

                        driver_client.table("bus_locations").insert(
                            gps_data
                        ).execute()

                    st.success("GPS location saved successfully!")

                    st.write("Latitude:", latitude)
                    st.write("Longitude:", longitude)

                    st.info(
                        "Your latest location is now available "
                        "to passengers."
                    )

                except Exception:
                    st.error(
                        "Unable to save GPS location. "
                        "Check your driver permissions."
                    )

            else:
                st.warning(
                    "Press the location button above and allow GPS access."
                )

            st.caption(
                "To update your location, press the location button "
                "again as the bus moves."
            )

        if st.button("Driver Logout"):

            driver_client.auth.sign_out()

            st.session_state.user_client = None
            st.session_state.user_role = None
            st.session_state.user_email = None
            st.session_state.assigned_bus = None

            st.rerun()


# ==================================================
# ADMIN LOGIN AND DASHBOARD
# ==================================================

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

                if profile.data and profile.data[0]["role"] == "admin":

                    st.session_state.user_client = admin_client
                    st.session_state.user_role = "admin"
                    st.session_state.user_email = email

                    st.success("Admin login successful!")
                    st.rerun()

                else:
                    admin_client.auth.sign_out()
                    st.error("You do not have Admin permission.")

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

            st.rerun()

        st.divider()

        operation = st.selectbox(
            "Select Operation",
            ["Add Bus", "Edit Bus", "Delete Bus"]
        )

        # ADD BUS

        if operation == "Add Bus":

            st.subheader("Add New Bus")

            number = st.text_input("Bus Number")
            start = st.text_input("Starting Point")
            destination = st.text_input("Destination")
            route = st.text_area("Route")
            departure = st.time_input("Departure Time")
            arrival = st.time_input("Arrival Time")

            if st.button("Add Bus"):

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
                    st.error("Unable to add bus.")

        # EDIT BUS

        elif operation == "Edit Bus":

            st.subheader("Edit Bus")

            response = (
                admin_client.table("buses")
                .select("*")
                .execute()
            )

            if response.data:

                bus_numbers = [
                    bus["bus_number"] for bus in response.data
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
                        }).eq("id", bus["id"]).execute()

                        st.success("Bus updated successfully!")

                    except Exception:
                        st.error("Unable to update bus.")

            else:
                st.info("No buses available.")

        # DELETE BUS

        elif operation == "Delete Bus":

            st.subheader("Delete Bus")

            response = (
                admin_client.table("buses")
                .select("*")
                .execute()
            )

            if response.data:

                numbers = [
                    bus["bus_number"] for bus in response.data
                ]

                selected = st.selectbox(
                    "Select Bus to Delete",
                    numbers
                )

                if st.button("Delete Bus"):

                    try:

                        admin_client.table("buses").delete().eq(
                            "bus_number", selected
                        ).execute()

                        st.success("Bus deleted successfully!")

                    except Exception:
                        st.error("Unable to delete bus.")

            else:
                st.info("No buses available.")
