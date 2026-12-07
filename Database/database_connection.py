import sqlite3
from pathlib import Path


# Use the same connection function whenever another part of the application needs SQLite.
def connect_database():
    # Find the database relative to this file, regardless of where the program is launched.
    database_path = Path(__file__).parent / "taxi_booking.db"

    connection = sqlite3.connect(database_path)
    # SQLite needs foreign key checks enabled on each connection to protect relationships between records.
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


