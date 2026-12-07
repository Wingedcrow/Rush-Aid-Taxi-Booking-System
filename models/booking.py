
import sqlite3
from Database.database_connection import connect_database

# Store the details of a booking, including the calculated route and estimated trip totals.
class Booking:
    def __init__(self, booking_id, customer_id, pickup, destination,
                 pickup_datetime, estimated_arrival, estimated_duration,
                 distance_km, cost, route_ids):

        self.booking_id = booking_id
        self.customer_id = customer_id
        self.pickup = pickup
        self.destination = destination
        self.pickup_datetime = pickup_datetime
        self.estimated_arrival = estimated_arrival
        self.estimated_duration = estimated_duration
        self.distance_km = distance_km
        self.cost = cost
        self.route_ids = route_ids
        # A new Booking object begins as Pending and has no assigned driver.
        self.driver_id = None
        self.status = "Pending"

    # Save the booking and all its route segments as one database transaction.
    def save_booking(self):
        connection = connect_database()
        cursor = connection.cursor()

        try:
            # Retrieve the IDs of the selected pickup and destination locations. 
            # The booking table uses these IDs as foreign keys rather than storing the location names.
            cursor.execute("""
                SELECT point_id
                FROM designated_points
                WHERE point_name = ? AND is_active = 1
            """, (self.pickup,))
            pickup = cursor.fetchone()

            cursor.execute("""
                SELECT point_id
                FROM designated_points
                WHERE point_name = ? AND is_active = 1
            """, (self.destination,))
            destination = cursor.fetchone()
            
            # Do not save a booking if either of its locations cannot be found as active.
            if pickup is None or destination is None:
                print("Pickup or destination not found.")
                return None

            # Insert the trip details and totals; the database supplies the default booking status and ID.
            cursor.execute("""
                INSERT INTO bookings (
                    customer_id,
                    pickup_point_id,
                    destination_point_id,
                    pickup_datetime,
                    estimated_arrival,
                    estimated_duration,
                    distance_km,
                    cost
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                self.customer_id,
                pickup[0],
                destination[0],
                str(self.pickup_datetime),
                str(self.estimated_arrival),
                self.estimated_duration,
                self.distance_km,
                self.cost
            ))
            # We us lastrowid to retrieve the ID of the booking that was just inserted
            self.booking_id = cursor.lastrowid
            
            # Since Dijkstra allows a trip to pass through multiple locations, each route segment needs to be recorded.
            # We use enumerate with start=1 to maintain the order in which the route segments are travelled.
            for segment_order, route_id in enumerate(self.route_ids, start=1):
                cursor.execute("""
                    INSERT INTO booking_route_segments (
                        booking_id, segment_order, route_id
                    )
                    VALUES (?, ?, ?)
                """, (
                    self.booking_id,
                    segment_order,
                    route_id
                ))

            # Only commit once both the booking and its route segments have been inserted.
            connection.commit()
            return self.booking_id

        except sqlite3.Error as error:
            # Undo any unsaved changes if a database error occurs, avoiding an incomplete booking.
            connection.rollback()
            print("Booking could not be saved:", error)
            return None
        # Use finally to ensure the database connection is closed regardless of if the booking was saved successfully or not. 
        finally:
            connection.close()
