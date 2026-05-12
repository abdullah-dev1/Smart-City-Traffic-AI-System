# CSP.py
# Constraint Satisfaction Problem Module


# ---------------- Signal Definitions ---------------- #

SIGNAL_NODES = {

    "S1": {
        "name": "Central_Junction",
        "domain": ["PhaseA", "PhaseB"]
    },
    "S2": {
        "name": "North_Station",
        "domain": ["PhaseA", "PhaseB", "PhaseC"]
    },
    "S3": {
        "name": "East_Market",
        "domain": ["PhaseB", "PhaseC"]
    },
    "S4": {
        "name": "River_Bridge",
        "domain": ["PhaseA", "PhaseC"]
    },
    "S5": {
        "name": "City_Hospital",
        "domain": ["PhaseB", "PhaseC"]
    }
}


PHASE_TIMINGS = {

    "PhaseA": {
        "green": 45,
        "yellow": 5,
        "red": 40,
        "desc": "North-South priority"
    },
    "PhaseB": {
        "green": 35,
        "yellow": 5,
        "red": 50,
        "desc": "East-West priority"
    },
    "PhaseC": {
        "green": 30,
        "yellow": 5,
        "red": 55,
        "desc": "Emergency corridor clearance"
    }
}


CONSTRAINT_EDGES = [

    ("S1", "S2", "bc_conflict"),
    ("S1", "S3", "bc_conflict"),
    ("S2", "S4", "coordination"),
    ("S3", "S5", "emergency_priority"),
    ("S1", "S5", "precedence_corridor")
]


EMERGENCY_CORRIDOR = ["S1", "S3", "S5"]


# ---------------- Constraint Checking ---------------- #

def check_constraint(signal1, phase1, signal2, phase2, constraint_type, is_emergency):
    """
    Validates whether two connected signals satisfy CSP constraints.
    """

    if constraint_type == "bc_conflict":
        # Emergency override allows PhaseC sharing
        if is_emergency and phase1 == "PhaseC" and phase2 == "PhaseC":
            return True
        return phase1 != phase2

    if constraint_type == "coordination":
        allowed_pairs = {
            ("PhaseA", "PhaseA"),
            ("PhaseA", "PhaseC"),
            ("PhaseC", "PhaseA"),
            ("PhaseC", "PhaseC"),
            ("PhaseB", "PhaseB")
        }
        return (phase1, phase2) in allowed_pairs

    if constraint_type == "emergency_priority":
        if is_emergency:
            return phase2 == "PhaseC"
        return True

    if constraint_type == "precedence_corridor":
        if is_emergency:
            return phase1 == "PhaseC" and phase2 == "PhaseC"
        return True

    return True


# ---------------- CSP Solver ---------------- #

class CSPSolver:

    def __init__(self, is_emergency=False, priority_level="Normal"):
        self.is_emergency = is_emergency
        self.priority_level = priority_level

        self.domains = {
            signal_id: list(info["domain"])
            for signal_id, info in SIGNAL_NODES.items()
        }

        self.constraints = {
            signal_id: []
            for signal_id in SIGNAL_NODES
        }

        for signal1, signal2, constraint_type in CONSTRAINT_EDGES:
            self.constraints[signal1].append((signal2, constraint_type))
            self.constraints[signal2].append((signal1, constraint_type))

    def apply_emergency_restrictions(self):

        #Restrict emergency corridor nodes to PhaseC only.

        if self.is_emergency:
            for signal_id in EMERGENCY_CORRIDOR:
                self.domains[signal_id] = ["PhaseC"]

    def is_consistent(self, assignment, variable, value):
        
        #Checks whether assigning a value violates constraints.
     
        for neighbor, constraint_type in self.constraints[variable]:
            if neighbor in assignment:
                valid = check_constraint(
                    variable,
                    value,
                    neighbor,
                    assignment[neighbor],
                    constraint_type,
                    self.is_emergency
                )

                if not valid:
                    return False

        return True

    def select_mrv_variable(self, assignment, domains):
        
        #Minimum Remaining Values heuristic.
        
        unassigned = [
            var for var in SIGNAL_NODES
            if var not in assignment
        ]

        return min(unassigned, key=lambda var: len(domains[var]))

    def forward_check(self, assignment, variable, value, domains):
        
        #Performs forward checking after assignment.
        
        new_domains = {
            key: list(values)
            for key, values in domains.items()
        }

        for neighbor, constraint_type in self.constraints[variable]:
            if neighbor not in assignment:
                filtered = []

                for candidate in new_domains[neighbor]:
                    valid = check_constraint(
                        variable,
                        value,
                        neighbor,
                        candidate,
                        constraint_type,
                        self.is_emergency
                    )

                    if valid:
                        filtered.append(candidate)

                new_domains[neighbor] = filtered

                if not new_domains[neighbor]:
                    return None

        return new_domains

    def backtrack(self, assignment, domains):
        
        #Backtracking search.
        
        if len(assignment) == len(SIGNAL_NODES):
            return assignment

        variable = self.select_mrv_variable(assignment, domains)

        for value in domains[variable]:
            if self.is_consistent(assignment, variable, value):
                assignment[variable] = value

                updated_domains = self.forward_check(
                    assignment,
                    variable,
                    value,
                    domains
                )

                if updated_domains is not None:
                    result = self.backtrack(assignment, updated_domains)
                    if result is not None:
                        return result

                del assignment[variable]

        return None

    def solve(self):
        self.apply_emergency_restrictions()

        copied_domains = {
            key: list(values)
            for key, values in self.domains.items()
        }

        return self.backtrack({}, copied_domains)


# ---------------- Main CSP Module ---------------- #

class CSPModule:

    def allocate(self, request, logic_result=None, ann_result=None):
        vehicle_type = str(
            request.get("vehicle_type", "Civilian")
        ).lower()

        is_emergency = vehicle_type in (
            "ambulance",
            "firetruck",
            "police"
        )

        priority = "Normal"

        if ann_result:
            priority = ann_result.get(
                "multiclass",
                {}
            ).get("label", "Normal")

        elif logic_result:
            priority = logic_result.get("priority", "Normal")

        elif is_emergency:
            priority = "High"

        solver = CSPSolver(
            is_emergency=is_emergency,
            priority_level=priority
        )

        solution = solver.solve()

        if solution is None:
            return {
                "status": "failed",
                "assignment": {},
                "plan": [],
                "is_emergency": is_emergency,
                "priority_level": priority,
                "csp_plan": {},
                "message": "CSP could not find a valid signal assignment."
            }

        plan = []

        for signal_id, phase in sorted(solution.items()):
            timing = PHASE_TIMINGS[phase]

            plan.append({
                "signal_id": signal_id,
                "location": SIGNAL_NODES[signal_id]["name"],
                "phase": phase,
                "green_sec": timing["green"],
                "yellow_sec": timing["yellow"],
                "red_sec": timing["red"],
                "description": timing["desc"]
            })

        mode = "EMERGENCY CORRIDOR" if is_emergency else "STANDARD"

        message = (
            f"Signal plan allocated [{mode}]. "
            f"Priority: {priority}. "
            f"{len(solution)} intersections configured."
        )

        return {
            "status": "success",
            "assignment": solution,
            "csp_plan": solution,
            "plan": plan,
            "is_emergency": is_emergency,
            "priority_level": priority,
            "message": message
        }

    def display_result(self, result):
        print("\n" + "=" * 60)
        print("CSP SIGNAL CONTROL ALLOCATION - RESULTS")
        print("=" * 60)

        print(f"Status         : {result['status'].upper()}")
        print(f"Emergency mode : {'YES' if result['is_emergency'] else 'NO'}")
        print(f"Priority level : {result['priority_level']}")
        print(f"Message        : {result['message']}")

        if result["status"] == "success":
            print(
                f"\n{'Signal':<8}"
                f"{'Location':<22}"
                f"{'Phase':<10}"
                f"{'Green':>8}"
                f"{'Yellow':>8}"
                f"{'Red':>8}"
            )

            print("-" * 60)

            for entry in result["plan"]:
                print(
                    f"{entry['signal_id']:<8}"
                    f"{entry['location']:<22}"
                    f"{entry['phase']:<10}"
                    f"{entry['green_sec']:>5}s"
                    f"{entry['yellow_sec']:>7}s"
                    f"{entry['red_sec']:>7}s"
                )

                print(f"   -> {entry['description']}")

        print("=" * 60)