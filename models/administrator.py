from Database.database_connection import connect_database
from datetime import datetime, timedelta
from models.user import User

# The Administrator class inherits from the User class and is given the role of admin.
class Administrator(User):
    def __init__(self, user_id, username):
        super().__init__(user_id, username, "admin")

    # This method displays the admin's details in the terminal.
    def display_details(self):
        print("Administrator ID:", self.user_id)
        print("Username:", self.username)

    
    # This method retrieves all pending bookings from the database for the admin to assign drivers to. 
    def view_pending_bookings(self):
        connection = connect_database()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                b.booking_id,
                c.full_name,
                p.point_name,
                d.point_name,
                b.pickup_datetime,
                b.estimated_arrival,
                b.cost,
                b.status
            FROM bookings AS b
            JOIN customers AS c
                ON b.customer_id = c.customer_id
            JOIN designated_points AS p
                ON b.pickup_point_id = p.point_id
            JOIN designated_points AS d
                ON b.destination_point_id = d.point_id
            WHERE b.status = ?
        """, ("Pending",))

        bookings = cursor.fetchall()
        connection.close()

        if not bookings:
            print("No pending bookings found.")
            return

        for booking in bookings:
            print("Booking ID:", booking[0])
            print("Customer:", booking[1])
            print("Pickup:", booking[2])
            print("Destination:", booking[3])
            print("Pickup Date and Time:", booking[4])
            print("Estimated Arrival:", booking[5])
            print("Cost: $", f"{booking[6]:.2f}")
            print("Status:", booking[7])
            print("-----------------------")
        return bookings

    # Retrieve all bookings and their current status, including the name of the assigned driver if present.
    def view_all_bookings(self):
        connection = connect_database()
        cursor = connection.cursor()

        # we use a LEFT JOIN so that bookings can still be retrieved even if a driver has no been assigned. 
        cursor.execute("""
            SELECT
                b.booking_id,
                c.full_name,
                p.point_name,
                d.point_name,
                b.pickup_datetime,
                b.estimated_arrival,
                b.cost,
                b.status,
                dr.full_name
            FROM bookings AS b
            JOIN customers AS c
                ON b.customer_id = c.customer_id
            JOIN designated_points AS p
                ON b.pickup_point_id = p.point_id
            JOIN designated_points AS d
                ON b.destination_point_id = d.point_id
            LEFT JOIN drivers AS dr
                ON b.driver_id = dr.driver_id
            ORDER BY b.pickup_datetime DESC, b.booking_id DESC
        """)

        bookings = cursor.fetchall()
        connection.close()
        return bookings

    # This method checks the driver's availability based on their account status, availability status and whether they are currently on a trip.
    # The driver's next stop is determined using their existing bookings as GPS tracking was not implemented.
    def view_driver_availability(self):
        connection = connect_database()
        cursor = connection.cursor()
        # Use CASE to determine whether the driver is available, unavailable or currently on a trip.
        #COALESCE returns the first value that is not NULL.
        # This was implemented to allow the current trip destination to be used before checking the next scheduled pick up. 
        cursor.execute("""
            SELECT 
                d.driver_id, d.full_name,
                CASE
                    WHEN EXISTS ( 
                        SELECT 1
                        FROM bookings AS b
                        WHERE b.driver_id = d.driver_id
                        AND b.status = 'In Progress'
                    ) THEN 'On Trip'
                    When d.availability_status = 'available' AND u.is_active = 1 THEN 'Available'
                    ELSE 'Unavailable'
                END AS driver_status,
                COALESCE( 
                    (
                        SELECT p.point_name /* This subquery finds the next stop for the driver based on their current trip. */
                        FROM bookings AS b
                        JOIN designated_points AS p
                            ON b.destination_point_id = p.point_id
                        WHERE b.driver_id = d.driver_id
                        AND b.status = 'In Progress'
                        LIMIT 1
                    ),
                    (
                        SELECT p.point_name /* This subquery finds the next stop for the driver based on their upcoming bookings. */
                        FROM bookings AS b
                        JOIN designated_points AS p
                            ON b.pickup_point_id = p.point_id
                        WHERE b.driver_id = d.driver_id
                        AND b.status IN ('Assigned', 'Confirmed')
                        AND b.pickup_datetime > datetime('now')
                        ORDER BY b.pickup_datetime ASC
                        LIMIT 1
                    )
                ) AS next_stop , /*end of COALESCE*/
                (
                    SELECT MIN(b.pickup_datetime)
                    FROM bookings AS b
                    WHERE b.driver_id = d.driver_id
                    AND b.status IN ('Assigned', 'Confirmed')
                    AND b.pickup_datetime > datetime('now')
                ) AS next_booking       
            FROM drivers AS d
            JOIN users AS u ON d.user_id = u.user_id
            ORDER BY d.driver_id
        """)    

        drivers = cursor.fetchall()
        connection.close()

        if not drivers:
            print("No drivers found.")
            return
        
        for driver in drivers:
            print("Driver ID:", driver[0])
            print("Driver Name:", driver[1])
            print("Availability:", driver[2])

            if driver[3] is not None:
                print("Next Stop:", driver[3])
            else:
                print("Next Stop: No scheduled trip")

            if driver[4] is not None:
                print("Next Booking:", driver[4])
            else:       
                print("Next Booking: None scheduled")
                
            print("-----------------------")
        return drivers

    # Retrieve the customer's recorded assistance requirements for the selected booking.
    # Currently this was not implemented to affect the driver assigmnent logic.
    def get_booking_assistance_needs(self, booking_id):
        connection = connect_database()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT a.assistance_type
            FROM bookings AS b
            JOIN customer_assistance_needs AS a
                ON b.customer_id = a.customer_id
            WHERE b.booking_id = ?
            ORDER BY a.assistance_type
        """, (booking_id,))

        assistance_needs = [row[0] for row in cursor.fetchall()]
        connection.close()
        return assistance_needs

    # This method retrieves the driver's details and next scheduled pickup.
    # It also checks if there are any issues that would prevent the driver from being assigned. 
    def get_driver_assignment_details(self, driver_id, booking_id):
        connection = connect_database()
        cursor = connection.cursor()

        # Retrieve the driver's account information, sector and vehicle details.
        # Passenger capacity is currently displayed to the admin but is not used in the assignment logic. 
        cursor.execute("""
            SELECT
                d.full_name, d.sector_id, d.availability_status, u.is_active,
                v.vehicle_model, v.license_plate, v.passenger_capacity
            FROM drivers AS d
            JOIN users AS u ON d.user_id = u.user_id
            LEFT JOIN vehicles AS v ON d.driver_id = v.driver_id
            WHERE d.driver_id = ?
        """, (driver_id,))
        driver = cursor.fetchone()

        # Retrieve the selected booking's pickup time, estimated arrival, sector and status.
        cursor.execute("""
            SELECT b.pickup_datetime, b.estimated_arrival, p.sector_id, b.status
            FROM bookings AS b
            JOIN designated_points AS p ON b.pickup_point_id = p.point_id
            WHERE b.booking_id = ?
        """, (booking_id,))
        booking = cursor.fetchone()

        if driver is None or booking is None:
            connection.close()
            return None

        # Check the driver's existing Assigned, Confirmed and In Progress bookings.
        cursor.execute("""
            SELECT b.pickup_datetime, b.estimated_arrival, b.status, p.point_name
            FROM bookings AS b
            JOIN designated_points AS p ON b.pickup_point_id = p.point_id
            WHERE b.driver_id = ?
            AND b.status IN ('Assigned', 'Confirmed', 'In Progress')
            ORDER BY b.pickup_datetime
        """, (driver_id,))
        existing_bookings = cursor.fetchall()
        connection.close()

        pickup_time = datetime.fromisoformat(booking[0])
        arrival_time = datetime.fromisoformat(booking[1])
        # We use timedelta to allow a minimum of 15 minutes between trips.
        # If the buffer is changed, please update assign_driver() and the message in gui/admin_dashboard.py.
        buffer = timedelta(minutes=15)
        conflicting = False
        next_booking = None

        for existing in existing_bookings:
            existing_pickup = datetime.fromisoformat(existing[0])
            existing_arrival = datetime.fromisoformat(existing[1])

            # Check if the requested trip overlaps with an existing booking or falls within the 15-minute buffer.
            if pickup_time < existing_arrival + buffer and arrival_time + buffer > existing_pickup:
                conflicting = True

            # Remember the first existing pickup that has not passed, for the administrator's information.
            if next_booking is None and existing_pickup >= datetime.now():
                next_booking = (existing[0], existing[3])

        # A warning displayed to the admin before attempted to assign the driver, if any of the following conditions are met.
        if not driver[3] or driver[2] != 'available':
            warning = "This driver is currently unavailable."
        elif any(existing[2] == 'In Progress' for existing in existing_bookings):
            warning = "This driver is currently on a trip."
        elif driver[1] != booking[2]:
            warning = "This driver operates in a different sector."
        elif booking[3] != 'Pending':
            warning = "This booking is no longer pending."
        elif conflicting:
            warning = "Schedule conflict: another trip is too close to this booking."
        else:
            warning = None

        return {
            "vehicle": driver[4] or "Not recorded",
            "plate": driver[5] or "Not recorded",
            "capacity": driver[6],
            "next_booking": next_booking,
            "warning": warning
        }

    # Recheck the booking and driver before saving an assignment, rather than relying only on the GUI warning.
    def assign_driver(self, booking_id, driver_id):
        connection = connect_database()
        cursor = connection.cursor()
        # Retrieve the booking details needed for the eligibility and time checks.
        cursor.execute("""
            SELECT
                b.status,
                p.sector_id,
                b.pickup_datetime,
                b.estimated_arrival
            FROM bookings AS b
            JOIN designated_points AS p
                ON b.pickup_point_id = p.point_id
            WHERE b.booking_id = ?
        """, (booking_id,))

        booking = cursor.fetchone()

        if booking is None:
            print("Booking not found.")
            connection.close()
            return

        # Only Pending bookings are available for assignment.
        if booking[0] != "Pending":
            print("This booking is not available for assignment.")
            connection.close()
            return

        # Retrieve the driver's account status, availability and operating sector.
        cursor.execute("""
            SELECT u.is_active, d.availability_status, d.sector_id
            FROM drivers AS d
            JOIN users AS u
                ON d.user_id = u.user_id
            WHERE d.driver_id = ?
        """, (driver_id,))

        driver = cursor.fetchone()

        # Reject a missing, disabled or unavailable driver.
        if driver is None:
            print("Driver does not exist.")
            connection.close()
            return

        if driver[0] == 0:
            print("This driver's account is disabled.")
            connection.close()
            return

        if driver[1] != "available":
            print("This driver is currently unavailable.")
            connection.close()
            return

        
        # Business rule: the driver must operate in the same sector as the booking.
        if driver[2] != booking[1]:
            print("This driver does not operate in the booking's sector.")
            connection.close()
            return

        # Check the driver's assigned, confirmed and in progress trips to check for any conflicts before assigning another booking.
        cursor.execute("""
            SELECT pickup_datetime, estimated_arrival, status
            FROM bookings
            WHERE driver_id = ?
            AND status IN ('Assigned', 'Confirmed', 'In Progress')
        """, (driver_id,))

        assigned_bookings = cursor.fetchall()

        # Do not assign another booking while the driver is already on a trip.
        if any(assigned[2] == "In Progress" for assigned in assigned_bookings):
            print("This driver is currently on a trip.")
            connection.close()
            return

        pickup_time = datetime.strptime(booking[2], "%Y-%m-%d %H:%M:%S")
        arrival_time = datetime.strptime(booking[3], "%Y-%m-%d %H:%M:%S")

        # Customise: change the 15-minute buffer here and in get_driver_assignment_details().
        # Keep the scheduling message in gui/admin_dashboard.py consistent with the chosen gap.
        buffer = timedelta(minutes=15)

        for assigned in assigned_bookings:
            existing_pickup = datetime.strptime(assigned[0], "%Y-%m-%d %H:%M:%S")
            existing_arrival = datetime.strptime(assigned[1], "%Y-%m-%d %H:%M:%S")

            # Reject overlapping trips or trips with less than the required gap between them.
            if pickup_time < existing_arrival + buffer and arrival_time + buffer > existing_pickup:
                print("This driver has a conflicting booking.")
                connection.close()
                return

        # Updates the booking with the selected driver's ID and change the booking status to Assigned.
        # The driver is still required to confirm the booking.
        cursor.execute("""
            UPDATE bookings 
            SET driver_id = ?, status = 'Assigned'
            WHERE booking_id = ?
        """, (driver_id, booking_id))

        # Commit the assignment to SQLite.
        connection.commit()

        print("Driver successfully assigned.")

        connection.close()
        return True 
    
