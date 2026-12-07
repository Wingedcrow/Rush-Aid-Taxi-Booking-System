import customtkinter as ctk
from models.administrator import Administrator
from tkinter import messagebox, ttk
from datetime import datetime


# Colours used throughout the administrator dashboard.
BACKGROUND_COLOR = "#EEF4EA"
NAV_COLOR = "#DEE9D9"
CARD_COLOR = "#E8EFE5"
BORDER_COLOR = "#CAD8C6"
TEXT_COLOR = "#24292F"
BLUE = "#2D42CD"


# Create the administrator dashboard using the authenticated account.
def create_admin_dashboard(app, user_id, username, logout_command):
    admin = Administrator(user_id, username)

    # Convert the stored dates to a more readable format for display.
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
    header = ctk.CTkFrame(
        dashboard,
        fg_color=BLUE,
        corner_radius=0
    )
    header.pack(fill="x")

    app_name = ctk.CTkLabel(
        header,
        text="Rush Aid - Administration",
        font=("Arial", 25, "bold"),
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

    # Navigation for Pending Bookings and All Bookings.
    navigation = ctk.CTkFrame(
        dashboard,
        fg_color=NAV_COLOR,
        corner_radius=0
    )
    navigation.pack(fill="x")

    pending_button = ctk.CTkButton(
        navigation,
        text="Pending Bookings",
        height=38,
        fg_color=BLUE,
        hover_color="#2033A8"
    )
    pending_button.pack(side="left", fill="x", expand=True, padx=(35, 8), pady=(12, 6))

    all_button = ctk.CTkButton(
        navigation,
        text="All Bookings",
        height=38,
        fg_color="#CFE0C9",
        text_color=TEXT_COLOR,
        hover_color="#BED5B7"
    )
    all_button.pack(side="left", fill="x", expand=True, padx=(8, 35), pady=(12, 6))

    # Keep the heading and Refresh Bookings button above the content area.
    top_section = ctk.CTkFrame(
        dashboard,
        fg_color=NAV_COLOR,
        corner_radius=0
    )
    top_section.pack(fill="x")

    refresh_button = ctk.CTkButton(
        top_section,
        text="Refresh Bookings",
        width=160,
        height=40,
        fg_color=BLUE,
        hover_color="#2033A8"
    )
    refresh_button.pack(side="right", padx=35, pady=16)

    heading_area = ctk.CTkFrame(top_section, fg_color="transparent")
    heading_area.pack(side="left", padx=35, pady=13)

    heading = ctk.CTkLabel(
        heading_area,
        text="Pending Bookings",
        font=("Arial", 24, "bold"),
        text_color=TEXT_COLOR
    )
    heading.pack(anchor="w")

    description = ctk.CTkLabel(
        heading_area,
        text="Earliest pickup first  |  Select an available driver to assign a trip.",
        font=("Arial", 13),
        text_color="#526252"
    )
    description.pack(anchor="w", pady=(2, 0))

    # Create the frame for Pending Bookings.
    bookings_card = ctk.CTkFrame(
        dashboard,
        fg_color=CARD_COLOR,
        corner_radius=16,
        border_width=1,
        border_color=BORDER_COLOR
    )
    bookings_card.pack(fill="both", expand=True, padx=35, pady=(16, 20))

    # Prepare two columns for the pending list and the selected booking details.
    pending_content = ctk.CTkFrame(bookings_card, fg_color="transparent")
    pending_content.pack(fill="both", expand=True, padx=14, pady=14)
    pending_content.grid_columnconfigure(0, weight=0)
    pending_content.grid_columnconfigure(1, weight=1)
    pending_content.grid_rowconfigure(0, weight=1)

    # Create the frame for the complete booking history.
    all_bookings_card = ctk.CTkFrame(
        dashboard,
        fg_color=CARD_COLOR,
        corner_radius=16,
        border_width=1,
        border_color=BORDER_COLOR
    )

    # Search and status controls for the booking history.
    search_row = ctk.CTkFrame(all_bookings_card, fg_color="transparent")
    search_row.pack(fill="x", padx=16, pady=(16, 10))

    search_entry = ctk.CTkEntry(
        search_row,
        width=350,
        height=38,
        placeholder_text="Search bookings...",
        fg_color="#F1F6EE",
        text_color=TEXT_COLOR,
        border_color="#89988B"
    )
    search_entry.pack(side="left", padx=(0, 12))

    status_menu = ctk.CTkOptionMenu(
        search_row,
        values=["All Statuses", "Pending", "Assigned", "Confirmed",
                "In Progress", "Completed", "Cancelled"],
        width=150,
        height=38,
        fg_color=BLUE
    )
    status_menu.pack(side="left")
    status_menu.set("All Statuses")

    booking_count = ctk.CTkLabel(
        search_row,
        text="0 bookings",
        text_color="#526252"
    )
    booking_count.pack(side="right", padx=6)

    table_area = ctk.CTkFrame(all_bookings_card, fg_color="#F1F6EE")
    table_area.pack(fill="both", expand=True, padx=16, pady=(0, 16))
    table_area.grid_rowconfigure(0, weight=1)
    table_area.grid_columnconfigure(0, weight=1)

    # Configure the appearance of the booking tables, their headings and selected rows.
    table_style = ttk.Style()
    table_style.configure(
        "RushAid.Treeview",
        font=("Arial", 11),
        rowheight=32,
        background="#F1F6EE",
        foreground=TEXT_COLOR,
        fieldbackground="#F1F6EE"
    )
    table_style.configure(
        "RushAid.Treeview.Heading",
        font=("Arial", 11, "bold")
    )
    table_style.map(
        "RushAid.Treeview",
        background=[("selected", "#2D42CD")],
        foreground=[("selected", "#FFFFFF")]
    )

   # Using Treeview to display the complete booking history in a table.
    columns = ("id", "customer", "from", "to", "pickup", "status", "driver", "fare")
    history_table = ttk.Treeview(
        table_area,
        columns=columns,
        show="headings",
        selectmode="browse",
        style="RushAid.Treeview"
    )

    headings = {
        "id": ("ID", 45),
        "customer": ("Customer", 125),
        "from": ("From", 165),
        "to": ("To", 165),
        "pickup": ("Pickup", 145),
        "status": ("Status", 105),
        "driver": ("Driver", 120),
        "fare": ("Fare (TT$)", 90)
    }

    # Set up the headings and column widths using the dictionary above.
    for column, (heading_text, width) in headings.items():
        history_table.heading(column, text=heading_text, anchor="center")
        history_table.column(column, width=width, minwidth=50, anchor="center")

    history_table.column("id", anchor="center", minwidth=40)
    history_table.column("fare", anchor="center")
    # Alternate the row colours to make the booking records easier to read.
    history_table.tag_configure("even", background="#F1F6EE")
    history_table.tag_configure("odd", background="#E3ECE0")

    # Connect the vertical and horizontal scrollbars to the history table, not the whole dashboard.
    history_scroll_y = ttk.Scrollbar(
        table_area, orient="vertical", command=history_table.yview
    )
    history_scroll_x = ttk.Scrollbar(
        table_area, orient="horizontal", command=history_table.xview
    )
    history_table.configure(
        yscrollcommand=history_scroll_y.set,
        xscrollcommand=history_scroll_x.set
    )
    history_table.grid(row=0, column=0, sticky="nsew")
    history_scroll_y.grid(row=0, column=1, sticky="ns")
    history_scroll_x.grid(row=1, column=0, sticky="ew")

    history_bookings = []

    # Filter the retrieved bookings by the search text and selected status.
    def filter_history():
        # Clear the existing rows before displaying the filtered results.
        for row in history_table.get_children():
            history_table.delete(row)

        search_text = search_entry.get().strip().lower()
        selected_status = status_menu.get()
        count = 0

        for booking in history_bookings:
            (booking_id, customer_name, pickup, destination,
             pickup_time, arrival, cost, status, driver_name) = booking

            # Skip any booking that does not match the selected status.
            if selected_status != "All Statuses" and status != selected_status:
                continue

            # Search across the booking details without making capitalisation significant.
            search_values = (str(booking_id), customer_name, pickup,
                             destination, pickup_time, display_date(pickup_time),
                             status, driver_name or "", str(cost))
            if search_text not in " ".join(search_values).lower():
                continue

            # Insert a matching booking, displaying Not assigned when there is no driver name.
            history_table.insert(
                "", "end",
                values=(
                    booking_id, customer_name, pickup, destination,
                    display_date(pickup_time), status,
                    driver_name or "Not assigned", f"{cost:.2f}"
                ),
                tags=("even" if count % 2 == 0 else "odd",)
            )
            count += 1

        booking_count.configure(text=f"{count} booking(s)")

    # Retrieve the latest booking history from SQLite and reapply the current filters.
    def refresh_history():
        nonlocal history_bookings
        history_bookings = admin.view_all_bookings() or []
        filter_history()

    # Run the filter whenever the search text or status changes.
    search_entry.bind("<KeyRelease>", lambda event: filter_history())
    status_menu.configure(command=lambda selected: filter_history())

    current_page = "pending"

    # Create the panel for the pending bookings list.
    pending_list_panel = ctk.CTkFrame(pending_content, fg_color="#E3ECE0", corner_radius=12)
    pending_list_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

    pending_count = ctk.CTkLabel(
        pending_list_panel, text="Pending bookings (0)",
        font=("Arial", 17, "bold"), text_color=TEXT_COLOR
    )
    pending_count.pack(anchor="w", padx=12, pady=(12, 8))

    pending_table_area = ctk.CTkFrame(pending_list_panel, fg_color="#F1F6EE")
    pending_table_area.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    pending_table_area.grid_rowconfigure(0, weight=1)
    pending_table_area.grid_columnconfigure(0, weight=1)

    # Previously used CTkScrollableFrame with individual booking cards.
    # Changed to Treeview to reduce the number of widgets and minimise lag.
    pending_table = ttk.Treeview(
        pending_table_area, columns=("id", "pickup", "customer"),
        show="headings", selectmode="browse", style="RushAid.Treeview", height=8
    )
    for column, title, width, anchor in (
        ("id", "ID", 42, "center"),
        ("pickup", "Pickup", 118, "center"),
        ("customer", "Customer", 160, "w")
    ):
        pending_table.heading(column, text=title, anchor="center")
        pending_table.column(column, width=width, minwidth=width, anchor=anchor, stretch=False)
    pending_table.tag_configure("even", background="#F1F6EE")
    pending_table.tag_configure("odd", background="#E3ECE0")
    # Attach the scrollbar to the pending bookings table so only the table scrolls
    pending_scroll = ttk.Scrollbar(pending_table_area, orient="vertical", command=pending_table.yview)
    pending_table.configure(yscrollcommand=pending_scroll.set)
    pending_table.grid(row=0, column=0, sticky="nsew")
    pending_scroll.grid(row=0, column=1, sticky="ns")

    # Create one booking details frame to be reused when the selection changes.
    booking_frame = ctk.CTkFrame(
        pending_content, fg_color="#F1F6EE", corner_radius=12,
        border_width=1, border_color="#68756B"
    )
    booking_frame.grid(row=0, column=1, sticky="nsew")

    # Heading and status for the selected booking.
    title_row = ctk.CTkFrame(booking_frame, fg_color="transparent")
    title_row.pack(fill="x", padx=14, pady=(10, 0))
    booking_title = ctk.CTkLabel(
        title_row, text="Booking Details", height=26, font=("Arial", 19, "bold"), text_color=TEXT_COLOR
    )
    booking_title.pack(side="left")

    status_label = ctk.CTkLabel(
        title_row, text="", width=90, height=26, font=("Arial", 12, "bold"),
        fg_color="#F3E4BC", text_color=TEXT_COLOR, corner_radius=8
    )
    status_label.pack(side="right")

    customer_label = ctk.CTkLabel(
        booking_frame, text="Select a booking from the list.", height=22, font=("Arial", 14, "bold"),
        text_color=TEXT_COLOR, anchor="w", wraplength=520, justify="left"
    )
    customer_label.pack(fill="x", padx=14)

    pickup_label = ctk.CTkLabel(
        booking_frame, text="", height=20, font=("Arial", 13), text_color=TEXT_COLOR,
        anchor="w", justify="left", wraplength=520
    )
    pickup_label.pack(fill="x", padx=14)
    destination_label = ctk.CTkLabel(
        booking_frame, text="", height=20, font=("Arial", 13), text_color=TEXT_COLOR,
        anchor="w", justify="left", wraplength=520
    )
    destination_label.pack(fill="x", padx=14)

    # Group the pickup time, estimated arrival and fare in three columns.
    trip_details = ctk.CTkFrame(booking_frame, fg_color="#E3ECE0", corner_radius=9)
    trip_details.pack(fill="x", padx=14, pady=(6, 4))

    #This loop creates the labels and stores the value labels in a dictionary so they can be updated without creating new widgets.
    detail_values = {}
    for column, label in enumerate(("Pickup", "Estimated Arrival", "Fare")):
        trip_details.grid_columnconfigure(column, weight=1)
        ctk.CTkLabel(
            trip_details, text=label, height=18, font=("Arial", 11), text_color="#526252"
        ).grid(row=0, column=column, sticky="w", padx=9, pady=(4, 0))
        value = ctk.CTkLabel(trip_details, text="-", height=22, font=("Arial", 12, "bold"), text_color=TEXT_COLOR)
        value.grid(row=1, column=column, sticky="w", padx=9, pady=(0, 4))
        detail_values[label] = value

    # Create the label for the selected customer's recorded assistance needs.
    assistance_label = ctk.CTkLabel(
        booking_frame, text="", height=22, font=("Arial", 12), text_color=TEXT_COLOR,
        anchor="w", justify="left", wraplength=520
    )
    assistance_label.pack(fill="x", padx=14, pady=(1, 4))

    assignment_row = ctk.CTkFrame(booking_frame, fg_color="transparent")
    assignment_row.pack(fill="x", padx=14, pady=(0, 7))
    ctk.CTkLabel(
        assignment_row, text="Available drivers (A-Z):", height=20, font=("Arial", 12), text_color=TEXT_COLOR
    ).pack(anchor="w", pady=(0, 3))
    driver_controls = ctk.CTkFrame(assignment_row, fg_color="transparent")
    driver_controls.pack(fill="x")

    # Create the driver dropdown, initially disabled with no driver selected.
    driver_menu = ctk.CTkOptionMenu(
        driver_controls, values=["Select a Driver"], width=230, height=34,
        fg_color="#398FCA", button_color="#3075A0", button_hover_color="#275F85",
        anchor="center", state="disabled"
    )
    driver_menu.pack(side="left", padx=(0, 10))
    driver_menu.set("Select a Driver")
    # Keep Assign Driver disabled until the selected driver passes the checks.
    assign_button = ctk.CTkButton(
        driver_controls, text="Assign Driver", width=138, height=34,
        corner_radius=9, fg_color=BLUE, hover_color="#2033A8", state="disabled"
    )
    assign_button.pack(side="left")

    # Create the panel for the selected driver's vehicle and scheduling information.
    driver_information = ctk.CTkFrame(booking_frame, fg_color="#E3ECE0", corner_radius=9)
    driver_information.pack(fill="x", padx=14, pady=(0, 10))
    driver_heading_row = ctk.CTkFrame(driver_information, fg_color="transparent")
    driver_heading_row.pack(fill="x", padx=10, pady=(5, 0))
    selected_driver_label = ctk.CTkLabel(
        driver_heading_row, text="Driver Information", height=24, font=("Arial", 14, "bold"),
        text_color=TEXT_COLOR, anchor="w"
    )
    selected_driver_label.pack(side="left")
    driver_status_label = ctk.CTkLabel(
        driver_heading_row, text="", width=135, height=24, font=("Arial", 11, "bold"),
        text_color=TEXT_COLOR, corner_radius=7
    )
    driver_status_label.pack(side="right")

    # Use three columns for the vehicle information rather than one long line.
    vehicle_details = ctk.CTkFrame(driver_information, fg_color="transparent")
    vehicle_details.pack(fill="x", padx=10)
    driver_values = {}
    for column, field in enumerate(("Vehicle", "Licence Plate", "Passenger Capacity")):
        vehicle_details.grid_columnconfigure(column, weight=1)
        ctk.CTkLabel(
            vehicle_details, text=field, height=18, font=("Arial", 11), text_color="#526252"
        ).grid(row=0, column=column, sticky="w", padx=(0, 6))
        value = ctk.CTkLabel(vehicle_details, text="-", height=20, font=("Arial", 12, "bold"), text_color=TEXT_COLOR)
        value.grid(row=1, column=column, sticky="w", padx=(0, 6))
        driver_values[field] = value

    next_booking_label = ctk.CTkLabel(
        driver_information, text="", height=22, font=("Arial", 12), text_color=TEXT_COLOR,
        anchor="w", justify="left", wraplength=500
    )
    next_booking_label.pack(fill="x", padx=10, pady=(2, 0))
    schedule_label = ctk.CTkLabel(
        driver_information, text="Select a driver to check availability.", height=24,
        font=("Arial", 12), text_color="#526252", corner_radius=7,
        anchor="w", justify="left", wraplength=500
    )
    schedule_label.pack(fill="x", padx=10, pady=(2, 7))

    # Keep the booking records and driver IDs in dictionaries to identify the selected records.
    pending_bookings = {}
    driver_choices = {}
    selected_booking_id = None

    # Clear the driver selection, details and assignment button whenever the selected booking changes.
    def reset_driver_information(prompt):
        driver_menu.set("Select a Driver")
        assign_button.configure(state="disabled")
        selected_driver_label.configure(text="Driver Information")
        driver_status_label.configure(text="", fg_color="transparent")
        for value in driver_values.values():
            value.configure(text="-")
        next_booking_label.configure(text="")
        schedule_label.configure(text=prompt, fg_color="transparent", text_color="#526252")

    # This function updates the existing booking details panel based on the selected booking.
    # This was done to reduce lag brought on by updating existing widgets instead of creating new ones.
    def show_booking_information(event=None):
        nonlocal selected_booking_id
        selection = pending_table.selection()
        booking_id = int(selection[0]) if selection else None
        # This just avoids updating the booking info if the same booking is selected again.
        if booking_id == selected_booking_id and booking_id is not None:
            return
        selected_booking_id = booking_id
        booking = pending_bookings.get(booking_id)

        # Clear the booking details and disable driver selection if there is no pending booking selected.
        if booking is None:
            booking_title.configure(text="Booking Details")
            status_label.configure(text="", fg_color="transparent")
            customer_label.configure(text="There are no pending bookings at the moment.")
            pickup_label.configure(text="")
            destination_label.configure(text="")
            assistance_label.configure(text="")
            for value in detail_values.values():
                value.configure(text="-")
            driver_menu.configure(state="disabled")
            reset_driver_information("Select a pending booking to assign a driver.")
            return
        # Using tuple unpacking to assign the booking details to individual variables
        _, customer_name, pickup, destination, pickup_time, arrival, cost, status = booking
        booking_title.configure(text="Booking #" + str(booking_id))
        status_label.configure(text=status, fg_color="#F3E4BC")
        customer_label.configure(text=customer_name)
        pickup_label.configure(text="From: " + pickup)
        destination_label.configure(text="To: " + destination)
        detail_values["Pickup"].configure(text=display_date(pickup_time))
        detail_values["Estimated Arrival"].configure(text=display_date(arrival))
        detail_values["Fare"].configure(text="TT$" + f"{cost:.2f}")
        # Display's the customer's assistance needs so the admin can consider them when assigning a driver.
        assistance_needs = admin.get_booking_assistance_needs(booking_id)
        assistance_label.configure(text="Customer assistance: " + (", ".join(assistance_needs) if assistance_needs else "None recorded"))
        # Clear the previous driver selection and availability information as it may not apply to the newly selected booking.
        driver_menu.configure(state="normal" if driver_choices else "disabled")
        reset_driver_information("Select a driver to view their vehicle and upcoming bookings." if driver_choices else "No drivers are currently available.")

    # Retrieve the selected driver's details and scheduling checks from the Administrator model.
    def show_driver_information(selected_name):
        assign_button.configure(state="disabled")
        if selected_booking_id is None or selected_name not in driver_choices:
            reset_driver_information("Select a driver to check availability.")
            return

        details = admin.get_driver_assignment_details(driver_choices[selected_name], selected_booking_id)
        if details is None:
            reset_driver_information("Driver or booking information could not be found. Refresh bookings.")
            return

        selected_driver_label.configure(text="Driver Information")
        driver_values["Vehicle"].configure(text=details["vehicle"])
        driver_values["Licence Plate"].configure(text=details["plate"])
        capacity = details["capacity"]
        driver_values["Passenger Capacity"].configure(text=str(capacity) + " seats" if capacity is not None else "Not recorded")
        if details["next_booking"]:
            next_time, next_pickup = details["next_booking"]
            next_text = "Next scheduled pickup: " + display_date(next_time) + " at " + next_pickup
        else:
            next_text = "Next scheduled pickup: None recorded"
        next_booking_label.configure(text=next_text)

        # The assignment button is only enabled when the model returns no warning.
        if details["warning"]:
            driver_status_label.configure(text="Check availability", fg_color="#F0D7D7")
            schedule_label.configure(text=details["warning"], fg_color="#F0D7D7", text_color="#9C2538")
        else:
            driver_status_label.configure(text="Available", fg_color="#D4E8D2")
            # If the scheduling gap changes in administrator.py, update the text below to match.
            schedule_label.configure(
                text="No scheduling conflict found (15-minute gap included).",
                fg_color="#D4E8D2", text_color=TEXT_COLOR
            )
            assign_button.configure(state="normal")

    # Ask the administrator to confirm before saving the driver assignment.
    def assign_selected_driver():
        selection = driver_menu.get()
        booking_id = selected_booking_id
        if booking_id is None or selection not in driver_choices:
            messagebox.showwarning("Select a Driver", "Please choose a booking and a driver before assigning.")
            return
        driver_id = driver_choices[selection]
        confirm = messagebox.askyesno(
            "Assign Driver", "Assign " + selection + " to Booking #" + str(booking_id) + "?"
        )
        if not confirm:
            return

        # Run the assignment checks again in the model before saving the driver ID and booking status.
        assigned = admin.assign_driver(booking_id, driver_id)
        if assigned:
            messagebox.showinfo("Driver Assigned", "The driver has been assigned successfully.")
        else:
            messagebox.showerror(
                "Assignment Failed", "The driver could not be assigned.\n"
                "Check the driver's sector, availability and existing bookings."
            )
        refresh_bookings()

    # Refresh the pending list and driver choices from the database.
    def refresh_bookings():
        nonlocal pending_bookings, driver_choices, selected_booking_id
        previous_booking = selected_booking_id
        selected_booking_id = None
        # Sort by pickup time first and booking ID second.
        bookings = sorted(admin.view_pending_bookings() or [], key=lambda booking: (booking[4], booking[0]))
        pending_bookings = {booking[0]: booking for booking in bookings}

        # Include only available drivers in the dropdown and sort their names alphabetically.
        available_drivers = []
        if bookings:
            drivers = admin.view_driver_availability() or []
            for driver in sorted(drivers, key=lambda item: item[1].lower()):
                if driver[2].strip().lower() == "available":
                    available_drivers.append(driver)

        # Store the driver names and their corresponding IDs in a dictionary.
        # If two or more drivers have the same name, display their IDs to avoid confusion during driver selection.
        driver_choices = {}
        for driver in available_drivers:
            name = driver[1]
            repeated_name = sum(1 for item in available_drivers if item[1] == name) > 1
            label = name + " (Driver " + str(driver[0]) + ")" if repeated_name else name
            driver_choices[label] = driver[0]
        driver_menu.configure(values=["Select a Driver"] + list(driver_choices))

        # Replace the table rows without rebuilding the booking details panel.
        for row in pending_table.get_children():
            pending_table.delete(row)
        for index, booking in enumerate(bookings):
            booking_id, customer_name, _, _, pickup_time, _, _, _ = booking
            try:
                short_pickup = datetime.fromisoformat(pickup_time).strftime("%d %b, %H:%M")
            except (TypeError, ValueError):
                short_pickup = str(pickup_time)
            pending_table.insert(
                "", "end", iid=str(booking_id), values=(booking_id, short_pickup, customer_name),
                tags=("even" if index % 2 == 0 else "odd",)
            )
        pending_count.configure(text=f"Pending bookings ({len(bookings)})")
        # Restore the previous selection if it is still pending, otherwise select the first booking.
        if bookings:
            booking_id = previous_booking if previous_booking in pending_bookings else bookings[0][0]
            pending_table.selection_set(str(booking_id))
            pending_table.focus(str(booking_id))
            pending_table.see(str(booking_id))
        show_booking_information()

    # Connect the table selection, driver selection and assignment button to their functions.
    pending_table.bind("<<TreeviewSelect>>", show_booking_information)
    driver_menu.configure(command=show_driver_information)
    assign_button.configure(command=assign_selected_driver)

    # Show the selected page and reload its records while hiding the other page.
    def show_page(page):
        nonlocal current_page
        current_page = page

        if page == "pending":
            heading.configure(text="Pending Bookings")
            description.configure(
                text="Earliest pickup first  |  Select an available driver to assign a trip."
            )
            pending_button.configure(fg_color=BLUE, text_color="#FFFFFF", hover_color="#2033A8")
            all_button.configure(fg_color="#CFE0C9", text_color=TEXT_COLOR, hover_color="#BED5B7")

            all_bookings_card.pack_forget()
            bookings_card.pack(fill="both", expand=True, padx=35, pady=(16, 20))
            refresh_bookings()
        else:
            heading.configure(text="All Bookings")
            description.configure(
                text="Newest pickup first  |  Search bookings or filter by status."
            )
            pending_button.configure(fg_color="#CFE0C9", text_color=TEXT_COLOR, hover_color="#BED5B7")
            all_button.configure(fg_color=BLUE, text_color="#FFFFFF", hover_color="#2033A8")

            bookings_card.pack_forget()
            all_bookings_card.pack(fill="both", expand=True, padx=35, pady=(16, 20))
            refresh_history()

    pending_button.configure(command=lambda: show_page("pending"))
    all_button.configure(command=lambda: show_page("all"))
    # Refresh the currently visible page as changes in the database are not pushed automatically.
    refresh_button.configure(
        command=lambda: refresh_bookings() if current_page == "pending" else refresh_history()
    )

    refresh_bookings()
    return dashboard
