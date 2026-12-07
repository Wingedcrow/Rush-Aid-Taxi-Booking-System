import customtkinter as ctk
from models.customer import is_valid_phone, is_valid_email, get_customer_by_user_id
from tkinter import messagebox
from Database.route_manager import get_available_routes
from datetime import date, timedelta, datetime
from gui.trip_picker import choose_pickup_date, choose_pickup_time

# Colours used throughout the customer dashboard.
BACKGROUND_COLOR = "#EEF4EA"
NAV_COLOR = "#DEE9D9"
CARD_COLOR = "#E8EFE5"
BORDER_COLOR = "#CAD8C6"


# Create the dashboard for the customer associated with the login account.
def create_customer_dashboard(app, user_id, username, logout_command):
    customer = get_customer_by_user_id(user_id)

    dashboard = ctk.CTkFrame(
        app,
        fg_color=BACKGROUND_COLOR,
        corner_radius=0
    )
    dashboard.grid(row=0, column=0, columnspan=2, sticky="nsew")

    # Header containing the application name and Log Out button.
    header = ctk.CTkFrame(
        dashboard,
        fg_color="#2D42CD",
        corner_radius=0
    )
    header.pack(fill="x")

    app_name = ctk.CTkLabel(
        header,
        text="Rush Aid",
        font=("Arial", 26, "bold"),
        text_color="#FFFFFF"
    )
    app_name.pack(side="left", padx=30, pady=18)

    logout_button = ctk.CTkButton(
        header,
        text="Log Out",
        width=100,
        height=35,
        fg_color=NAV_COLOR,
        text_color="#2D42CD",
        hover_color="#CFE0C9",
        command=logout_command
    )
    logout_button.pack(side="right", padx=30, pady=18)

    # Navigation for the three customer sections.
    navigation = ctk.CTkFrame(
        dashboard,
        fg_color=NAV_COLOR,
        corner_radius=0
    )
    navigation.pack(fill="x", padx=0, pady=0)

    content = ctk.CTkFrame(
        dashboard,
        fg_color="transparent"
    )
    content.pack(fill="both", expand=True)

    # Give each section its own frame so only the selected page needs to be displayed.
    booking_page = ctk.CTkFrame(content, fg_color="transparent")
    trips_page = ctk.CTkFrame(content, fg_color="transparent")
    profile_page = ctk.CTkFrame(content, fg_color="transparent")

    def show_page(selected_page):
        # Hide all other pages before displaying the selected one.
        for page in (booking_page, trips_page, profile_page):
            page.pack_forget()

        selected_page.pack(fill="both", expand=True)

        # Highlight the navigation button for the page currently being shown.
        for button, page in (
            (booking_nav, booking_page),
            (trips_nav, trips_page),
            (profile_nav, profile_page)
        ):
            if page == selected_page:
                button.configure(fg_color="#2D42CD", text_color="#FFFFFF")
            else:
                button.configure(fg_color="#D2E3CC", text_color="#24292F")

    booking_nav = ctk.CTkButton(
        navigation,
        text="Book a Trip",
        height=42,
        corner_radius=10,
        command=lambda: show_page(booking_page)
    )
    booking_nav.pack(side="left", fill="x", expand=True, padx=(35, 8), pady=10)

    trips_nav = ctk.CTkButton(
        navigation,
        text="My Trips",
        height=42,
        corner_radius=10,
        command=lambda: show_page(trips_page)
    )
    trips_nav.pack(side="left", fill="x", expand=True, padx=8, pady=10)

    profile_nav = ctk.CTkButton(
        navigation,
        text="Profile Settings",
        height=42,
        corner_radius=10,
        command=lambda: show_page(profile_page)
    )
    profile_nav.pack(side="left", fill="x", expand=True, padx=(8, 35), pady=10)

    # Welcome card displaying the customer's name.
    welcome_card = ctk.CTkFrame(
        booking_page,
        fg_color=CARD_COLOR,
        corner_radius=16,
        border_width=1,
        border_color=BORDER_COLOR
    )
    welcome_card.pack(fill="x", padx=35, pady=(12, 10))

    welcome = ctk.CTkLabel(
        welcome_card,
        text="Welcome, " + customer.full_name + "!",
        font=("Arial", 28, "bold"),
        text_color="#24292F"
    )
    welcome.pack(anchor="w", padx=30, pady=(16, 3))

    description = ctk.CTkLabel(
        welcome_card,
        text="Your Rush Aid customer dashboard.",
        font=("Arial", 16),
        text_color="#24292F"
    )
    description.pack(anchor="w", padx=30, pady=(0, 16))

    # Book a Trip section: prepare the container for the booking form.
    booking_card = ctk.CTkFrame(
        booking_page,
        fg_color=CARD_COLOR,
        corner_radius=16,
        border_width=1,
        border_color=BORDER_COLOR
    )
    booking_card.pack(fill="x", padx=35, pady=(0, 12))

    booking_card.grid_columnconfigure(0, weight=1)
    # Use two equal columns for the pickup and destination fields.
    booking_card.grid_columnconfigure(1, weight=1)

    booking_heading = ctk.CTkLabel(
        booking_card,
        text="Book a Trip",
        font=("Arial", 24, "bold"),
        text_color="#24292F"
    )
    booking_heading.grid(
        row=0, column=0, columnspan=2, pady=(24, 12)
    )

    booking_divider = ctk.CTkFrame(
        booking_card,
        height=2,
        corner_radius=0,
        fg_color="#A8B7A6"
    )
    booking_divider.grid(
        row=1, column=0, columnspan=2,
        sticky="ew", padx=40, pady=(0, 16)
    )
    form_frame = ctk.CTkFrame(
        booking_card,
        fg_color="transparent"
    )
    form_frame.grid(
        row=2, column=0, columnspan=2, sticky="ew", padx=65, pady=(10, 6)
    )
    form_frame.grid_columnconfigure(0, weight=1)
    form_frame.grid_columnconfigure(1, weight=1)

    # Get valid pickup and destination pairs from the route manager.
    available_routes = get_available_routes()

    pickup_locations = []

    # This loop adds pick up locations to the list while preventing duplicates. 
    for pickup, destination in available_routes:
        if pickup not in pickup_locations:
            pickup_locations.append(pickup)

    if available_routes:
        # When the pickup changes, updates to show only destinations that can be reached from it.
        def update_destinations(selected_pickup):
            destinations = []

            for pickup, destination in available_routes:
                if pickup == selected_pickup:
                    destinations.append(destination)

            destination_menu.configure(values=destinations)
            destination_menu.set(destinations[0])

        pickup_label = ctk.CTkLabel(
            form_frame,
            text="Pickup Location"
        )
        pickup_label.grid(
            row=0, column=0, sticky="w", padx=(0, 24), pady=(0, 8)
        )

        destination_label = ctk.CTkLabel(
            form_frame,
            text="Destination"
        )
        destination_label.grid(
            row=0, column=1, sticky="w", padx=(24, 0), pady=(0, 8)
        )

        # Connect the pickup dropdown to the destination update function.
        pickup_menu = ctk.CTkOptionMenu(
            form_frame,
            values=pickup_locations,
            width=300,
            height=42,
            command=update_destinations
        )
        pickup_menu.grid(
            row=1, column=0, sticky="ew", padx=(0, 24), pady=(0, 18)
        )

        destination_menu = ctk.CTkOptionMenu(
            form_frame,
            values=["Select a destination"],
            width=300,
            height=42
        )
        destination_menu.grid(
            row=1, column=1, sticky="ew", padx=(24, 0), pady=(0, 18)
        )

        update_destinations(pickup_locations[0])

        date_label = ctk.CTkLabel(
            form_frame,
            text="Pickup Date"
        )
        date_label.grid(
            row=2, column=0, sticky="w", padx=(0, 24), pady=(0, 8)
        )

        time_label = ctk.CTkLabel(
            form_frame,
            text="Pickup Time"
        )
        time_label.grid(
            row=2, column=1, sticky="w", padx=(24, 0), pady=(0, 8)
        )

        # Setting the default pickup date to tomorrow and the default pickup time to 09:00.
        # If you change the values, also update the reset values in the submit_booking.
        selected_pickup_date = date.today() + timedelta(days=1)
        selected_pickup_time = "09:00"

        # Update the selected date and its button label after the calendar is confirmed.
        def set_pickup_date(chosen_date):
            nonlocal selected_pickup_date
            selected_pickup_date = chosen_date
            date_button.configure(text=chosen_date.strftime("%d %b %Y") + "   \u25be")

        # Update the selected time and its button label after the time picker is confirmed.
        def set_pickup_time(chosen_time):
            nonlocal selected_pickup_time
            selected_pickup_time = chosen_time
            time_button.configure(text=chosen_time + "   \u25be")

        # Open the in-window calendar when the customer clicks the date button.
        date_button = ctk.CTkButton(
            form_frame, text="", width=210, height=42, corner_radius=8,
            fg_color="#378AC4", hover_color="#2F6C95", text_color="#FFFFFF",
            border_width=0, font=("Arial", 16),
            command=lambda: choose_pickup_date(
                dashboard, selected_pickup_date, set_pickup_date, date_button
            )
        )
        date_button.grid(row=3, column=0, sticky="w", padx=(0, 24), pady=(0, 10))

        # Open the time picker when the time button is clicked; the interval is set in trip_picker.py.
        time_button = ctk.CTkButton(
            form_frame, text="", width=125, height=42, corner_radius=8,
            fg_color="#378AC4", hover_color="#2F6C95", text_color="#FFFFFF",
            border_width=0, font=("Arial", 16),
            command=lambda: choose_pickup_time(
                dashboard, selected_pickup_time, set_pickup_time, time_button
            )
        )
        time_button.grid(row=3, column=1, sticky="w", padx=(24, 0), pady=(0, 10))
        set_pickup_date(selected_pickup_date)
        set_pickup_time(selected_pickup_time)

        # Read the form, check the selected time and submit the trip request.
        def submit_booking():
            nonlocal current_trips_page
            pickup_date = selected_pickup_date.strftime("%Y-%m-%d")
            pickup_time = selected_pickup_time
            # Business rule: the pickup must be in the future. The model also checks this before saving.
            # a minimum advance booking period has not been implemented.
            if datetime.strptime(pickup_date + " " + pickup_time, "%Y-%m-%d %H:%M") <= datetime.now():
                messagebox.showerror("Invalid Pickup", "Please select a pickup date and time in the future.")
                return

            # Pass the selected values to the Customer model to validate, calculate and save the booking.
            booking_id = customer.request_booking(
                pickup_menu.get(),
                destination_menu.get(),
                pickup_date,
                pickup_time
            )
            if not booking_id:
                messagebox.showerror(
                    "Booking Failed",
                    "Please check the trip details and try again."
                )
                return

            messagebox.showinfo(
                "Booking Submitted",
                "Your trip has been requested!\n"
                + "Booking ID: " + str(booking_id)
                + "\nStatus: Pending"
            )
            # Reset the date and time to the default values after a successful booking.
            set_pickup_date(date.today() + timedelta(days=1))
            set_pickup_time("09:00")

            # Reset the My Trips page number and refresh its records.
            current_trips_page = 0
            refresh_trips()

        booking_button = ctk.CTkButton(
            booking_card,
            text="Request Trip",
            width=200,
            height=42,
            corner_radius=10,
            fg_color="#2D42CD",
            hover_color="#2033A8",
            command=submit_booking
        )
        booking_button.grid(
            row=3, column=0, columnspan=2, pady=(22, 28)
        )

    else:
        no_routes = ctk.CTkLabel(
            booking_card,
            text="No booking routes are currently available."
        )
        no_routes.grid(
            row=3, column=0, columnspan=2, pady=25
        )

    # My Trips section: a compact list and a single details panel.
    trips_card = ctk.CTkFrame(
        trips_page,
        fg_color=CARD_COLOR,
        corner_radius=16,
        border_width=1,
        border_color=BORDER_COLOR
    )
    trips_card.pack(fill="both", expand=True, padx=35, pady=(8, 12))

    trips_heading = ctk.CTkLabel(
        trips_card,
        text="My Trips",
        font=("Arial", 24, "bold"),
        text_color="#24292F"
    )
    trips_heading.pack(pady=(14, 2))

    trips_description = ctk.CTkLabel(
        trips_card,
        text="Choose a trip on the left to view its details on the right.",
        font=("Arial", 13),
        text_color="#4C5B4C"
    )
    trips_description.pack(pady=(0, 10))

    # Simplify the statuses displayed to the customer by using four status options instead of the six stored in the database
    status_options = ["Pending", "Accepted", "Completed", "Cancelled"]
    current_status = "Pending"
    status_filter = ctk.CTkSegmentedButton(
        trips_card,
        values=status_options,
        height=32,
        fg_color="#D4E1D0",
        selected_color="#2D42CD",
        selected_hover_color="#2033A8",
        unselected_color="#59739A",
        unselected_hover_color="#405E86",
        text_color="#FFFFFF",
        command=lambda status: change_trip_filter(status)
    )
    status_filter.pack(fill="x", padx=26, pady=(0, 10))

    # currently a 2 colum frame, allocating more space to the trip details panel.
    trips_columns = ctk.CTkFrame(trips_card, fg_color="transparent")
    trips_columns.pack(fill="both", expand=True, padx=22, pady=(0, 8))
    trips_columns.grid_columnconfigure(0, weight=4)
    trips_columns.grid_columnconfigure(1, weight=6)
    trips_columns.grid_rowconfigure(0, weight=1)

    list_panel = ctk.CTkFrame(
        trips_columns, fg_color="#E1EADF", corner_radius=12,
        border_width=1, border_color=BORDER_COLOR
    )
    list_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

    list_heading = ctk.CTkLabel(
        list_panel, text="Trips", font=("Arial", 17, "bold"), text_color="#24292F"
    )
    list_heading.pack(anchor="w", padx=14, pady=(12, 6))

    # Create the frame that holds the current page of trip rows.
    trips_list = ctk.CTkFrame(list_panel, fg_color="transparent")
    trips_list.pack(fill="both", expand=True, padx=12, pady=(0, 8))

    # Create a single frame to display the details of the selected trip.
    # Previosuly a separate card was created for every trip, which resulted in lag as the booking count increased.
    # Using a single details panel reduced the issue.
    selected_trip_area = ctk.CTkFrame(
        trips_columns, fg_color="#F1F6EE", corner_radius=12,
        border_width=1, border_color="#89988B"
    )
    selected_trip_area.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

    # Customise: trips_per_page controls the number of rows displayed at once.
    # Check the fixed dashboard layout if this number is increased.
    trips_per_page = 5
    current_trips_page = 0
    selected_booking_id = None
    selected_trip_record = None
    trip_buttons = {}

    # Choose colours for the different displayed trip statuses.
    status_colours = {
        "Pending": "#F3E4BC",
        "Accepted": "#D6E4FA",
        "Confirmed": "#D6E4FA",
        "In Progress": "#D7E9CF",
        "Completed": "#BFE1CA",
        "Cancelled": "#DDDCD7"
    }

    # Create the trip details widgets once so selecting another trip only changes their contents.
    trip_header = ctk.CTkFrame(selected_trip_area, fg_color="transparent")
    trip_header.pack(fill="x", padx=16, pady=(16, 8))

    trip_title = ctk.CTkLabel(
        trip_header, text="Trip Details", font=("Arial", 18, "bold"),
        text_color="#24292F"
    )
    trip_title.pack(side="left")

    status_label = ctk.CTkLabel(
        trip_header, text="", font=("Arial", 12, "bold"),
        text_color="#24332C", fg_color="#DDDCD7", corner_radius=8,
        width=100, height=28
    )
    status_label.pack(side="right")

    route_label = ctk.CTkLabel(
        selected_trip_area, text="Select a trip to view details.",
        font=("Arial", 13), text_color="#24292F", justify="left", anchor="w",
        wraplength=485
    )
    route_label.pack(fill="x", padx=18, pady=(0, 10))

    # Group the pickup time, estimated arrival and fare in one frame.
    details_frame = ctk.CTkFrame(
        selected_trip_area, fg_color="#E3ECE0", corner_radius=8,
        border_width=1, border_color="#89988B"
    )
    details_frame.pack(fill="x", padx=16, pady=(0, 12))

    details_values = {}
    # Create the three columns and store the value labels for later updates.
    for column, label in enumerate(("Pickup", "Estimated Arrival", "Fare")):
        details_frame.grid_columnconfigure(column, weight=1)
        detail_box = ctk.CTkFrame(details_frame, fg_color="transparent")
        detail_box.grid(row=0, column=column, sticky="w", padx=8, pady=10)
        ctk.CTkLabel(
            detail_box, text=label, font=("Arial", 11), text_color="#526252"
        ).pack(anchor="w")
        details_values[label] = ctk.CTkLabel(
            detail_box, text="—", font=("Arial", 12, "bold"), text_color="#24292F"
        )
        details_values[label].pack(anchor="w", pady=(4, 0))

    # Create the frame and label for the selected trip's driver and vehicle details.
    driver_frame = ctk.CTkFrame(
        selected_trip_area, fg_color="#E3ECE0", corner_radius=8,
        border_width=1, border_color="#CAD8C6"
    )
    driver_frame.pack(fill="x", padx=16, pady=(0, 10))

    ctk.CTkLabel(
        driver_frame, text="Driver & Vehicle", font=("Arial", 14, "bold"),
        text_color="#24292F"
    ).pack(anchor="w", padx=12, pady=(8, 3))
    driver_details_label = ctk.CTkLabel(
        driver_frame, text="Driver not assigned yet.",
        font=("Arial", 12), text_color="#24292F", justify="left", anchor="w",
        wraplength=490
    )
    driver_details_label.pack(fill="x", padx=12, pady=(0, 9))

    # Business rule: only Pending, Assigned or Confirmed trips can be cancelled before the cutoff.
    def can_cancel_trip(booking):
        if booking is None or booking[6] not in ("Pending", "Assigned", "Confirmed"):
            return False
        pickup_date_time = datetime.fromisoformat(booking[3])
        # Customise: change hours=2 here to match the cutoff in models/customer.py.
        # Also update the cancellation messages in this dashboard if the duration changes.
        return pickup_date_time >= datetime.now() + timedelta(hours=2)

    # Check the selected trip and ask the customer to confirm the cancellation.
    def cancel_selected_trip():
        if selected_trip_record is None:
            return
        booking_id, pickup, destination, pickup_datetime = selected_trip_record[:4]
        if not can_cancel_trip(selected_trip_record):
            messagebox.showerror("Cancellation Unavailable", "Trips cannot be cancelled within two hours of pickup or after they have started.")
            refresh_trips()
            return
        pickup_display = datetime.strptime(
            pickup_datetime[:16], "%Y-%m-%d %H:%M"
        ).strftime("%d %b %Y, %H:%M")
        confirm = messagebox.askyesno(
            "Cancel Trip",
            "Are you sure you want to cancel this trip?\n\n"
            + pickup + " to " + destination + "\nPickup: " + pickup_display
        )
        if not confirm:
            return
        # The Customer model checks the owner, status and cutoff again before updating SQLite.
        cancelled = customer.cancel_booking(booking_id)
        if cancelled:
            messagebox.showinfo("Trip Cancelled", "Your trip has been cancelled.")
        else:
            messagebox.showerror("Cancellation Failed", "This trip can no longer be cancelled. The two-hour cancellation window may have closed.")
        refresh_trips()

    actions_frame = ctk.CTkFrame(selected_trip_area, fg_color="transparent", height=42)
    actions_frame.pack(fill="x", padx=16, pady=(0, 10))
    actions_frame.pack_propagate(False)

    cancellation_note = ctk.CTkLabel(
        actions_frame, text="", font=("Arial", 11),
        text_color="#526252", anchor="w", justify="left", wraplength=300
    )
    cancellation_note.pack(side="left", fill="x", expand=True)

    cancel_button = ctk.CTkButton(
        actions_frame, text="Cancel Trip", width=130, height=32,
        corner_radius=10, fg_color="#CD2D42", hover_color="#AA2638",
        command=cancel_selected_trip
    )

    # Translate the database statuses into the four categories shown to the customer.
    # I could not identify a better way to keep customers informed.
    def customer_trip_status(status):
        # A trip that has been assigned but not confirmed is still Pending to the customer.
        if status in ("Pending", "Assigned"):
            return "Pending"
        # Confirmed and In Progress are both shown as Accepted.
        if status in ("Confirmed", "In Progress"):
            return "Accepted"
        return status

    # Update the selected trip record and the existing details widgets.
    def show_trip_details(booking):
        nonlocal selected_booking_id, selected_trip_record
        selected_trip_record = booking
        selected_booking_id = booking[0] if booking is not None else None

        # Highlight the selected trip in the list.
        for booking_id, button in trip_buttons.items():
            button.configure(
                fg_color="#CBDCC7" if booking_id == selected_booking_id else "#F1F6EE"
            )

        # Reset the details panel and hide the cancellation button when there is no trip selected.
        if booking is None:
            status_label.configure(text="", fg_color="#DDDCD7")
            route_label.configure(text="Select a trip on the left to view its details.")
            for value in details_values.values():
                value.configure(text="—")
            driver_details_label.configure(text="Driver information will appear here.")
            cancel_button.pack_forget()
            cancellation_note.configure(text="")
            return

        booking_id, pickup, destination, pickup_datetime, arrival, cost, status, driver_name, vehicle_model, licence_plate = booking

        # Format the saved pickup and arrival times for display.
        pickup_display = datetime.strptime(
            pickup_datetime[:16], "%Y-%m-%d %H:%M"
        ).strftime("%d %b %Y, %H:%M")
        arrival_display = datetime.strptime(
            arrival[:16], "%Y-%m-%d %H:%M"
        ).strftime("%d %b %Y, %H:%M")

        # Show the customer-facing status and its matching colour.
        display_status = customer_trip_status(status)
        status_label.configure(text=display_status, fg_color=status_colours.get(display_status, "#DDDCD7"))

        # Update the locations, times and fare for the selected trip.
        route_label.configure(text="From: " + pickup + "\nTo:      " + destination)
        details_values["Pickup"].configure(text=pickup_display)
        details_values["Estimated Arrival"].configure(text=arrival_display)
        details_values["Fare"].configure(text="TT$" + f"{cost:.2f}")

        # Business rule: hide driver details until acceptance, and also hide them for cancelled trips.
        # Initial design had assigned drivers shown even if they had not accepted the trip.
        if status in ("Pending", "Assigned"):
            driver_details_label.configure(text="Waiting for a driver to accept this trip.")
        elif status == "Cancelled":
            driver_details_label.configure(text="This trip has been cancelled.")
        elif status in ("Confirmed", "In Progress", "Completed") and driver_name:
            driver_details_label.configure(
                text="Driver: " + driver_name
                + "\nVehicle: " + (vehicle_model or "Not available")
                + "\nLicence Plate: " + (licence_plate or "Not available")
            )
        else:
            driver_details_label.configure(text="Driver and vehicle information is not available.")

        # Show the Cancel Trip button when the selected trip passes the cancellation check.
        if can_cancel_trip(booking):
            cancellation_note.configure(text="*you are permitted to cancel a trip 2 hours before pickup")
            cancel_button.pack(side="right", padx=0, pady=4)
        else:
            cancellation_note.configure(
                text="Cancellation window closed." if status in ("Pending", "Assigned", "Confirmed") else ""
            )
            cancel_button.pack_forget()

    # Reload the customer's bookings and apply the current status filter.
    def refresh_trips():
        nonlocal current_trips_page, selected_booking_id
        bookings = customer.get_bookings()
        bookings = [booking for booking in bookings if customer_trip_status(booking[6]) == current_status]

        # Calculate the number of pages needed to display all trips and ensure the current page does not exceed the last available page.
        total_pages = max(1, (len(bookings) + trips_per_page - 1) // trips_per_page)
        current_trips_page = min(current_trips_page, total_pages - 1)

        # Remove the old list widgets before creating rows for the current page.
        for widget in trips_list.winfo_children():
            widget.destroy()
        trip_buttons.clear()

        list_heading.configure(text="Trips (" + str(len(bookings)) + ")")
        # Update the page counter and disable navigation at the first or last page.
        page_label.configure(text=f"Page {current_trips_page + 1} of {total_pages}")
        previous_button.configure(state="normal" if current_trips_page > 0 else "disabled")
        next_button.configure(state="normal" if current_trips_page < total_pages - 1 else "disabled")

        # Show an empty-state message when no trips match the chosen status.
        if not bookings:
            selected_booking_id = None
            message = "No trips with this status."
            ctk.CTkLabel(
                trips_list, text=message, text_color="#24292F", wraplength=290
            ).pack(pady=20)
            show_trip_details(None)
            return

        # List slicing retrieves a portion of a list using a starting index and excluding the ending index
        # This is used to retrieve only the trps that should be displayed on the current page.
        start = current_trips_page * trips_per_page
        page_bookings = bookings[start:start + trips_per_page]
        selected_trip = page_bookings[0]

        for booking in page_bookings:
            booking_id, pickup, destination, pickup_datetime, arrival, cost, status = booking[:7]
            pickup_display = datetime.strptime(
                pickup_datetime[:16], "%Y-%m-%d %H:%M"
            ).strftime("%d %b %Y, %H:%M")

            # Create a compact row containing the pickup time, status and location names.
            trip_button = ctk.CTkFrame(
                trips_list, fg_color="#F1F6EE", corner_radius=8,
                border_width=1, border_color="#89988B"
            )
            trip_button.pack(fill="x", pady=(0, 5))

            row_heading = ctk.CTkFrame(trip_button, fg_color="transparent")
            row_heading.pack(fill="x", padx=10, pady=(5, 0))
            date_text = ctk.CTkLabel(
                row_heading, text=pickup_display, height=19,
                font=("Arial", 12, "bold"), text_color="#24292F", anchor="w"
            )
            date_text.pack(side="left")
            status_text = ctk.CTkLabel(
                row_heading, text=customer_trip_status(status), height=19,
                width=75, corner_radius=6, fg_color=status_colours.get(
                    customer_trip_status(status), "#DDDCD7"
                ), font=("Arial", 11, "bold"), text_color="#24332C"
            )
            status_text.pack(side="right")
            from_text = ctk.CTkLabel(
                trip_button, text="From: " + pickup, height=17,
                font=("Arial", 11), text_color="#24292F",
                anchor="w", justify="left", wraplength=325
            )
            from_text.pack(fill="x", padx=10)
            to_text = ctk.CTkLabel(
                trip_button, text="To: " + destination, height=17,
                font=("Arial", 11), text_color="#24292F",
                anchor="w", justify="left", wraplength=325
            )
            to_text.pack(fill="x", padx=10, pady=(0, 5))

            # Pass this row's booking into the selection function so each row remembers its own trip.
            def select_this_trip(event, selected=booking):
                show_trip_details(selected)

            # Bind the whole row and its labels to the same click action.
            for item in (trip_button, row_heading, date_text, status_text, from_text, to_text):
                item.bind("<Button-1>", select_this_trip)

            trip_buttons[booking_id] = trip_button
            # Keep the selected trip when it is still on the displayed page.
            if booking_id == selected_booking_id:
                selected_trip = booking

        show_trip_details(selected_trip)

    # Reset to the first page when the customer chooses a different status.
    def change_trip_filter(status):
        nonlocal current_status, current_trips_page, selected_booking_id
        current_status = status
        current_trips_page = 0
        selected_booking_id = None
        refresh_trips()

    # Move forwards or backwards through the trip pages.
    def change_trips_page(direction):
        nonlocal current_trips_page, selected_booking_id
        current_trips_page = max(0, current_trips_page + direction)
        selected_booking_id = None
        refresh_trips()

    # Page navigation and refresh controls below the trip list and details.
    page_controls = ctk.CTkFrame(trips_card, fg_color="transparent")
    page_controls.pack(fill="x", padx=24, pady=(0, 10))

    previous_button = ctk.CTkButton(
        page_controls, text="Previous", width=95,
        command=lambda: change_trips_page(-1)
    )
    previous_button.pack(side="left", padx=(0, 10))

    page_label = ctk.CTkLabel(page_controls, text="Page 1 of 1", text_color="#24292F")
    page_label.pack(side="left")

    next_button = ctk.CTkButton(
        page_controls, text="Next", width=95,
        command=lambda: change_trips_page(1)
    )
    next_button.pack(side="left", padx=10)

    refresh_button = ctk.CTkButton(
        page_controls, text="Refresh Trips", width=135, height=34,
        corner_radius=10, fg_color="#2D42CD", hover_color="#2033A8",
        command=refresh_trips
    )
    refresh_button.pack(side="right")

    # Select Pending and load the trip list when the dashboard is created.
    status_filter.set("Pending")
    refresh_trips()

    # Profile Settings section: contact details and assistance preferences.
    profile_card = ctk.CTkFrame(
        profile_page,
        fg_color=CARD_COLOR,
        corner_radius=16,
        border_width=1,
        border_color=BORDER_COLOR
    )
    profile_card.pack(fill="x", padx=35, pady=(12, 12))
    profile_card.grid_columnconfigure(0, weight=1)

    profile_heading = ctk.CTkLabel(
        profile_card,
        text="Profile Settings",
        font=("Arial", 24, "bold"),
        text_color="#24292F"
    )
    profile_heading.grid(row=0, column=0, pady=(20, 5))

    profile_description = ctk.CTkLabel(
        profile_card,
        text="Update your contact details and assistance preferences.",
        font=("Arial", 14),
        text_color="#526252"
    )
    profile_description.grid(row=1, column=0, pady=(0, 12))

    profile_divider = ctk.CTkFrame(
        profile_card,
        height=2,
        corner_radius=0,
        fg_color="#A8B7A6"
    )
    profile_divider.grid(row=2, column=0, sticky="ew", padx=35, pady=(0, 12))

    contact_frame = ctk.CTkFrame(profile_card, fg_color="transparent")
    contact_frame.grid(row=3, column=0, sticky="ew", padx=75)
    contact_frame.grid_columnconfigure(0, weight=1)
    contact_frame.grid_columnconfigure(1, weight=1)

    # Retrieve the saved contact information before creating the editable fields.
    phone, email, address = customer.get_contact_details()

    # This function creates a label and an entry field for each contact detail when called.
    # This avoid having to repeat the same GUI code for each field.
    def add_profile_field(label_text, current_value, row, column, columnspan=1):
        field_frame = ctk.CTkFrame(contact_frame, fg_color="transparent")
        field_frame.grid(
            row=row,
            column=column,
            columnspan=columnspan,
            sticky="ew",
            padx=10,
            pady=(0, 12)
        )

        field_label = ctk.CTkLabel(
            field_frame,
            text=label_text,
            text_color="#24292F"
        )
        field_label.pack(anchor="w", pady=(0, 3))

        field_entry = ctk.CTkEntry(
            field_frame,
            height=40,
            corner_radius=10,
            fg_color="#F2F6EF",
            text_color="#24292F",
            border_color="#9AAC9A",
            border_width=1
        )
        field_entry.pack(fill="x")
        # Fill the entry with its current saved value, or leave it blank.
        field_entry.insert(0, current_value or "")
        return field_entry

    # Create the editable fields for the customer information. 
    profile_phone = add_profile_field("Phone Number", phone, 0, 0)
    profile_email = add_profile_field("Email Address", email, 0, 1)
    profile_address = add_profile_field("Home Address (Optional)", address, 1, 0, 2)

    # Create the assistance preferences panel.
    assistance_frame = ctk.CTkFrame(
        profile_card,
        fg_color="#E1EADF",
        corner_radius=10,
        border_width=1,
        border_color=BORDER_COLOR
    )
    assistance_frame.grid(row=4, column=0, sticky="ew", padx=85, pady=(5, 10))

    profile_assistance_heading = ctk.CTkLabel(
        assistance_frame,
        text="Accessibility & Assistance Needs (Optional)",
        font=("Arial", 15, "bold"),
        text_color="#24292F"
    )
    profile_assistance_heading.pack(anchor="w", padx=20, pady=(12, 3))

    assistance_description = ctk.CTkLabel(
        assistance_frame,
        text="Select any assistance you may need during your trip.",
        text_color="#526252"
    )
    assistance_description.pack(anchor="w", padx=20, pady=(0, 10))

    assistance_options = ctk.CTkFrame(assistance_frame, fg_color="transparent")
    assistance_options.pack(anchor="w", padx=20, pady=(0, 16))

    profile_mobility = ctk.CTkCheckBox(
        assistance_options,
        text="Mobility Assistance",
        fg_color="#2D42CD"
    )
    profile_mobility.pack(side="left", padx=(0, 45))

    profile_visual = ctk.CTkCheckBox(
        assistance_options,
        text="Visual Assistance",
        fg_color="#2D42CD"
    )
    profile_visual.pack(side="left")

    # Tick the options that the customer previously saved.
    saved_needs = customer.get_assistance_needs()

    if "Mobility Assistance" in saved_needs:
        profile_mobility.select()

    if "Visual Assistance" in saved_needs:
        profile_visual.select()

    # Validate the form before sending the updated profile information to the model.
    def save_profile():
        phone = profile_phone.get().strip()
        email = profile_email.get().strip()
        address = profile_address.get().strip()

        # Business rule: phone and email are required; the home address is optional.
        if not phone or not email:
            messagebox.showerror(
                "Missing Information",
                "Phone number and email address are required."
            )
            return

        # Reuse the contact validation functions from the Customer model.
        if not is_valid_phone(phone):
            messagebox.showerror(
                "Invalid Phone Number",
                "Please enter a phone number with 7, 10 or 11 digits."
            )
            return

        if not is_valid_email(email):
            messagebox.showerror(
                "Invalid Email Address",
                "Please enter a valid email address."
            )
            return

        # Collect the currently selected assistance options; an empty list removes all previous selections.
        assistance_needs = []

        if profile_mobility.get() == 1:
            assistance_needs.append("Mobility Assistance")

        if profile_visual.get() == 1:
            assistance_needs.append("Visual Assistance")

        # Save the contact details first, and only attempt to update assistance needs if this succeeds.
        contact_updated = customer.update_contact_details(
            phone, email, address
        )

        if not contact_updated:
            messagebox.showerror(
                "Update Failed",
                "Contact details could not be updated. The email may already be in use."
            )
            return

        # Assistance preferences are saved separately from the contact details.
        assistance_updated = customer.update_assistance_needs(
            assistance_needs
        )

        if contact_updated and assistance_updated:
            messagebox.showinfo(
                "Profile Updated",
                "Your profile has been updated successfully."
            )
        else:
            messagebox.showerror(
                "Update Failed",
                "Your profile could not be fully updated."
            )

    save_button = ctk.CTkButton(
        profile_card,
        text="Save Changes",
        width=180,
        height=42,
        corner_radius=10,
        fg_color="#2D42CD",
        hover_color="#2033A8",
        command=save_profile
    )
    save_button.grid(row=5, column=0, pady=(10, 22))

    # Open Book a Trip as the default customer page.
    show_page(booking_page)

    return dashboard