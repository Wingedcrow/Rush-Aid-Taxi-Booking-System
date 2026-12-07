import customtkinter as ctk
from PIL import Image
from pathlib import Path
from datetime import date
from tkinter import messagebox, ttk
from models.customer import register_customer, is_valid_phone, is_valid_email
from models.user import authenticate_user
from gui.customer_dashboard import create_customer_dashboard
from gui.admin_dashboard import create_admin_dashboard
from gui.driver_dashboard import create_driver_dashboard


ctk.set_appearance_mode("light")

# Colours used for the login and registration screens.
BACKGROUND_COLOR = "#EEF4EA"
NAV_COLOR = "#DEE9D9"
CARD_COLOR = "#E8EFE5"
FIELD_COLOR = "#F1F6EE"
BORDER_COLOR = "#89988B"
TEXT_COLOR = "#24292F"
BLUE = "#2D42CD"
FORM_COLOR = "#F1ECE6"
ASSISTANCE_COLOR = "#E7E1D9"
FORM_BUTTON_COLOR = "#5065A4"

# Create the main application window; login, registration and the dashboards share this window.
app = ctk.CTk()
app.title("Rush Aid")
# Customise: the layout was built for 1100 by 720 pixels. All screens are built around this size, so changing it will cause layout issues.
app.geometry("1100x720")
app.resizable(False, False)

app.grid_columnconfigure(0, weight=1)
app.grid_columnconfigure(1, weight=1)
app.grid_rowconfigure(0, weight=1)

# Left panel for the Rush Aid branding.
left_panel = ctk.CTkFrame(app, fg_color=BLUE, corner_radius=0)
left_panel.grid(row=0, column=0, sticky="nsew")

# Right panel for the login form.
right_panel = ctk.CTkFrame(app, fg_color=BACKGROUND_COLOR, corner_radius=0)
right_panel.grid(row=0, column=1, sticky="nsew")

# Create the login card containing the username and password fields.
login_card = ctk.CTkFrame(
    right_panel,
    width=440,
    height=560,
    fg_color=CARD_COLOR,
    corner_radius=16,
    border_width=1,
    border_color=BORDER_COLOR
)
login_card.place(relx=0.5, rely=0.5, anchor="center")
login_card.pack_propagate(False)

app_name = ctk.CTkLabel(
    left_panel,
    text="Rush Aid",
    font=("Arial", 38, "bold"),
    text_color="#FFFFFF"
)
app_name.place(relx=0.5, rely=0.42, anchor="center")

slogan = ctk.CTkLabel(
    left_panel,
    text="A reliable ride, a caring hand.",
    font=("Arial", 16),
    text_color="#A5E592"
)
slogan.place(relx=0.5, rely=0.53, anchor="center")

service_area = ctk.CTkLabel(
    left_panel,
    text="Medical trips around Port of Spain",
    font=("Arial", 14),
    text_color="#E3EDE2"
)
service_area.place(relx=0.5, rely=0.61, anchor="center")

welcome = ctk.CTkLabel(
    login_card,
    text="Welcome Back",
    font=("Arial", 28, "bold"),
    text_color="#24292F"
)
welcome.place(relx=0.5, rely=0.19, anchor="center")

# Create the entry fields for the username and password.
username_entry = ctk.CTkEntry(
    login_card,
    width=310,
    height=44,
    corner_radius=10,
    placeholder_text="Username",
    fg_color=FIELD_COLOR,
    border_color=BORDER_COLOR,
    text_color=TEXT_COLOR
)
username_entry.place(relx=0.5, rely=0.35, anchor="center")

# Mask the password with asterisks by default.
password_entry = ctk.CTkEntry(
    login_card,
    width=310,
    height=44,
    corner_radius=10,
    placeholder_text="Password",
    show="*",
    fg_color=FIELD_COLOR,
    border_color=BORDER_COLOR,
    text_color=TEXT_COLOR
)
password_entry.place(relx=0.5, rely=0.48, anchor="center")

# Show the password only when the user ticks Show Password.
def toggle_password():
    if show_password.get() == 1:
        password_entry.configure(show="")
    else:
        password_entry.configure(show="*")

show_password = ctk.CTkCheckBox(
    login_card,
    text="Show Password",
    text_color="#24292F",
    fg_color="#2D42CD",
    checkbox_width=18,
    checkbox_height=18,
    command=toggle_password
)
show_password.place(relx=0.5, rely=0.59, anchor="center")

# Log In button; the login function is connected after it is defined.
login_button = ctk.CTkButton(
    login_card,
    text="Log In",
    width=310,
    height=44,
    corner_radius=10,
    fg_color="#2D42CD",
    hover_color="#2033A8"
)

login_button.place(relx=0.5, rely=0.73, anchor="center")

# Create the account registration section below the login field
# The button is later connected to the funciton that displays the account type selection screen.
account_frame = ctk.CTkFrame(
    login_card,
    fg_color="transparent"
)
account_frame.place(relx=0.5, rely=0.87, anchor="center")

new_account_label = ctk.CTkLabel(
    account_frame,
    text="New to Rush Aid?",
    font=("Arial", 13),
    text_color="#24292F"
)
new_account_label.pack(side="left")

create_account_button = ctk.CTkButton(
    account_frame,
    text="Create an account now",
    font=("Arial", 13),
    text_color="#2D42CD",
    fg_color="transparent",
    hover_color=NAV_COLOR,
    width=0,
    height=28
)
create_account_button.pack(side="left", padx=(5, 0))

# Registration role selection screen.
role_screen = ctk.CTkFrame(
    app,
    fg_color=BACKGROUND_COLOR,
    corner_radius=0
)

role_heading = ctk.CTkLabel(
    role_screen,
    text="You are a...",
    font=("Arial", 32, "bold"),
    text_color="#24292F"
)
role_heading.place(relx=0.5, rely=0.16, anchor="center")

role_description = ctk.CTkLabel(
    role_screen,
    text="Choose the type of account you would like to create.",
    font=("Arial", 15),
    text_color="#526252"
)
role_description.place(relx=0.5, rely=0.24, anchor="center")

# Find the registration images relative to this source file so the project can be moved.
images_folder = Path(__file__).resolve().parent.parent / "assets" / "images"

# Load the customer and taxi icons for the registration choices.
customer_image = ctk.CTkImage(
    light_image=Image.open(images_folder / "customer_icon_registration.png"),
    size=(140, 140)
)
taxi_image = ctk.CTkImage(
    light_image=Image.open(images_folder / "driver_taxi_registration.png"),
    size=(155, 155)
)

customer_button = ctk.CTkButton(
    role_screen,
    text="Customer",
    image=customer_image,
    compound="top",
    width=235,
    height=245,
    corner_radius=18,
    font=("Arial", 27, "bold"),
    fg_color=CARD_COLOR,
    text_color="#2D42CD",
    hover_color=NAV_COLOR,
    border_width=2,
    border_color=BORDER_COLOR
)
customer_button.place(relx=0.35, rely=0.54, anchor="center")

# Driver registration option; currently only displays a work-in-progress message.
driver_button = ctk.CTkButton(
    role_screen,
    text="Driver",
    image=taxi_image,
    compound="top",
    width=235,
    height=245,
    corner_radius=18,
    font=("Arial", 27, "bold"),
    fg_color=CARD_COLOR,
    text_color="#2D42CD",
    hover_color=NAV_COLOR,
    border_width=2,
    border_color=BORDER_COLOR
)
driver_button.place(relx=0.65, rely=0.54, anchor="center")

driver_note = ctk.CTkLabel(
    role_screen,
    text="⚠ Driver registration is not available yet.",
    font=("Arial", 13, "bold"),
    text_color="#B12E41"
)
driver_note.place(relx=0.65, rely=0.76, anchor="center")

back_button = ctk.CTkButton(
    role_screen,
    text="Back to Login",
    width=130,
    height=35,
    corner_radius=10,
    fg_color="#2D42CD",
    hover_color="#2033A8"
)
back_button.place(relx=0.5, rely=0.92, anchor="center")

# Hide the login panels and show the account type selection screen.
# grid_remove() allows the login panels to be restored without creating them again. 
def show_role_screen():
    left_panel.grid_remove()
    right_panel.grid_remove()

    role_screen.grid(row=0, column=0, columnspan=2, sticky="nsew")

# Return to the existing login panels.
def show_login_screen():
    role_screen.grid_remove()

    left_panel.grid()
    right_panel.grid()

# Connect the account creation and back buttons to their navigation functions.
create_account_button.configure(command=show_role_screen)
back_button.configure(command=show_login_screen)

# Change the appearance of the role buttons when the mouse enters or leaves them.
def hover_customer(event):
    customer_button.configure(fg_color="#DAE5D5", text_color=BLUE)

def leave_customer(event):
    customer_button.configure(fg_color=CARD_COLOR, text_color=BLUE)

def hover_driver(event):
    driver_button.configure(fg_color="#DAE5D5", text_color=BLUE)

def leave_driver(event):
    driver_button.configure(fg_color=CARD_COLOR, text_color=BLUE)

# Bind the mouse events to the hover functions.
customer_button.bind("<Enter>", hover_customer)
customer_button.bind("<Leave>", leave_customer)

driver_button.bind("<Enter>", hover_driver)
driver_button.bind("<Leave>", leave_driver)

# Driver registration was considered by not completed.
# Clicking the driver button currently displays a work-in-progress message.
def driver_registration():
    messagebox.showinfo(
        "Work in Progress",
        "Driver registration is not available yet."
    )
driver_button.configure(command=driver_registration)

# Customer registration screen.
customer_screen = ctk.CTkFrame(
    app,
    fg_color=BACKGROUND_COLOR,
    corner_radius=0
)

# Keep the registration form on one page using a fixed layout.
customer_form = ctk.CTkFrame(
    customer_screen,
    fg_color=FORM_COLOR,
    corner_radius=16,
    border_width=1,
    border_color=BORDER_COLOR
)

customer_form.place(
    relx=0.5,
    rely=0.44,
    relwidth=0.86,
    relheight=0.78,
    anchor="center"
)

# Use two columns for the registration fields.
customer_form.grid_columnconfigure(0, weight=1)
customer_form.grid_columnconfigure(1, weight=1)

# Heading for the customer registration form.
registration_banner = ctk.CTkFrame(
    customer_form,
    fg_color=NAV_COLOR,
    corner_radius=10,
    border_width=1,
    border_color=BORDER_COLOR
)
registration_banner.grid(
    row=0, column=0, columnspan=2,
    sticky="ew", padx=20, pady=(12, 9)
)

registration_heading = ctk.CTkLabel(
    registration_banner,
    text="Create your account",
    font=("Arial", 26, "bold"),
    text_color="#24292F"
)
registration_heading.pack(pady=(10, 2))

registration_description = ctk.CTkLabel(
    registration_banner,
    text="Enter your details to register as a Rush Aid customer.",
    font=("Arial", 13),
    text_color="#526252"
)
registration_description.pack(pady=(0, 11))

# This function create the lavels and entry fields for the registration form.
# The password fields are masked by default and can be revealed by ticking the checkbox. 
def add_registration_field(label_text, placeholder, row, column, password=False):
    field_frame = ctk.CTkFrame(
        customer_form,
        fg_color="transparent"
    )
    field_frame.grid(row=row, column=column, sticky="ew", padx=20, pady=4)

    label = ctk.CTkLabel(
        field_frame,
        text=label_text,
        text_color=TEXT_COLOR
    )
    label.pack(anchor="w")

    entry = ctk.CTkEntry(
        field_frame,
        placeholder_text=placeholder,
        height=38,
        corner_radius=10,
        fg_color=FIELD_COLOR,
        border_color=BORDER_COLOR,
        text_color=TEXT_COLOR
    )
    entry.pack(fill="x")

    if password:
        entry.configure(show="*")

    return entry

# Create the name, username, email and phone number fields.
reg_name = add_registration_field("Full Name", "Enter your full name", 2, 0)
reg_username = add_registration_field("Username", "Choose a username", 2, 1)

reg_email = add_registration_field("Email Address", "Enter your email", 3, 0)
reg_phone = add_registration_field("Phone Number", "Enter your phone number", 3, 1)

# Prepare the date of birth selection area.
dob_frame = ctk.CTkFrame(customer_form, fg_color="transparent")
dob_frame.grid(row=4, column=0, sticky="ew", padx=20, pady=4)

dob_label = ctk.CTkLabel(
    dob_frame,
    text="Date of Birth",
    text_color=TEXT_COLOR
)
dob_label.pack(anchor="w")

dob_selections = ctk.CTkFrame(dob_frame, fg_color="transparent")
dob_selections.pack(fill="x")

months = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

# Configure the appearance of the date of birth dropdowns.
dob_style = ttk.Style()
dob_style.configure(
    "RushAidDOB.TCombobox",
    fieldbackground=FIELD_COLOR,
    background=NAV_COLOR,
    foreground=TEXT_COLOR,
    arrowcolor=TEXT_COLOR,
    padding=7
)
dob_style.map(
    "RushAidDOB.TCombobox",
    fieldbackground=[("readonly", FIELD_COLOR)],
    foreground=[("readonly", TEXT_COLOR)]
)

# Create the day, month and year dropdowns for the date of birth selection.
# The dropdown height is limited to 7 rows to prevent the menus from opening tall.
dob_day = ttk.Combobox(
    dob_selections,
    values=["Day"] + [f"{day:02d}" for day in range(1, 32)],
    state="readonly",
    height=7,
    width=7,
    font=("Arial", 13),
    style="RushAidDOB.TCombobox"
)
dob_day.pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)
dob_day.set("Day")

dob_month = ttk.Combobox(
    dob_selections,
    values=["Month"] + months,
    state="readonly",
    height=7,
    width=13,
    font=("Arial", 13),
    style="RushAidDOB.TCombobox"
)
dob_month.pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)
dob_month.set("Month")

# The year dropdown is populated with years from the current year down to 1900.
# To change the earliest year available, replace 1899 value within the range.
dob_year = ttk.Combobox(
    dob_selections,
    values=["Year"] + [str(year) for year in range(date.today().year, 1899, -1)],
    state="readonly",
    height=7,
    width=9,
    font=("Arial", 13),
    style="RushAidDOB.TCombobox"
)
dob_year.pack(side="left", fill="x", expand=True, ipady=3)
dob_year.set("Year")

# The home address is optional.
reg_address = add_registration_field("Home Address (Optional)", "Enter your address", 4, 1)

# Create the password and confirm password fields using the registration field function
reg_password = add_registration_field("Password", "Create a password", 5, 0, True)
reg_confirm = add_registration_field("Confirm Password", "Confirm your password", 5, 1, True)

# Use the same checkbox to show or hide both registration passwords.
def toggle_registration_password():
    if registration_show_password.get() == 1:
        reg_password.configure(show="")
        reg_confirm.configure(show="")
    else:
        reg_password.configure(show="*")
        reg_confirm.configure(show="*")

registration_show_password = ctk.CTkCheckBox(
    customer_form,
    text="Show Passwords",
    text_color=TEXT_COLOR,
    fg_color=BLUE,
    checkbox_width=18,
    checkbox_height=18,
    command=toggle_registration_password
)
registration_show_password.grid(
    row=6, column=1, sticky="w", padx=20, pady=(0, 2)
)

# Allows customers to indicate their assistance needs during registration.
# This information is made available to administrators and drivers but is not currently implemented to determine a drivers suitability.
assistance_frame = ctk.CTkFrame(
    customer_form,
    fg_color=ASSISTANCE_COLOR,
    corner_radius=10,
    border_width=1,
    border_color=BORDER_COLOR
)
assistance_frame.grid(row=7, column=0, columnspan=2, sticky="ew", padx=20, pady=(4, 12))

assistance_heading = ctk.CTkLabel(
    assistance_frame,
    text="Accessibility & Assistance Needs (Optional)",
    font=("Arial", 14, "bold"),
    text_color=TEXT_COLOR
)
assistance_heading.grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(8, 3))

mobility_check = ctk.CTkCheckBox(
    assistance_frame,
    text="Mobility Assistance",
    fg_color=BLUE
)
mobility_check.grid(row=1, column=0, sticky="w", padx=(16, 22), pady=(4, 10))

visual_check = ctk.CTkCheckBox(
    assistance_frame,
    text="Visual Assistance",
    fg_color=BLUE
)
visual_check.grid(row=1, column=1, sticky="w", padx=20, pady=(4, 10))

# Return to the account type selection screen.
def back_to_roles():
    customer_screen.grid_remove()
    role_screen.grid()

back_registration = ctk.CTkButton(
    customer_screen,
    text="Back",
    width=110,
    height=35,
    corner_radius=10,
    fg_color=NAV_COLOR,
    text_color=TEXT_COLOR,
    hover_color="#C9DAC4",
    border_width=1,
    border_color=BORDER_COLOR,
    command=back_to_roles
)
back_registration.place(relx=0.07, rely=0.92, anchor="w")

# Open the customer registration screen.
def show_customer_registration():
    role_screen.grid_remove()
    customer_screen.grid(row=0, column=0, columnspan=2, sticky="nsew")

customer_button.configure(command=show_customer_registration)

# Collect and validate the registration form before creating a customer account.
def submit_customer_registration():

    # Reject mismatched passwords before sending the form to the model.
    if reg_password.get() != reg_confirm.get():
        messagebox.showerror(
            "Password Error",
            "The passwords do not match."
        )
        return

    # Use the validation functions from models/customer.py to check the customer's phone number and email address.
    if not is_valid_phone(reg_phone.get()):
        messagebox.showerror(
            "Invalid Phone Number",
            "Please enter a phone number with 7, 10 or 11 digits."
        )
        return

    if not is_valid_email(reg_email.get()):
        messagebox.showerror(
            "Invalid Email Address",
            "Please enter a valid email address."
        )
        return

    # Require a day, month and year rather than the placeholder values.
    if dob_day.get() == "Day" or dob_month.get() == "Month" or dob_year.get() == "Year":
        messagebox.showerror(
            "Date of Birth",
            "Please select your day, month and year of birth."
        )
        return

    # Create a date object to reject impossible dates, including 31 February.
    try:
        birth_date = date(
            int(dob_year.get()),
            months.index(dob_month.get()) + 1,
            int(dob_day.get())
        )
    except ValueError:
        messagebox.showerror(
            "Invalid Date",
            "Please select a valid date of birth."
        )
        return

    # Reject a date of birth in the future.
    if birth_date > date.today():
        messagebox.showerror(
            "Invalid Date",
            "Your date of birth cannot be in the future."
        )
        return

    # Collect the selected assistance needs in a list for the customer record.
    assistance_needs = []

    if mobility_check.get() == 1:
        assistance_needs.append("Mobility Assistance")

    if visual_check.get() == 1:
        assistance_needs.append("Visual Assistance")

    # Pass the form to register_customer(), which checks for duplicates and saves the related records.
    customer_id = register_customer(
        reg_username.get(),
        reg_password.get(),
        reg_name.get(),
        reg_phone.get(),
        reg_email.get(),
        birth_date.strftime("%Y-%m-%d"),
        reg_address.get(),
        assistance_needs
    )

    # Show an error if registration fails and only display the success screen after it succeeds.
    if customer_id is False:
        messagebox.showerror(
            "Registration Failed",
            "Please check your information. The username or email may already be registered."
        )
        return

    success_screen.place(relx=0, rely=0, relwidth=1, relheight=1)

register_button = ctk.CTkButton(
    customer_screen,
    text="Create Account",
    width=180,
    height=42,
    font=("Arial", 15),
    corner_radius=10,
    fg_color=FORM_BUTTON_COLOR,
    hover_color="#40538A",
    command=submit_customer_registration
)

#Create a button that calls submit_customer_registration() when the customer submits the form.
register_button.place(relx=0.93, rely=0.92, anchor="e")

# Display a success screen after registration.
success_screen = ctk.CTkFrame(
    customer_screen,
    fg_color=BACKGROUND_COLOR,
    corner_radius=0
)

success_card = ctk.CTkFrame(
    success_screen,
    width=380,
    height=220,
    fg_color=CARD_COLOR,
    corner_radius=16,
    border_width=1,
    border_color=BORDER_COLOR
)
success_card.place(relx=0.5, rely=0.5, anchor="center")

success_message = ctk.CTkLabel(
    success_card,
    text="Congrats, you can log in now!",
    font=("Arial", 20, "bold"),
    text_color="#24292F"
)
success_message.place(relx=0.5, rely=0.38, anchor="center")

# Return to login and clear the old registration form.
def finish_customer_registration():
    success_screen.place_forget()
    customer_screen.grid_remove()

    left_panel.grid()
    right_panel.grid()

    # Remove the text entered in the registration fields.
    for entry in [reg_name, reg_username, reg_email, reg_phone,
                  reg_address, reg_password, reg_confirm]:
        entry.delete(0, "end")

    # Reset the date, password visibility and assistance selections for the next registration.
    dob_day.set("Day")
    dob_month.set("Month")
    dob_year.set("Year")
    registration_show_password.deselect()
    reg_password.configure(show="*")
    reg_confirm.configure(show="*")

    mobility_check.deselect()
    visual_check.deselect()

success_login_button = ctk.CTkButton(
    success_card,
    text="Back to Login",
    width=130,
    height=35,
    corner_radius=10,
    fg_color="#2D42CD",
    hover_color="#2033A8",
    command=finish_customer_registration
)
success_login_button.place(relx=0.5, rely=0.70, anchor="center")

# Authenticate the supplied username and password before opening a dashboard.
def login_user():
    username = username_entry.get()
    password = password_entry.get()

    # Call authenticate_user() from models/user.py to validate the login information.
    # Usernames are not case sensitive but passwords are.
    # If authentication is successful, the function returns the user ID and role.
    account = authenticate_user(username, password)

    if account is None:
        messagebox.showerror(
            "Login Failed",
            "Incorrect username or password."
        )
        return

    # Use the role saved in the database to open the appropriate dashboard.
    user_id, role = account
    app.title("Rush Aid - Dashboard") 

    if role == "customer":
        left_panel.grid_remove()
        right_panel.grid_remove()   
    
        # Destroy the customer dashboard, clear the login fields and restore the login panels on logout.
        def logout_customer():
            dashboard.destroy()
            app.title("Rush Aid")

            username_entry.delete(0, "end")
            password_entry.delete(0, "end")

            show_password.deselect()
            password_entry.configure(show="*")

            left_panel.grid()
            right_panel.grid()

        dashboard = create_customer_dashboard(
            app,
            user_id,
            username.strip(),
            logout_customer
        )
        
    # Administrator login uses the same window but opens the administrator dashboard.
    elif role == "admin":

        left_panel.grid_remove()
        right_panel.grid_remove()

        # Restore the login screen and clear the previous login details when the administrator logs out.
        def logout_admin():
            dashboard.destroy()
            app.title("Rush Aid") 

            username_entry.delete(0, "end")
            password_entry.delete(0, "end")

            show_password.deselect()
            password_entry.configure(show="*")

            left_panel.grid()
            right_panel.grid()

        dashboard = create_admin_dashboard(
            app,
            user_id,
            username.strip(),
            logout_admin
        )
    # Driver login opens the driver dashboard.
    elif role == "driver":

        left_panel.grid_remove()
        right_panel.grid_remove()

        # Restore the login screen and clear the previous login details when the driver logs out.
        def logout_driver():
            dashboard.destroy()
            app.title("Rush Aid")

            username_entry.delete(0, "end")
            password_entry.delete(0, "end")

            show_password.deselect()
            password_entry.configure(show="*")

            left_panel.grid()
            right_panel.grid()

        dashboard = create_driver_dashboard(
            app,
            user_id,
            username.strip(),
            logout_driver
        )

    else:
        messagebox.showinfo(
            "Login Successful",
            "Welcome to Rush Aid! You are logged in as " + role + "."
        )    

# Connect the login button to the authentication function.
login_button.configure(command=login_user)



# This function allows the different main files to use the same login window
# Currently a username and password is passed into the function for testing purposes without bypassing the login process.
def start_app(username="", password=""):
    # Fill the login fields only if starting values are provided.
    if username:
        username_entry.insert(0, username)
    if password:
        password_entry.insert(0, password)

    # Start the GUI event loop.
    app.mainloop()
