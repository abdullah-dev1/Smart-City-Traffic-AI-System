# logic.py
# Logic and Knowledge Base Module


HOSPITAL_NODES = {"City_Hospital"}

SIGNAL_ZONE_NODES = {

    "Central_Junction",
    "North_Station",
    "East_Market",
    "River_Bridge",
    "City_Hospital"
}

EMERGENCY_VEHICLES = {
    "Ambulance", "Firetruck", "Police"
    }
CIVILIAN_VEHICLES = {
    "Civilian", "Bus"
    }

HIGH_SEVERITY_LEVELS = {
    "High"
    }

PRIORITY_ORDER = {
    "Low": 0,
    "Normal": 1,
    "High": 2,
    "Critical": 3
}


class KnowledgeBase:

    def __init__(self, request):
        self.vehicle_type = str(
            request.get("vehicle_type", "Civilian")
        )

        self.request_category = request.get(
            "request_category",
            "Route_Request"
        )

        self.incident_severity = str(
            request.get("incident_severity", "Low")
        )

        self.time_sensitivity = request.get(
            "time_sensitivity",
            False
        )

        self.destination = request.get("destination", "")
        self.current_location = request.get("current_location", "")
        self.priority_claim = str(
            request.get("priority_claim", "Normal")
        )

        self.facts = {}

        self.derive_facts()

    # -------- Basic Checks -------- #

    def is_emergency_vehicle(self):
        return self.vehicle_type in EMERGENCY_VEHICLES

    def is_civilian_vehicle(self):
        return self.vehicle_type in CIVILIAN_VEHICLES

    def is_hospital_destination(self):
        return self.destination in HOSPITAL_NODES

    def is_in_signal_zone(self):
        if self.current_location in SIGNAL_ZONE_NODES:
            return True

        if self.destination in SIGNAL_ZONE_NODES:
            return True

        return False

    def is_time_sensitive(self):
        return bool(self.time_sensitivity)

    def has_high_severity(self):
        return self.incident_severity in HIGH_SEVERITY_LEVELS

    # -------- Rule Derivation -------- #

    def derive_facts(self):
        facts = {}

        facts["EmergencyVehicle"] = self.is_emergency_vehicle()
        facts["CivilianVehicle"] = self.is_civilian_vehicle()
        facts["Hospital"] = self.is_hospital_destination()
        facts["SignalZone"] = self.is_in_signal_zone()
        facts["TimeSensitive"] = self.is_time_sensitive()
        facts["IncidentSeverityHigh"] = self.has_high_severity()

        # Priority rules
        if facts["EmergencyVehicle"] and facts["IncidentSeverityHigh"]:
            facts["Priority"] = "Critical"

        elif facts["EmergencyVehicle"] and facts["TimeSensitive"]:
            facts["Priority"] = "High"

        elif facts["CivilianVehicle"]:
            facts["Priority"] = "Normal"

        else:
            if facts["EmergencyVehicle"]:
                facts["Priority"] = "High"
            else:
                facts["Priority"] = "Normal"

        # Authorization rules
        facts["Authorized_SignalOverride"] = (
            facts["EmergencyVehicle"] and facts["SignalZone"]
        )

        facts["Not_Authorized_SignalOverride"] = (
            facts["CivilianVehicle"] and facts["SignalZone"]
        )

        facts["EmergencyCorridor"] = (
            facts["EmergencyVehicle"] and facts["Hospital"]
        )

        facts["Authorized_EmergencyRoute"] = facts["EmergencyCorridor"]

        facts["Authorized"] = (
            facts["Authorized_SignalOverride"]
            or facts["Authorized_EmergencyRoute"]
        )

        # Allowed action rules
        if (
            facts["Priority"] == "Critical"
            and facts["Authorized_EmergencyRoute"]
        ):
            facts["AllowedAction"] = True
            facts["AllowedAction_SignalOverride"] = True

        elif facts["Authorized"]:
            facts["AllowedAction"] = True
            facts["AllowedAction_SignalOverride"] = (
                facts["Authorized_SignalOverride"]
            )

        else:
            facts["AllowedAction"] = False
            facts["AllowedAction_SignalOverride"] = False

        # Route requests always allowed
        if self.request_category == "Route_Request":
            facts["AllowedAction"] = True

        self.facts = facts

    # -------- Evaluation -------- #

    def evaluate(self):
        facts = self.facts
        category = self.request_category

        rules = []
        approved = False
        reason = ""

        if category == "Route_Request":
            rules.append("R13: RequestType(Route_Request) -> Approved")
            approved = True
            reason = "Route requests are unconditionally approved."

        elif category == "Policy_Check":
            if facts["Authorized"]:
                rules.append("R14: Policy_Check AND Authorized -> Approved")
                approved = True
                reason = (
                    "Policy check passed: vehicle is authorised "
                    "for requested action."
                )
            else:
                rules.append("R15: Policy_Check AND Not Authorized -> Rejected")
                approved = False
                reason = (
                    "Policy check failed: vehicle is NOT authorised "
                    "for requested action."
                )

        elif category == "Control_Allocation_Request":
            if facts["AllowedAction"]:
                rules.append(
                    "R16: Control_Allocation AND AllowedAction -> Approved"
                )
                approved = True
                reason = (
                    "Control allocation approved: "
                    "action is permitted under policy."
                )
            else:
                rules.append(
                    "R17: Control_Allocation AND Not AllowedAction -> Rejected"
                )
                approved = False
                reason = (
                    "Control allocation rejected: action not permitted "
                    "for this vehicle type."
                )

        elif category == "Emergency_Response_Request":
            if facts["Authorized_EmergencyRoute"]:
                rules.append(
                    f"R18: Emergency_Response AND "
                    f"Priority({facts['Priority']}) -> Approved"
                )
                approved = True
                reason = (
                    f"Emergency response approved: "
                    f"{self.vehicle_type} has emergency route authorisation. "
                    f"Priority: {facts['Priority']}."
                )

            elif facts["EmergencyVehicle"]:
                rules.append(
                    f"R18 Partial: EmergencyVehicle AND "
                    f"Priority({facts['Priority']}) -> Approved"
                )
                approved = True
                reason = (
                    f"Emergency response approved: "
                    f"{self.vehicle_type} is an emergency vehicle."
                )

            else:
                rules.append("R9: Not AllowedAction -> Rejected")
                approved = False
                reason = (
                    "Emergency response rejected: "
                    "not an authorised emergency vehicle."
                )

        elif category == "Integrated_City_Service_Request":
            if (
                facts["Priority"] == "Critical"
                and facts["Authorized_EmergencyRoute"]
                and facts["AllowedAction"]
            ):
                rules.append(
                    "R19: Integrated Service Critical -> Approved"
                )
                approved = True
                reason = (
                    "Integrated city service approved: "
                    "Critical priority and authorised route."
                )

            elif facts["EmergencyVehicle"] and facts["AllowedAction"]:
                rules.append(
                    f"R19 Partial: EmergencyVehicle "
                    f"Priority({facts['Priority']}) -> Approved"
                )
                approved = True
                reason = (
                    f"Integrated service partially approved: "
                    f"{facts['Priority']} priority."
                )

            else:
                rules.append("R19 Failed -> Rejected")
                approved = False
                reason = (
                    "Integrated city service rejected: "
                    "conditions not satisfied."
                )

        else:
            rules.append("Unknown category -> Rejected")
            approved = False
            reason = f"Unknown request category: {category}"

        rules.extend(self.annotate_facts())

        return approved, rules, reason

    def annotate_facts(self):
        facts = self.facts
        annotations = []

        if facts["EmergencyVehicle"]:
            annotations.append(
                f"Fact: EmergencyVehicle({self.vehicle_type})"
            )

        elif facts["CivilianVehicle"]:
            annotations.append(
                f"Fact: CivilianVehicle({self.vehicle_type})"
            )

        annotations.append(
            f"Fact: Priority({self.vehicle_type}, {facts['Priority']})"
        )

        if facts["EmergencyCorridor"]:
            annotations.append(
                f"Fact: EmergencyCorridor({self.vehicle_type})"
            )

        if facts["Authorized_EmergencyRoute"]:
            annotations.append(
                f"Fact: Authorized({self.vehicle_type}, EmergencyRoute)"
            )

        if facts["Authorized_SignalOverride"]:
            annotations.append(
                f"Fact: Authorized({self.vehicle_type}, SignalOverride)"
            )

        if facts["AllowedAction_SignalOverride"]:
            annotations.append(
                f"Fact: AllowedAction({self.vehicle_type}, SignalOverride)"
            )

        return annotations


class LogicModule:

    def validate(self, request):
        kb = KnowledgeBase(request)

        approved, rules, reason = kb.evaluate()
        facts = kb.facts

        if approved:
            status = "approved"
        else:
            status = "rejected"

        priority = facts.get("Priority", "Normal")

        authorized_items = []
        allowed_items = []

        if facts.get("Authorized_EmergencyRoute"):
            authorized_items.append("EmergencyRoute")
            allowed_items.append("EmergencyRoute")

        if facts.get("Authorized_SignalOverride"):
            authorized_items.append("SignalOverride")

        if facts.get("AllowedAction_SignalOverride"):
            allowed_items.append("SignalOverride")

        return {
            "status": status,
            "authorized": approved,
            "priority": priority,
            "rules_applied": rules,
            "decision": (
                f"{'APPROVED' if approved else 'REJECTED'}: "
                f"{request.get('request_category')}"
            ),
            "explanation": reason,
            "facts": facts,
            "kb_status": status.capitalize(),
            "kb_reason": reason,
            "kb_authorized": authorized_items,
            "kb_allowed": allowed_items,
            "emergency_corridor": facts.get(
                "EmergencyCorridor",
                False
            )
        }

    def display_result(self, result):
        print("\n" + "=" * 60)
        print("LOGIC / KNOWLEDGE BASE MODULE - RESULTS")
        print("=" * 60)

        if result["authorized"]:
            symbol = "APPROVED"
        else:
            symbol = "REJECTED"

        print(f"Status           : {result['status'].upper()}")
        print(f"Authorization    : {symbol}")
        print(f"Derived Priority : {result['priority']}")
        print(f"Decision         : {result['decision']}")
        print(f"Explanation      : {result['explanation']}")

        print("\nRules Applied:")
        for rule in result["rules_applied"]:
            print(f" - {rule}")

        print("=" * 60)