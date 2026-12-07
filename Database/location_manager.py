from Database.database_connection import connect_database

# Retrieve a designated point by its name. 
def get_locations(point_name):
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM designated_points WHERE point_name = ?",
        (point_name,)
        )
    
    locations = cursor.fetchall()
    connection.close()
    return locations

# Check whether the location is recorded in the database.
def location_exists(point_name):
    locations = get_locations(point_name)

    if not locations:
        return False
    return True

def is_location_active(point_name):
    locations = get_locations(point_name)

    if not locations:
        return False

    # The fourth column in the designated_points record is is_active; 1 means the point is active.
    return locations[0][3] == 1  

def locations_same_sector(pickup,destination):
    pickup_locations = get_locations(pickup)
    destination_locations = get_locations(destination)

    if not pickup_locations or not destination_locations:
        return False

    # Use the sector IDs in the second column to check that the two points belong to the same sector.
    pickup_sector = pickup_locations[0][1]
    destination_sector = destination_locations[0][1]

    return pickup_sector == destination_sector

# Business rule: Both locations must be different, active, and in the same sector before a trip can be booked.
# this function checks if the selected pickup and destination locations are valid for booking.
def validate_booking_locations(pickup, destination):
    if pickup == destination:
        print("Pickup and destination cannot be the same.")
        return False
        
    if not location_exists(pickup) or not location_exists(destination):
        print("Pickup or destination does not exist.")
        return False

    if not is_location_active(pickup) or not is_location_active(destination):
        print("Pickup or destination is not active.")
        return False

    if not locations_same_sector(pickup, destination):
        print("Pickup and destination must belong to the same sector.")
        return False

    return True