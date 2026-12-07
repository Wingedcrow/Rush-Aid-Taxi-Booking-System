import customtkinter as ctk
from models.driver import get_driver_by_user_id
from tkinter import messagebox, ttk
from datetime import datetime


# Colours used throughout the driver dashboard.
BACKGROUND_COLOR = "#EEF4EA"
NAV_COLOR = "#DEE9D9"
CARD_COLOR = "#E8EFE5"
TEXT_COLOR = "#24292F"
BLUE = "#2D42CD"


# Create the dashboard using the authenticated driver's account ID.
def create_driver_dashboard(app, user_id, username, logout_command):

    driver = get_driver_by_user_id(user_id)

    # Convert saved dates into a more readable form.
    def display_date(value):
        try:
            return datetime.fromisoformat(value).strftime("%d %b %Y, %H:%M")
        except (TypeError, ValueError):
            return str(value)[:16]

    dashboard = ctk.CTkFrame(
        app,
        fg_color=BACKGROUND_COLOR,
        corner_radius=0
    )
    dashboard.grid(row=0, column=0, columnspan=2, sticky="nsew")

    # Header containing the application name and Log Out button.
    header = ctk.CTkFrame(dashboard, fg_color=BLUE, corner_radius=0)
    header.pack(fill="x")

    app_name = ctk.CTkLabel(
        header,
        text="Rush Aid - Driver",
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
        text_color=BLUE,
        hover_color="#CFE0C9",
        command=logout_command
    )
    logout_button.pack(side="right", padx=30, pady=18)

    # Navigation for My Trips and Trip Details.
    navigation = ctk.CTkFrame(dashboard, fg_color=NAV_COLOR, corner_radius=0)
    navigation.pack(fill="x")

    trips_nav = ctk.CTkButton(
        navigation,
        text="My Trips",
        height=40,
        fg_color=BLUE,
        text_color="#FFFFFF",
        hover=False
    )
    trips_nav.pack(side="left", fill="x", expand=True, padx=(35, 8), pady=10)

    details_nav = ctk.CTkButton(
        navigation,
        text="Trip Details",
        height=40,
        fg_color="#D3E3CD",
        text_color=TEXT_COLOR,
        hover=False
    )
    details_nav.pack(side="left", fill="x", expand=True, padx=(8, 35), pady=10)

    # Welcome card showing the driver's name and vehicle information.
    welcome_card = ctk.CTkFrame(
        dashboard,
        fg_color=CARD_COLOR,
        corner_radius=14,
        border_width=1,
        border_color="#CAD8C6"
    )
    welcome_card.pack(fill="x", padx=35, pady=(12, 10))

    welcome = ctk.CTkLabel(
        welcome_card,
        text="Welcome, " + driver.full_name + "!",
        font=("Arial", 22, "bold"),
        text_color=TEXT_COLOR
    )
    welcome.pack(anchor="w", padx=22, pady=(10, 2))

    vehicle_details = ctk.CTkLabel(
        welcome_card,
        text="Vehicle: " + str(driver.vehicle_model or "Not recorded")
             + "  |  Licence Plate: " + str(driver.license_plate or "Not recorded"),
        font=("Arial", 13),
        text_color="#526252"
    )
    vehicle_details.pack(anchor="w", padx=22, pady=(0, 10))

    content = ctk.CTkFrame(dashboard, fg_color="transparent")
    content.pack(fill="both", expand=True)

    # Create separate frames for the trip list and selected trip details.
    trips_page = ctk.CTkFrame(content, fg_color="transparent")
    details_page = ctk.CTkFrame(content, fg_color="transparent")

    # Display one page at a time and highlight its navigation button.
    def show_page(page):
        trips_page.pack_forget()
        details_page.pack_forget()
        page.pack(fill="both", expand=True)

        if page == trips_page:
            trips_nav.configure(fg_color=BLUE, text_color="#FFFFFF")
            details_nav.configure(fg_color="#D3E3CD", text_color=TEXT_COLOR)
        else:
            trips_nav.configure(fg_color="#D3E3CD", text_color=TEXT_COLOR)
            details_nav.configure(fg_color=BLUE, text_color="#FFFFFF")

    # My Trips section: list the driver's assigned and active trips.
    trips_card = ctk.CTkFrame(
        trips_page,
        fg_color=CARD_COLOR,
        corner_radius=14,
        border_width=1,
        border_color="#CAD8C6"
    )
    trips_card.pack(fill="both", expand=True, padx=35, pady=(0, 15))

    heading_row = ctk.CTkFrame(trips_card, fg_color="transparent")
    heading_row.pack(fill="x", padx=20, pady=(15, 8))

    refresh_button = ctk.CTkButton(
        heading_row,
        text="Refresh Trips",
        width=150,
        height=38,
        fg_color=BLUE,
        hover_color="#2033A8"
    )
    refresh_button.pack(side="right")

    trips_heading = ctk.CTkLabel(
        heading_row,
        text="My Assigned Trips",
        font=("Arial", 23, "bold"),
        text_color=TEXT_COLOR
    )
    trips_heading.pack(anchor="w")

    trips_description = ctk.CTkLabel(
        trips_card,
        text="Select a trip, then open Trip Details to see the passenger and update its status.",
        font=("Arial", 13),
        text_color="#526252"
    )
    trips_description.pack(anchor="w", padx=20, pady=(0, 10))

    # Create the container for the trips table.
    table_frame = ctk.CTkFrame(trips_card, fg_color="transparent")
    table_frame.pack(fill="x", padx=20, pady=(0, 12))

    # Configure the fonts, colours and selection style for the driver's table.
    table_style = ttk.Style()
    table_style.configure(
        "RushAid.Driver.Treeview",
        background="#F1F6EE",
        foreground=TEXT_COLOR,
        fieldbackground="#F1F6EE",
        font=("Arial", 11),
        rowheight=32
    )
    table_style.configure(
        "RushAid.Driver.Treeview.Heading",
        background=NAV_COLOR,
        foreground=TEXT_COLOR,
        font=("Arial", 11, "bold")
    )
    table_style.map(
        "RushAid.Driver.Treeview",
        background=[("selected", BLUE)],
        foreground=[("selected", "#FFFFFF")]
    )

    # Create one Treeview row per trip instead of a separate details card for each.
    columns = ("Trip", "Pickup", "Destination", "Pickup Time", "Status")
    trips_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=7,
        selectmode="browse",
        style="RushAid.Driver.Treeview"
    )

    for column in columns:
        trips_table.heading(column, text=column, anchor="center")

    trips_table.column("Trip", width=60, anchor="center", stretch=False)
    trips_table.column("Pickup", width=230, anchor="center")
    trips_table.column("Destination", width=230, anchor="center")
    trips_table.column("Pickup Time", width=160, anchor="center")
    trips_table.column("Status", width=115, anchor="center", stretch=False)

    # Connect the scrollbar to the trips table so the rest of the dashboard stays in place.
    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=trips_table.yview
    )
    trips_table.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    trips_table.pack(side="left", fill="x", expand=True)

    view_button = ctk.CTkButton(
        trips_card,
        text="View Trip Details",
        width=190,
        height=40,
        fg_color=BLUE,
        hover_color="#2033A8"
    )
    view_button.pack(anchor="e", padx=20, pady=(0, 14))

    # Trip Details section for the booking selected by the driver.
    details_card = ctk.CTkFrame(
        details_page,
        fg_color=CARD_COLOR,
        corner_radius=14,
        border_width=1,
        border_color="#CAD8C6"
    )
    details_card.pack(fill="both", expand=True, padx=35, pady=(0, 15))

    detail_title_row = ctk.CTkFrame(details_card, fg_color="transparent")
    detail_title_row.pack(fill="x", padx=23, pady=(15, 5))

    detail_status = ctk.CTkLabel(
        detail_title_row,
        text="No trip selected",
        width=125,
        height=32,
        corner_radius=8,
        fg_color=NAV_COLOR,
        text_color=TEXT_COLOR,
        font=("Arial", 13, "bold"),
        border_width=1,
        border_color="#89988B"
    )
    detail_status.pack(side="right")

    detail_heading = ctk.CTkLabel(
        detail_title_row,
        text="Trip Details",
        font=("Arial", 23, "bold"),
        text_color=TEXT_COLOR
    )
    detail_heading.pack(side="left")

    divider = ctk.CTkFrame(details_card, fg_color="#9EAD9C", height=1)
    divider.pack(fill="x", padx=23, pady=(5, 10))

    # Create a two-column area for the pickup, destination and times.
    trip_info = ctk.CTkFrame(details_card, fg_color="transparent")
    trip_info.pack(fill="x", padx=23, pady=(0, 9))
    trip_info.grid_columnconfigure(0, weight=1)
    trip_info.grid_columnconfigure(1, weight=1)

    # Reuse the same function to create each details label and value.
    def add_detail(column, row, label_text):
        field = ctk.CTkFrame(trip_info, fg_color="transparent")
        field.grid(row=row, column=column, sticky="ew", padx=(0, 15), pady=4)
        ctk.CTkLabel(
            field,
            text=label_text,
            text_color="#526252",
            font=("Arial", 12)
        ).pack(anchor="w")
        value = ctk.CTkLabel(
            field,
            text="—",
            text_color=TEXT_COLOR,
            font=("Arial", 14, "bold"),
            anchor="w"
        )
        value.pack(fill="x", anchor="w")
        return value

    pickup_value = add_detail(0, 0, "Pickup Location")
    destination_value = add_detail(1, 0, "Destination")
    time_value = add_detail(0, 1, "Pickup Time")
    arrival_value = add_detail(1, 1, "Estimated Arrival")

    # Create the passenger and recorded assistance information panel.
    passenger_frame = ctk.CTkFrame(
        details_card,
        fg_color="#E3ECE0",
        corner_radius=10,
        border_width=1,
        border_color="#89988B"
    )
    passenger_frame.pack(fill="x", padx=23, pady=(4, 9))

    passenger_heading = ctk.CTkLabel(
        passenger_frame,
        text="Passenger",
        font=("Arial", 13, "bold"),
        text_color=TEXT_COLOR
    )
    passenger_heading.pack(anchor="w", padx=16, pady=(8, 1))

    passenger_name = ctk.CTkLabel(
        passenger_frame,
        text="Select a trip from My Trips.",
        font=("Arial", 14),
        text_color=TEXT_COLOR,
        anchor="w"
    )
    passenger_name.pack(fill="x", padx=16)

    assistance_heading = ctk.CTkLabel(
        passenger_frame,
        text="Assistance Requirements",
        font=("Arial", 13, "bold"),
        text_color=TEXT_COLOR
    )
    assistance_heading.pack(anchor="w", padx=16, pady=(8, 1))

    assistance_value = ctk.CTkLabel(
        passenger_frame,
        text="No trip selected",
        font=("Arial", 13),
        text_color="#526252",
        anchor="w"
    )
    assistance_value.pack(fill="x", padx=16, pady=(0, 10))

    action_row = ctk.CTkFrame(details_card, fg_color="transparent")
    action_row.pack(fill="x", padx=23, pady=(0, 14))

    back_button = ctk.CTkButton(
        action_row,
        text="Back to My Trips",
        width=160,
        height=38,
        fg_color="#D3E3CD",
        text_color=TEXT_COLOR,
        hover_color="#C2D9BB",
        command=lambda: show_page(trips_page)
    )
    back_button.pack(side="left")

    # This button is initially disabled as the driver has not selected a trip yet
    action_button = ctk.CTkButton(
        action_row,
        text="Select a Trip",
        width=165,
        height=38,
        fg_color=BLUE,
        hover_color="#2033A8",
        state="disabled"
    )
    action_button.pack(side="right")

    # Keep the retrieved bookings in a dictionary using the booking ID as the key.
    bookings_by_id = {}

    # Load the selected booking into the existing details panel.
    def show_selected_trip():
        selected = trips_table.selection()

        # Clear the displayed details if there is no valid selection.
        if not selected or int(selected[0]) not in bookings_by_id:
            detail_heading.configure(text="Trip Details")
            detail_status.configure(text="No trip selected", fg_color=NAV_COLOR)
            for field in (pickup_value, destination_value, time_value, arrival_value):
                field.configure(text="—")
            passenger_name.configure(text="Select a trip from My Trips.")
            assistance_value.configure(text="No trip selected")
            action_button.configure(text="Select a Trip", state="disabled")
            return

        # Use the row ID to retrieve the corresponding booking from the dictionary.
        booking_id = int(selected[0])
        _, pickup, destination, pickup_time, arrival, status = bookings_by_id[booking_id]
        detail_heading.configure(text="Trip #" + str(booking_id))
        pickup_value.configure(text=pickup)
        destination_value.configure(text=destination)
        time_value.configure(text=display_date(pickup_time))
        arrival_value.configure(text=display_date(arrival))

        status_colours = {
            "Assigned": "#D6E4FA",
            "Confirmed": "#E4DDF7",
            "In Progress": "#F3E4BC"
        }
        detail_status.configure(text=status, fg_color=status_colours.get(status, NAV_COLOR))

        # Retrieve passenger and saved assistance details through the model, which checks booking ownership.
        passenger = driver.get_booking_passenger_details(booking_id)
        if passenger is None:
            passenger_name.configure(text="Passenger details unavailable")
            assistance_value.configure(text="Not available")
        else:
            name, assistance_needs = passenger
            passenger_name.configure(text=name)
            if assistance_needs:
                assistance_value.configure(text=", ".join(assistance_needs))
            else:
                assistance_value.configure(text="No assistance requirements recorded")

        # Change the action button depending on the current status of the selected trip.
        # This guides the driver through the correct order of confirming, starting and completing a trip. 
        if status == "Assigned":
            action_button.configure(text="Confirm Booking", state="normal")
        elif status == "Confirmed":
            action_button.configure(text="Start Trip", state="normal")
        elif status == "In Progress":
            action_button.configure(text="Complete Trip", state="normal")
        else:
            action_button.configure(text="No Action Available", state="disabled")

    # Require a valid selection before opening the details page.
    def open_trip_details(_event=None):
        selected = trips_table.selection()
        if not selected:
            messagebox.showwarning(
                "Select a Trip",
                "Please select a trip from My Trips first."
            )
            return
        show_selected_trip()
        show_page(details_page)

    # Allow the details page to be opened using either the buttons or a double-click.
    trips_table.bind("<Double-1>", open_trip_details)
    view_button.configure(command=open_trip_details)
    trips_nav.configure(command=lambda: show_page(trips_page))
    details_nav.configure(command=open_trip_details)

    # Determine the next trip action and ask the driver to confirm it.
    def update_selected_trip():
        selected = trips_table.selection()
        if not selected:
            return

        selected_id = int(selected[0])
        booking = bookings_by_id.get(selected_id)
        if booking is None:
            return

        current_status = booking[5]
        actions = {
            "Assigned": "Confirm Booking",
            "Confirmed": "Start Trip",
            "In Progress": "Complete Trip"
        }
        selected_action = actions.get(current_status)
        if selected_action is None:
            return

        confirm = messagebox.askyesno(
            "Update Trip",
            selected_action + " for Trip #" + str(selected_id) + "?"
        )
        if not confirm:
            return

        # Call the appropriate Driver method to validate and update the status in SQLite.
        if current_status == "Assigned":
            updated = driver.confirm_booking(selected_id)
        elif current_status == "Confirmed":
            updated = driver.start_trip(selected_id)
        else:
            updated = driver.complete_trip(selected_id)

        if updated:
            messagebox.showinfo(
                "Trip Updated",
                "Trip #" + str(selected_id) + " has been updated successfully."
            )
        else:
            messagebox.showerror(
                "Update Failed",
                "The trip status could not be updated."
            )

        # Refresh the list after the action; completed trips are no longer part of My Trips.
        refresh_trips()
        if current_status == "In Progress" and updated:
            show_page(trips_page)
        else:
            show_selected_trip()

    action_button.configure(command=update_selected_trip)

    # Retrieve the current assigned trips from the database and rebuild the table rows.
    def refresh_trips():
        previous_selection = trips_table.selection()
        previous_id = previous_selection[0] if previous_selection else None

        for item in trips_table.get_children():
            trips_table.delete(item)

        bookings_by_id.clear()
        bookings = driver.view_assigned_bookings() or []

        for booking in bookings:
            booking_id, pickup, destination, pickup_time, arrival, status = booking
            # Use the booking ID as the row ID so selecting a row identifies the correct booking.
            bookings_by_id[booking_id] = booking
            trips_table.insert(
                "", "end", iid=str(booking_id),
                values=(booking_id, pickup, destination, display_date(pickup_time), status)
            )

        # Restore the previous selection if it still exists, otherwise select the first trip if there is one.
        if previous_id is not None and int(previous_id) in bookings_by_id:
            selected_id = previous_id
        elif bookings:
            selected_id = str(bookings[0][0])
        else:
            selected_id = None

        if selected_id is not None:
            trips_table.selection_set(selected_id)
            trips_table.focus(selected_id)

        show_selected_trip()

    refresh_button.configure(command=refresh_trips)
    # Open My Trips and load the assigned bookings when the driver logs in.
    show_page(trips_page)
    refresh_trips()

    return dashboard
