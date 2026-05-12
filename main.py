# main.py  – Smart City Traffic & Emergency System

import sys
from login import LoginModule
from request import TrafficRequest
from router import RequestRouter
from data.city_graph import graph


LINE = "-" * 60
TITLE = "=" * 60

counter = 0

def new_id():
    global counter
    counter += 1
    return f"REQ-{counter:04d}"


def choose_location(text):

    places = list(TrafficRequest.VALID_LOCATIONS)

    print(f"\n{text}")
    for i in range(len(places)):
        print(f"{i+1}. {places[i]}")

    while True:

        value = input("Choose number or name: ").strip()

        if value.isdigit():
            i = int(value) - 1
            if 0 <= i < len(places):
                return places[i]

        for p in places:
            if p.lower() == value.lower():
                return p

        print("Invalid input. Try again.")


def create_request(category):
    print(f"\n{LINE}")
    print(f" Creating Request: {category}")
    print(f"{LINE}")

    src = choose_location("Current Location:")
    dst = choose_location("Destination:")

    print("\nVehicle Types:")
    for i, v in enumerate(TrafficRequest.VALID_VEHICLE_TYPES, 1):
        print(i, v)
    vt = TrafficRequest.VALID_VEHICLE_TYPES[int(input("Select: ")) - 1]

    print("\nSeverity Levels:")
    for i, s in enumerate(TrafficRequest.VALID_SEVERITY, 1):
        print(i, s)
    sev = TrafficRequest.VALID_SEVERITY[int(input("Select: ")) - 1]

    print("\nTraffic Density:")
    for i, t in enumerate(TrafficRequest.VALID_TRAFFIC_DENSITY, 1):
        print(i, t)
    td = TrafficRequest.VALID_TRAFFIC_DENSITY[int(input("Select: ")) - 1]

    print("\nPriority Claim:")
    for i, p in enumerate(TrafficRequest.VALID_PRIORITY_CLAIMS, 1):
        print(i, p)
    pc = TrafficRequest.VALID_PRIORITY_CLAIMS[int(input("Select: ")) - 1]

    print("\nControl Zone:")
    for i, c in enumerate(TrafficRequest.VALID_CONTROL_ZONES, 1):
        print(i, c)
    cz = TrafficRequest.VALID_CONTROL_ZONES[int(input("Select: ")) - 1]

    ts = input("\nTime sensitive? (yes/no): ").strip().lower() in ["yes", "y", "1"]

    note = input("Description (optional): ")

    return TrafficRequest(
        new_id(), vt, category,
        src, dst,
        sev, ts, td, pc, cz, note
    )


def demo_requests():
    return [
        ("Ambulance emergency", TrafficRequest(
            "D1", "Ambulance", "Emergency_Response_Request",
            "Central_Junction", "City_Hospital",
            "High", True, "High", "Emergency", "Hospital_Zone", ""
        )),
        ("Normal route", TrafficRequest(
            "D2", "Civilian", "Route_Request",
            "North_Station", "Airport_Road",
            "Low", False, "Low", "Normal", "Zone_A", ""
        )),
    ]


def menu():
    print("\n" + TITLE)
    print("\n SMART CITY TRAFFIC SYSTEM\n")
    print(TITLE)
    print("1. New Request")
    print("2. Demo")
    print("3. Show Locations")
    print("4. Logout")
    print("5. Exit")
    print(LINE)


def show_locations():
    print("\nAvailable Locations:")
    for i, n in enumerate(graph.keys(), 1):
        print(i, n)


def run_request(req, router):
    print("\nRequest Details:")
    print(req.request_id, req.vehicle_type, req.request_category)
    print(req.current_location, "→", req.destination)
    print(LINE)

    router.route(req.to_dict())


def main():
    login = LoginModule()
    router = RequestRouter(verbose=True)

    if not login.login():
        print("Login failed. Exiting.")
        return

    demos = demo_requests()

    while True:
        menu()
        choice = input("Select option: ").strip()

        # New request
        if choice == "1":
            cats = login.get_permitted_categories()

            print("\nYour allowed requests:")
            for i, c in enumerate(cats, 1):
                print(i, c)

            idx = int(input("Choose type: ")) - 1
            category = cats[idx]

            req = create_request(category)
            run_request(req, router)

        # Demo
        elif choice == "2":
            print("\nDemo Requests:")
            for i, (name, _) in enumerate(demos, 1):
                print(i, name)

            idx = int(input("Choose demo: ")) - 1
            req = demos[idx][1]

            print("\nRunning demo...")
            run_request(req, router)

        # Locations
        elif choice == "3":
            show_locations()

        # Logout
        elif choice == "4":
            login.logout()
            print("Logged out.")
            if not login.login():
                break

        # Exit
        elif choice == "5":
            print("System shutting down...\nGoodBYE\n")
            login.logout()
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()