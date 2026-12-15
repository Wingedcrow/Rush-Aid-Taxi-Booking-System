import hashlib
import secrets
from Database.database_connection import connect_database

# Password hashing references used during development:
# https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
# https://docs.python.org/3/library/hashlib.html
# https://www.geeksforgeeks.org/python/how-to-hash-passwords-in-python/
# https://github.com/GerardRagbir/Uba  (Teacher Reference)
# Create a password hash with a random salt rather than storing the original password.
def hash_password(password):
    salt = secrets.token_hex(16)

    # PBKDF2 uses SHA-256 and 100,000 iterations to generate the password hash.
    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), 100000
    ).hex()
    return salt + ":" + hashed

# Verify the password by hashing the entered value using the salt from the stored record.
def verify_password(password, stored_hash):
    if ":" not in stored_hash:
        return False
    salt, saved_hash = stored_hash.split(":")

    # Use the same algorithm and iteration count as hash_password so the two hashes can be compared.
    attempted_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()
    # Return True if both password hashes match, otherwise return False.
    return attempted_hash == saved_hash
    
# Look up the login account and return its ID and role only if authentication succeeds.
def authenticate_user(username, password):
    connection = connect_database()
    cursor = connection.cursor()

    # Using strip() to remove any unnecessary spaces at the beginning and end of the username.
    # Using COLLATE NOCASE so usernames are not case sensitive.
    # Passwords remain case sensitive.
    cursor.execute("""
        SELECT user_id, password_hash, role, is_active
        FROM users
        WHERE username = ? COLLATE NOCASE
    """, (username.strip(),))

    accounts = cursor.fetchall()
    connection.close()

    # Reject the login if there is no matching account or more than one case-insensitive match.
    if len(accounts) != 1:
        return None

    user_id, stored_hash, role, is_active = accounts[0]

    # Only active accounts with a matching password are allowed to log in.
    if is_active and verify_password(password, stored_hash):
        return user_id, role

    return None

# Parent class: Customer, Driver and Administrator inherit these common account attributes.
class User:
    def __init__(self, user_id, username, role):
        self.user_id = user_id
        self.username = username
        self.role = role

    # Display the common account details in the terminal.
    def display_details(self):
        print("User ID:", self.user_id)
        print("Username:", self.username)
        print("Role:", self.role)