# Local demonstration launcher for the administrator account; fills the login fields but still requires Log In.
if __name__ == "__main__":
    from gui import login_window

    login_window.start_app("anna.joseph", "Admin123")
