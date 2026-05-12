# request.py

# Handles request creation, validation, cleaning, and input flow


class TrafficRequest:

    # ---------------- Allowed Values ---------------- #

    VALID_VEHICLE_TYPES = ["Ambulance", "Firetruck", "Police", "Civilian"]

    VALID_REQUEST_CATEGORIES = [
        "Route_Request",
        "Policy_Check",
        "Control_Allocation_Request",
        "Emergency_Response_Request",
        "Integrated_City_Service_Request",
    ]

    VALID_SEVERITY = ["Low", "Medium", "High"]

    VALID_TRAFFIC_DENSITY = ["Low", "Medium", "High"]

    VALID_PRIORITY_CLAIMS = ["Normal", "Emergency", "High"]

    VALID_CONTROL_ZONES = [
        "Zone_A",
        "Zone_B",
        "Hospital_Zone",
        "Downtown_Zone",
        "School_Zone",
    ]

    VALID_LOCATIONS = [
        "Traffic_Control_Center",
        "Police_HQ",
        "North_Station",
        "River_Bridge",
        "Central_Junction",
        "West_Terminal",
        "Fire_Station",
        "Industrial_Zone",
        "East_Market",
        "City_Hospital",
        "South_Residential",
        "Airport_Road",
        "Stadium",
    ]

    # ---------------- Constructor ---------------- #

    def __init__(self, request_id, vehicle_type, request_category,
                 current_location, destination, incident_severity,
                 time_sensitivity, traffic_density, priority_claim,
                 control_zone, description_note=""):

        self.request_id = request_id
        self.vehicle_type = vehicle_type
        self.request_category = request_category
        self.current_location = current_location
        self.destination = destination
        self.incident_severity = incident_severity
        self.time_sensitivity = time_sensitivity
        self.traffic_density = traffic_density
        self.priority_claim = priority_claim
        self.control_zone = control_zone
        self.description_note = description_note

        self.normalize()
        self.validate()

    # ---------------- Normalize Input ---------------- #

    def normalize(self):

        self.vehicle_type = str(self.vehicle_type).strip().title()

        self.request_category = str(self.request_category).strip()
        self.request_category = self.request_category.replace(" ", "_")

        self.current_location = str(self.current_location).strip()
        self.destination = str(self.destination).strip()

        self.incident_severity = str(self.incident_severity).strip().title()
        self.traffic_density = str(self.traffic_density).strip().title()
        self.priority_claim = str(self.priority_claim).strip().title()

        self.control_zone = str(self.control_zone).strip().replace(" ", "_")

        # time sensitivity conversion (simple)
        if isinstance(self.time_sensitivity, str):

            val = self.time_sensitivity.lower()

            if val in ["yes", "y", "true", "1"]:
                self.time_sensitivity = True

            elif val in ["no", "n", "false", "0"]:
                self.time_sensitivity = False

            else:
                raise ValueError("Invalid time sensitivity input")

        else:
            self.time_sensitivity = bool(self.time_sensitivity)

    # ---------------- Validation ---------------- #

    def validate(self):

        if not self.request_id:
            raise ValueError("Request ID cannot be empty")

        if self.vehicle_type not in self.VALID_VEHICLE_TYPES:
            raise ValueError("Invalid vehicle type")

        if self.request_category not in self.VALID_REQUEST_CATEGORIES:
            raise ValueError("Invalid request category")

        if self.current_location not in self.VALID_LOCATIONS:
            raise ValueError("Invalid current location")

        if self.destination not in self.VALID_LOCATIONS:
            raise ValueError("Invalid destination")

        if self.current_location == self.destination:
            raise ValueError("Location and destination cannot be same")

        if self.incident_severity not in self.VALID_SEVERITY:
            raise ValueError("Invalid severity")

        if self.traffic_density not in self.VALID_TRAFFIC_DENSITY:
            raise ValueError("Invalid traffic density")

        if self.priority_claim not in self.VALID_PRIORITY_CLAIMS:
            raise ValueError("Invalid priority claim")

        if not isinstance(self.time_sensitivity, bool):
            raise ValueError("Time sensitivity must be True or False")

        if self.control_zone not in self.VALID_CONTROL_ZONES:
            raise ValueError("Invalid control zone")

    # ---------------- Convert to Dict ---------------- #

    def to_dict(self):

        return {
            "request_id": self.request_id,
            "vehicle_type": self.vehicle_type,
            "request_category": self.request_category,
            "current_location": self.current_location,
            "destination": self.destination,
            "incident_severity": self.incident_severity,
            "time_sensitivity": self.time_sensitivity,
            "traffic_density": self.traffic_density,
            "priority_claim": self.priority_claim,
            "control_zone": self.control_zone,
            "description_note": self.description_note,
        }

    # ---------------- Display ---------------- #

    def display_request(self):

        print("\n------- TRAFFIC REQUEST DETAILS --------\n")

        print("Request ID      :", self.request_id)
        print("Vehicle Type    :", self.vehicle_type)
        print("Request Category:", self.request_category)
        print("Current Location:", self.current_location)
        print("Destination     :", self.destination)
        print("Severity        :", self.incident_severity)
        print("Time Sensitive  :", self.time_sensitivity)
        print("Traffic Density :", self.traffic_density)
        print("Priority Claim  :", self.priority_claim)
        print("Control Zone    :", self.control_zone)
        print("Description     :", self.description_note)

        print("\n----------------------------------------\n")


# ---------------- INPUT HELPERS ---------------- #

def get_choice(options, label):

    while True:
        try:
            print(f"\nSelect {label}:\n")

            for i, opt in enumerate(options, 1):
                print(f"  {i}. {opt}")

            choice = int(input("Enter choice: "))

            if 1 <= choice <= len(options):
                return options[choice - 1]

            print("Invalid choice, try again.")

        except:
            print("Invalid input, enter a number.")


def get_text(label):
    return input(f"{label}: ").strip()


def get_bool():

    while True:

        val = input("Time sensitive (yes/no): ").strip().lower()

        if val in ["yes", "y", "true", "1"]:
            return True

        if val in ["no", "n", "false", "0"]:
            return False

        print("Please enter yes or no")


# ---------------- CREATE REQUEST ---------------- #

def create_request():

    print("\nSMART TRAFFIC REQUEST SYSTEM\n")

    request_id = get_text("Request ID")

    vehicle_type = get_choice(TrafficRequest.VALID_VEHICLE_TYPES, "Vehicle Type")

    request_category = get_choice(TrafficRequest.VALID_REQUEST_CATEGORIES, "Request Category")

    current_location = get_choice(TrafficRequest.VALID_LOCATIONS, "Current Location")

    destination = get_choice(TrafficRequest.VALID_LOCATIONS, "Destination")

    incident_severity = get_choice(TrafficRequest.VALID_SEVERITY, "Severity")

    traffic_density = get_choice(TrafficRequest.VALID_TRAFFIC_DENSITY, "Traffic Density")

    priority_claim = get_choice(TrafficRequest.VALID_PRIORITY_CLAIMS, "Priority Claim")

    control_zone = get_choice(TrafficRequest.VALID_CONTROL_ZONES, "Control Zone")

    time_sensitive = get_bool()

    description_note = get_text("Description Note (optional)")

    try:

        return TrafficRequest(
            request_id, vehicle_type, request_category,
            current_location, destination, incident_severity,
            time_sensitive, traffic_density, priority_claim,
            control_zone, description_note
        )

    except Exception as e:
        print("\nError creating request:", e)
        return None


# ---------------- RUN TEST ---------------- #

if __name__ == "__main__":

    req = create_request()

    if req:
        req.display_request()