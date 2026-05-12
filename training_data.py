# training_data.py

VEHICLE_TYPE_ENCODING = {
    "ambulance": 3,
    "fire_truck": 3,
    "police": 2,
    "civilian": 1,
    "bus": 1,
}

SEVERITY_ENCODING = {
    "critical": 4,
    "high": 3,
    "medium": 2,
    "low": 1,
    "none": 0,
}

TIME_SENSITIVITY_ENCODING = {
    "immediate": 4,
    "urgent": 3,
    "moderate": 2,
    "low": 1,
    "none": 0,
}

TRAFFIC_DENSITY_ENCODING = {
    "gridlock": 4,
    "heavy": 3,
    "moderate": 2,
    "light": 1,
    "free": 0,
}

PRIORITY_CLAIM_ENCODING = {
    True: 1,
    False: 0,
    "yes": 1,
    "no": 0,
    1: 1,
    0: 0,
}

PRIORITY_LABELS = ["Low", "Normal", "High", "Critical"]

BINARY_LABELS = ["Not Urgent", "Urgent"]

TRAINING_SAMPLES = [
    ([3, 4, 4, 4, 1, 1], 1, 3),
    ([3, 3, 3, 3, 2, 1], 1, 3),
    ([3, 4, 4, 3, 1, 1], 1, 3),
    ([3, 3, 3, 2, 2, 1], 1, 2),
    ([2, 3, 3, 2, 3, 1], 1, 2),
    ([2, 2, 2, 1, 4, 1], 1, 2),
    ([3, 2, 2, 2, 4, 1], 1, 2),
    ([1, 0, 0, 1, 2, 0], 0, 0),
    ([1, 1, 1, 1, 4, 0], 0, 0),
    ([1, 0, 0, 1, 3, 0], 0, 1),
    ([1, 1, 1, 2, 2, 0], 0, 1),
    ([1, 1, 1, 2, 4, 0], 0, 1),
    ([2, 1, 1, 1, 2, 0], 0, 1),
    ([1, 2, 2, 3, 2, 0], 0, 1),
    ([3, 1, 3, 0, 5, 1], 1, 2),
    ([3, 4, 4, 4, 1, 1], 1, 3),
    ([1, 4, 4, 4, 1, 0], 0, 1),
    ([2, 4, 4, 4, 1, 1], 1, 3),
    ([3, 0, 0, 0, 5, 0], 0, 1),
    ([1, 0, 0, 0, 5, 0], 0, 0),
]