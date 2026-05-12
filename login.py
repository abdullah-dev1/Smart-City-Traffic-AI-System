# login.py
# Simple Login / Authentication Module


ROLE_PERMISSIONS = {
    "civilian": [
        "Route_Request"
    ],

    "emergency_operator": [
        "Route_Request",
        "Emergency_Response_Request"
    ],

    "traffic_operator": [
        "Route_Request",
        "Policy_Check",
        "Control_Allocation_Request"
    ],

    "coordinator": [
        "Route_Request",
        "Policy_Check",
        "Control_Allocation_Request",
        "Emergency_Response_Request",
        "Integrated_City_Service_Request"
    ],

    "admin": [
        "Route_Request",
        "Policy_Check",
        "Control_Allocation_Request",
        "Emergency_Response_Request",
        "Integrated_City_Service_Request"
    ]
}


ROLE_DESCRIPTIONS = {
    
    "civilian": "Civilian Driver (route access only)",
    "emergency_operator": "Emergency Vehicle Operator",
    "traffic_operator": "Traffic Control Operator",
    "coordinator": "City Emergency Coordinator",
    "admin": "System Administrator (full access)"
}


USER_DB = {
    "ali": {
        "password": "111",
        "role": "civilian",
        "display_name": "Ali (Civilian Driver)"
    },

    "waqas": {
        "password": "222",
        "role": "emergency_operator",
        "display_name": "Waqas (Emergency Vehicle Operator)"
    },

    "talha": {
        "password": "333",
        "role": "traffic_operator",
        "display_name": "Talha (Traffic Control Operator)"
    },

    "waqar": {
        "password": "444",
        "role": "coordinator",
        "display_name": "Waqar (City Coordinator)"
    },

    "abdullah": {
        "password": "555",
        "role": "admin",
        "display_name": "Abdullah (System Administrator)"
    }
}


class LoginModule:

    MAX_ATTEMPTS = 3

    def __init__(self):
        self.current_user = None

    # ---------------- Show Users ---------------- #

    def show_users(self):
        print("\n" + "=" * 60)
        print()
        print("                  AVAILABLE USERS ")
        print("\n"+"=" * 60)
        

        for username, info in USER_DB.items():
            role = info["role"]

            print(f"\nUsername : {username}")
            print(f"Name     : {info['display_name']}")
            print(f"Role     : {role}")
            print(f"Access   : {ROLE_DESCRIPTIONS[role]}")
            print("Permissions:")

            for p in ROLE_PERMISSIONS[role]:
                print(f"  - {p}")
            print("-" * 50)

        print("\n"+"=" * 60)

    # ---------------- Login ---------------- #

    def login(self):

        self.show_users()

        for attempt in range(1, self.MAX_ATTEMPTS + 1):

            print(f"\nLogin Attempt {attempt}/{self.MAX_ATTEMPTS}")

            username = input("Enter USERNAME : ").strip().lower()
            password = input("Enter PASSWORD : ").strip()

            if self.authenticate(username, password):
                user = USER_DB[username]

                self.current_user = {
                    "username": username,
                    "role": user["role"],
                    "display_name": user["display_name"]
                }

                self.welcome()
                return True

            else:
                remaining = self.MAX_ATTEMPTS - attempt
                print("\nWrong username or password.")

                if remaining > 0:
                    print(f"Try again. Attempts left: {remaining}")
                else:
                    print("Access denied. Too many failed attempts.")

        return False

    # ---------------- Authentication ---------------- #

    def authenticate(self, username, password):
        user = USER_DB.get(username)

        if not user:
            return False

        return user["password"] == password

    # ---------------- Welcome Screen ---------------- #

    def welcome(self):
        user = self.current_user
        role = user["role"]

        print("\n" + "=" * 60)
        print(" LOGIN SUCCESSFUL")
        print("=" * 60)
        print(f"Welcome : {user['display_name']}")
        print(f"Role    : {role}")
        print(f"Access  : {ROLE_DESCRIPTIONS[role]}")

        print("\nYou can access:")
        for item in ROLE_PERMISSIONS[role]:
            print(f" - {item}")

        print("=" * 60)

    # ---------------- Utility ---------------- #

    def logout(self):
     if self.current_user:
        print(f"\nGoodbye {self.current_user['display_name']}")

        self.current_user = None

     print("\n" + "=" * 50)
     print("SESSION ENDED")
     print("=" * 50)

     while True:
        print("\nWhat do you want to do next?")
        print("1. Login again")
        print("2. Exit system")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            print("\nRestarting login...\n")
            self.login()
            break

        elif choice == "2":
            print("\nThank You for using --- SMART CITY TRAFFIC AI SYSTEM ---\n")
            exit()

        else:
            print("Invalid choice. Please select 1 or 2.")

    def is_logged_in(self):
        return self.current_user is not None

    def can_submit(self, category):
        if not self.is_logged_in():
            return False

        role = self.current_user["role"]
        return category in ROLE_PERMISSIONS.get(role, [])

    def get_permitted_categories(self):
        if not self.is_logged_in():
            return []

        role = self.current_user["role"]
        return ROLE_PERMISSIONS.get(role, [])