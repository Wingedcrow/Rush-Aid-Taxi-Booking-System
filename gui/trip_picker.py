import calendar
from datetime import date
import customtkinter as ctk

# Colours used by the in-window date and time pickers.
BLUE = "#2D42CD"
BLUE_HOVER = "#2033A8"
LIGHT = "#F1F6EE"
BORDER = "#CAD8C6"
TEXT = "#24292F"


# Create the picker as a frame inside the dashboard rather than a separate window.
def create_picker(parent, title, description):
    panel = ctk.CTkFrame(
        parent, fg_color=LIGHT, corner_radius=16,
        border_width=2, border_color="#89988B"
    )
    ctk.CTkLabel(
        panel, text=title, font=("Arial", 23, "bold"), text_color=TEXT
    ).pack(padx=26, pady=(20, 2))
    ctk.CTkLabel(
        panel, text=description, font=("Arial", 13), text_color="#526252"
    ).pack(padx=26, pady=(0, 16))
    return panel

# This function determines where to position the picker within the dashboard
def show_picker(parent, panel, field):
    parent.update_idletasks()
    width = parent.winfo_width()
    height = parent.winfo_height()
    panel_width = panel.winfo_reqwidth()
    panel_height = panel.winfo_reqheight()
    field_x = field.winfo_rootx() - parent.winfo_rootx()
    field_y = field.winfo_rooty() - parent.winfo_rooty()
    gap = 8
    x = min(max(field_x, gap), max(gap, width - panel_width - gap))
    y = field_y + field.winfo_height() + gap
    if y + panel_height + gap > height:
        y = field_y - panel_height - gap
    y = min(max(y, gap), max(gap, height - panel_height - gap))
    panel.place(relx=x / width, rely=y / height, anchor="nw")
    panel.lift()
    panel.update_idletasks()
    panel.bind("<Escape>", lambda event: panel.destroy())
    # Keep interactions within the picker until it is confirmed or closed.
    panel.grab_set()
    panel.focus_set()

# Reuse the same button styling for the picker controls.
def picker_button(parent, text, command, width=120):
    return ctk.CTkButton(
        parent, text=text, command=command, width=width, height=34,
        corner_radius=8, fg_color=LIGHT, hover_color="#D2E3CC",
        text_color=TEXT, border_width=1, border_color=BORDER
    )

# Cancel closes the picker without saving the selection; confirmation sends the chosen value back.
def picker_actions(panel, button_text, confirm):
    actions = ctk.CTkFrame(panel, fg_color="transparent")
    actions.pack(fill="x", padx=24, pady=(14, 20))
    picker_button(actions, "Cancel", panel.destroy).pack(side="left")
    ctk.CTkButton(
        actions, text=button_text, width=140, height=38, corner_radius=8,
        fg_color=BLUE, hover_color=BLUE_HOVER, command=confirm
    ).pack(side="right")

# Create the calendar starting from the selected date, or today if that date has passed.
def choose_pickup_date(parent, current_date, on_select, field):
    today = date.today()
    selected_date = max(current_date, today)
    year = selected_date.year
    month = selected_date.month
    panel = create_picker(
        parent, "Choose Pickup Date", "Select a day on the calendar."
    )

    navigation = ctk.CTkFrame(panel, fg_color="transparent")
    navigation.pack(fill="x", padx=24)
    previous_button = picker_button(navigation, "Previous month", lambda: change_month(-1))
    previous_button.pack(side="left")
    month_label = ctk.CTkLabel(
        navigation, text="", width=150, font=("Arial", 16, "bold"), text_color=TEXT
    )
    month_label.pack(side="left", fill="x", expand=True, padx=8)
    next_button = picker_button(navigation, "Next month", lambda: change_month(1))
    next_button.pack(side="right")

    calendar_frame = ctk.CTkFrame(panel, fg_color="transparent")
    calendar_frame.pack(padx=24, pady=(12, 0))
    # Use Monday to Sunday as the calendar column headings.
    for column, name in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
        ctk.CTkLabel(
            calendar_frame, text=name, font=("Arial", 12, "bold"), text_color="#526252"
        ).grid(row=0, column=column, pady=(0, 4))

    # Create six rows of seven day buttons once and update them when the month changes.
    day_buttons = []
    for row in range(6):
        for column in range(7):
            button = picker_button(calendar_frame, "", lambda: None, width=50)
            button.grid(row=row + 1, column=column, padx=3, pady=3)
            day_buttons.append(button)

    selected_label = ctk.CTkLabel(
        panel, text="", font=("Arial", 14, "bold"), text_color=BLUE
    )
    selected_label.pack(pady=(10, 0))

    # This funciotn updates the selected date and highlights it on the calendar.
    def select_day(day):
        nonlocal selected_date
        selected_date = date(year, month, day)
        render_calendar()

    # Display the current month and prevent navigation to months in the past.
    def render_calendar():
        month_label.configure(text=calendar.month_name[month] + " " + str(year))
        previous_button.configure(
            state="normal" if (year, month) > (today.year, today.month) else "disabled"
        )
        next_button.configure(state="disabled" if (year, month) == (9999, 12) else "normal")
        # Combine the weeks of the selected month inot one list, using zeros for the unsused calendar spaces.
        weeks = calendar.Calendar(firstweekday=0).monthdayscalendar(year, month)
        days = [day for week in weeks for day in week]
        days += [0] * (42 - len(days))
        # Reuse the existing buttons, leaving empty slots blank and disabling dates in the past.
        for button, day in zip(day_buttons, days):
            if day == 0:
                button.configure(text="", state="disabled", fg_color=LIGHT, border_width=0)
                continue
            # Highlight the selected day while keeping earlier dates disabled.
            day_date = date(year, month, day)
            is_selected = day_date == selected_date
            button.configure(
                text=str(day), state="disabled" if day_date < today else "normal",
                fg_color=BLUE if is_selected else LIGHT,
                hover_color=BLUE_HOVER if is_selected else "#D2E3CC",
                text_color="#FFFFFF" if is_selected else TEXT,
                border_width=1, command=lambda value=day: select_day(value)
            )
        selected_label.configure(text=selected_date.strftime("Selected: %a, %d %b %Y"))

    def change_month(direction):
        nonlocal year, month
        # Use integer division and remainder to calculate the month and year when navigating the calendar.
        new_year = year + (month - 1 + direction) // 12
        new_month = (month - 1 + direction) % 12 + 1
        if (new_year, new_month) < (today.year, today.month) or new_year > 9999:
            return
        year, month = new_year, new_month
        render_calendar()

    # Send the selected date back to the booking form only after confirmation.
    def confirm_date():
        on_select(selected_date)
        panel.destroy()

    picker_actions(panel, "Use this date", confirm_date)
    render_calendar()
    show_picker(parent, panel, field)


# Create the 24-hour time picker from the time already selected on the form.
def choose_pickup_time(parent, current_time, on_select, field):
    selected_hour = int(current_time[:2])
    selected_minute = int(current_time[3:])
    panel = create_picker(
        parent, "Choose Pickup Time", "Select an hour and minute (24-hour time)."
    )
    selected_label = ctk.CTkLabel(
        panel, text="", font=("Arial", 28, "bold"), text_color=BLUE
    )
    selected_label.pack(pady=(0, 10))

    hour_buttons = {}
    minute_buttons = {}

    # Display the selected time and highlight its hour and minute buttons.
    def update_time():
        selected_label.configure(text=f"{selected_hour:02d}:{selected_minute:02d}")
        for value, button in hour_buttons.items():
            highlight_button(button, value == selected_hour)
        for value, button in minute_buttons.items():
            highlight_button(button, value == selected_minute)

    def highlight_button(button, selected):
        button.configure(
            fg_color=BLUE if selected else LIGHT,
            hover_color=BLUE_HOVER if selected else "#D2E3CC",
            text_color="#FFFFFF" if selected else TEXT
        )

    # Update the selected hour or minute without changing the booking form yet.
    def select_hour(value):
        nonlocal selected_hour
        selected_hour = value
        update_time()

    def select_minute(value):
        nonlocal selected_minute
        selected_minute = value
        update_time()

    # Display hours and minutes in button grids rather than long dropdown menus.
    # Customise: range(0, 60, 5) controls the five-minute interval. Review the grid size if adding more options.
    for title, values, buttons, command in (
        ("Hour", range(24), hour_buttons, select_hour),
        ("Minute", range(0, 60, 5), minute_buttons, select_minute)
    ):
        ctk.CTkLabel(
            panel, text=title, font=("Arial", 14, "bold"), text_color=TEXT
        ).pack(anchor="w", padx=24, pady=(4, 3))
        choices = ctk.CTkFrame(panel, fg_color="transparent")
        choices.pack(padx=24, pady=(0, 6))
        for index, value in enumerate(values):
            button = picker_button(
                choices, f"{value:02d}", lambda number=value, select=command: select(number), width=60
            )
            # Use division and remainder to arrange the choices in rows of six buttons.
            button.grid(row=index // 6, column=index % 6, padx=4, pady=3)
            buttons[value] = button

    # Return the confirmed time in HH:MM format and close the picker.
    def confirm_time():
        on_select(f"{selected_hour:02d}:{selected_minute:02d}")
        panel.destroy()

    picker_actions(panel, "Use this time", confirm_time)
    update_time()
    show_picker(parent, panel, field)
