from models.user import User
from Database.database_connection import connect_database

# The Driver class inherits the common account details from User and adds driver and vehicle information.
class Driver(User):
    def __init__(self, user_id, username, driver_id, full_name, phone, sector_id, vehicle_model, license_plate, passenger_capacity):
        super().__init__(user_id, username, "driver")
        self.driver_id = driver_id
        self.full_name = full_name
        self.phone = phone
        self.sector_id = sector_id
        self.vehicle_model = vehicle_model
        self.license_plate = license_plate
        # Passenger capacity is recorded and displayed, but it is not used to validate an assignment.
        self.passenger_capacity = passenger_capacity

    # This method allows drivers with an active account to change their availability status to available.
    # This functionality was not implemented in the GUI.
    def go_online(self):
        connection = connect_database()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT d.availability_status, u.is_active
            FROM drivers as d
            JOIN users AS u ON d.user_id = u.user_id
            WHERE d.driver_id = ?
        """,(self.driver_id,))

        driver = cursor.fetchone()
        
        if driver is None:
            print("Driver not found.")
            connection.close()
            return
        
        if driver [1] == 0:
            print("This driver account is disabled.")
            connection.close()
            return

        # There is no need to change the database if the driver is already available.
        if driver[0] == "available":
            print("Driver is already available")
            connection.close()
            return

        cursor.execute("""
            UPDATE drivers
            SET availability_status = 'available'
            WHERE driver_id = ?
        """, (self.driver_id,))

        connection.commit()
        connection.close()

        print("Driver is now available.")

    # This method allows the driver to change their availability status to unavailable.
    # A concern during development was what would happen to the driver's future bookings if they went offline.
    # The reassignment of these bookings was not implemented and this method was not connected to the GUI.
    def go_offline(self):
        connection = connect_database()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT availability_status
            FROM drivers
            WHERE driver_id = ?
        """, (self.driver_id,))

        driver = cursor.fetchone()

        if driver is None:
            print("driver not found.")
            connection.close()
            return
        
        # Check for an existing trip in progress before allowing the driver to go offline.
        cursor.execute("""
            SELECT booking_id
            FROM bookings
            WHERE driver_id = ?
            AND status = 'In Progress'
        """, (self.driver_id,))

        active_booking = cursor.fetchone()

        if active_booking is not None:
            print("Cannot go offline during a trip.")
            connection.close()
            return

        cursor.execute("""
            UPDATE drivers
            SET availability_status = 'unavailable'
            WHERE driver_id = ?
        """, (self.driver_id,))

        connection.commit()
        connection.close()
        print("Driver is unavailable.")


    # This method retrieves the driver's assigned trips from the database and arranges them starting with the earliest pickup.
    def view_assigned_bookings(self):
        connection = connect_database()
        cursor = connection.cursor()

        # Completed and cancelled trips are excluded from the driver's list.
        cursor.execute("""
            SELECT
                b.booking_id,
                p.point_name,
                d.point_name,
                b.pickup_datetime,
                b.estimated_arrival,
                b.status
            FROM bookings AS b
            JOIN designated_points AS p
                ON b.pickup_point_id = p.point_id
            JOIN designated_points AS d
                ON b.destination_point_id = d.point_id
            WHERE b.driver_id = ?
            AND b.status IN ('Assigned', 'Confirmed', 'In Progress')
            ORDER BY b.pickup_datetime
        """, (self.driver_id,))

        bookings = cursor.fetchall()
        connection.close()

        if not bookings:
            print("No assigned bookings found.")
            return[]
        
        for booking in bookings:
            print("Booking ID:", booking[0])
            print("Pickup:", booking[1])
            print("Destination:", booking[2])
            print("Pickup Date and Time:", booking[3])
            print("Estimated Arrival:", booking[4])
            print("Status:", booking[5])
            print("-----------------")
        return bookings
    
    # Retrieve the passenger name and saved assistance needs for the selected active booking.
    def get_booking_passenger_details(self, booking_id):
        connection = connect_database()
        cursor = connection.cursor()

        # Ensures the booking belongs to the driver and is still active before retrieving the passenger's details.
        cursor.execute("""
            SELECT c.customer_id, c.full_name
            FROM bookings AS b
            JOIN customers AS c ON b.customer_id = c.customer_id
            WHERE b.booking_id = ?
            AND b.driver_id = ?
            AND b.status IN ('Assigned', 'Confirmed', 'In Progress')
        """, (booking_id, self.driver_id))

        passenger = cursor.fetchone()

        if passenger is None:
            connection.close()
            return None

        # Retrieve the assistance requirements selected by the customer.
        # The automatic notification for customers aged 60 and above was not implemented.
        cursor.execute("""
            SELECT assistance_type
            FROM customer_assistance_needs
            WHERE customer_id = ?
            ORDER BY assistance_type
        """, (passenger[0],))

        assistance_needs = []
        for result in cursor.fetchall():
            assistance_needs.append(result[0])

        connection.close()
        return passenger[1], assistance_needs

    # This method allows the driver to confirm a booking that has been assigned to them.
    # Business rule: the booking must belong to the driver and have the status Assigned.
    def confirm_booking(self, booking_id):
        connection = connect_database()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT status
            FROM bookings 
            WHERE booking_id = ?
            AND driver_id = ?
        """, (booking_id, self.driver_id))

        booking = cursor.fetchone()

        if booking is None:
            print("Booking not found.")
            connection.close()
            return

        if booking[0] != "Assigned":
            print("Sorry, this booking is already", booking[0] + "!")
            connection.close()
            return

        # Change the booking status to Confirmed to indicate that the driver has accepted the booking.
        cursor.execute("""
            UPDATE bookings
            SET status = 'Confirmed'
            WHERE booking_id = ?
            AND driver_id = ?
        """, (booking_id, self.driver_id))

        connection.commit()
        connection.close()

        print("Booking successfully confirmed.")
        return True

    # This method allows the driver to start a trip tehy have previously confirmed.
    # A restriction preventing the driver from starting the trip before the scheduled pickup time was not implemented. 
    def start_trip(self,booking_id):
        connection = connect_database()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT status
            FROM bookings
            WHERE booking_id = ?
            AND driver_id = ?
        """, (booking_id, self.driver_id))

        booking = cursor.fetchone()

        if booking is None:
            print("Booking not found or not assigned to this driver.")
            connection.close()
            return
        # Do not start a trip until the driver has confirmed the booking using confirm_booking().
        if booking[0] !="Confirmed":
            print("Sorry, you cannot start this trip. Booking status:", booking[0])
            connection.close()
            return

        # Check if the driver already has a trip in progress.
        # This prevents the driver from starting another trip before completing their current trip.
        cursor.execute("""
            SELECT booking_id
            FROM bookings
            WHERE driver_id = ?
            AND status = 'In Progress'
        """, (self.driver_id,))

        if cursor.fetchone() is not None:
            print("You must complete your current trip before starting another.")
            connection.close()
            return

        # Change the confirmed booking to In Progress after the checks pass.
        cursor.execute("""
            UPDATE bookings
            SET status = 'In Progress'
            WHERE booking_id = ?
            AND driver_id = ?
        """, (booking_id,self.driver_id))

        connection.commit()
        connection.close()
        print("Success, Commencing Trip!")
        return True


    # This method allows the driver to mark their trip as completed
    def complete_trip(self, booking_id):
        connection = connect_database()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT status
            FROM bookings
            WHERE booking_id = ?
            AND driver_id = ?
        """, (booking_id,self.driver_id))

        booking = cursor.fetchone()

        if booking is None:
            print("Booking not found or not assigned to this driver.")
            connection.close()
            return

        # Only a trip that is already In Progress can be marked as Completed.
        if booking[0] != "In Progress":
            print("Sorry, you cannot complete this trip. Booking status:", booking[0])
            connection.close()
            return
        # Update the booking status to Completed in the database.
        cursor.execute("""
            UPDATE bookings
            SET status = 'Completed'
            WHERE booking_id = ?
            AND driver_id = ?
        """, (booking_id,self.driver_id))

        connection.commit()
        connection.close()
        print ("You have completed your Trip")
        return True

# Use the authenticated user ID to retrieve the driver and vehicle details and create a Driver object.
def get_driver_by_user_id(user_id):
    connection = connect_database()
    cursor = connection.cursor()
    # using LEFT JOIN so the driver's details can still be retrieved if no vehicle record exists.
    cursor.execute("""
        SELECT
            u.username,
            d.driver_id,
            d.full_name,
            d.phone,
            d.sector_id,
            v.vehicle_model,
            v.license_plate,
            v.passenger_capacity
        FROM drivers AS d
        JOIN users AS u ON d.user_id = u.user_id
        LEFT JOIN vehicles AS v ON d.driver_id = v.driver_id
        WHERE d.user_id = ?
    """, (user_id,))

    details = cursor.fetchone()
    connection.close()

    if details is None:
        return None

    return Driver(
        user_id,
        details[0],
        details[1],
        details[2],
        details[3],
        details[4],
        details[5],
        details[6],
        details[7]
    )