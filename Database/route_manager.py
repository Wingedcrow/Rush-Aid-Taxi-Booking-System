from Database.database_connection import connect_database

# this was the original funciton used to retrieve direct routes between two locations.
# The current booking flow uses Dijkstra's algorithm for multiple connected routes.
def get_route(pickup, destination):
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute("""
    SELECT routes.estimated_duration, routes.cost , routes.route_id
    FROM routes
    JOIN designated_points as p
        ON routes.pickup_point_id = p.point_id
    JOIN designated_points as d
        ON routes.destination_point_id = d.point_id
    Where p.point_name = ? 
    AND 
    d.point_name = ?
    AND
    routes.is_active = 1
    """, (pickup, destination))

    route = cursor.fetchone()
    connection.close()
    return route


# Build the list of pickup and destination choices for the booking form.
def get_available_routes():
    connection = connect_database()
    cursor = connection.cursor()

    # Only include active locations in active sectors, ordered by their names.
    cursor.execute("""
        SELECT p.point_name, p.sector_id
        FROM designated_points AS p
        JOIN sectors AS s
            ON p.sector_id = s.sector_id
        WHERE p.is_active = 1
        AND s.is_active = 1
        ORDER BY p.point_name
    """)

    locations = cursor.fetchall()
    connection.close()

    available_routes = []

    # Try each pair of different locations within the same sector.
    for pickup, pickup_sector in locations:
        for destination, destination_sector in locations:

            if pickup != destination and pickup_sector == destination_sector:

                # Include the pair only if Dijkstra can find a connected route between them.
                route = get_fastest_route(pickup, destination)

                if route is not None:
                    available_routes.append((pickup, destination))

    return available_routes


# Use Dijkstra's algorithm to find the route with the shortest estimated travel time, not the lowest fare or distance.
def dijkstra(graph, start, destination):

    if start == destination:
        return None

    # # these dictionaries store the shortest travel times found so far and the connections used to reach each location.
    shortest_times = {start: 0}
    previous = {}
    visited = []

    while True:
        current = None

        # Find the unvisited location with the smallest recorded travel time from the pickup point.
        for point in shortest_times:
            if point not in visited:
                if current is None or shortest_times[point] < shortest_times[current]:
                    current = point

        # if there are no more reachable locations, return None as there is no route to the destination.
        if current is None:
            return None

        # Stop searching once the destination has been reached as the closest unvisited point.
        if current == destination:
            break

        visited.append(current)

        # Check each outgoing connection, adding its estimated duration to the time already recorded.
        for next_point, minutes, cost, distance, route_id in graph.get(current, []):

            if next_point in visited:
                continue

            new_time = shortest_times[current] + minutes

            # Update the next location if it has not been reached before or if a faster route has been found.
            if next_point not in shortest_times or new_time < shortest_times[next_point]:
                shortest_times[next_point] = new_time
                previous[next_point] = (current, route_id, cost, distance)

    # Work backwards from the destination to put the locations and route IDs in the correct order.
    path = [destination]
    route_ids = []
    total_cost = 0
    total_distance = 0

    while path[0] != start:
        point_before, route_id, cost, distance = previous[path[0]]

        route_ids.insert(0, route_id)
        total_cost += cost
        total_distance += distance
        path.insert(0, point_before)

    # Return the path, estimated duration, distance, fare and route IDs for the fastest route.
    return (
        path,
        shortest_times[destination],
        round(total_distance, 2),
        round(total_cost, 2),
        route_ids
    )

# Retrieve the route network from SQLite before passing it to Dijkstra.
def get_fastest_route(pickup, destination):
    connection = connect_database()
    cursor = connection.cursor()

    # Business rule: use active connections between active points in the same active sector, with a recorded distance.
    cursor.execute("""
        SELECT
            p.point_name,
            d.point_name,
            r.estimated_duration,
            r.cost,
            r.distance_km,
            r.route_id
        FROM routes AS r
        JOIN designated_points AS p
            ON r.pickup_point_id = p.point_id
        JOIN designated_points AS d
            ON r.destination_point_id = d.point_id
        JOIN sectors AS s
            ON p.sector_id = s.sector_id
        WHERE r.is_active = 1
        AND p.is_active = 1
        AND d.is_active = 1
        AND s.is_active = 1
        AND p.sector_id = d.sector_id
        AND r.distance_km IS NOT NULL
    """)

    routes = cursor.fetchall()
    connection.close()

    # This dictionary stores each pickup location and a list of the locations it connects to.
    graph = {}

    # this loop stores the details of each route in the dictionary under its pickup location 
    for start, end, minutes, cost, distance, route_id in routes:
        if start not in graph:
            graph[start] = []

        graph[start].append(
            (end, minutes, cost, distance, route_id)
        )

    # Call on Dijkstra's algorithm to find the fastest route between the pick up and destination.
    return dijkstra(graph, pickup, destination)