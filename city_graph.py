# city_graph.py

graph = {
    "Traffic_Control_Center": {
        "Police_HQ": 2,
        "North_Station": 2
    },

    "Police_HQ": {
        "Traffic_Control_Center": 2,
        "River_Bridge": 2
    },

    "North_Station": {
        "Traffic_Control_Center": 2,
        "River_Bridge": 4,
        "Central_Junction": 3
    },

    "River_Bridge": {
        "Police_HQ": 2,
        "North_Station": 4
    },

    "Central_Junction": {
        "North_Station": 3,
        "West_Terminal": 4,
        "East_Market": 3,
        "South_Residential": 4
    },

    "West_Terminal": {
        "Central_Junction": 4,
        "Fire_Station": 2,
        "Industrial_Zone": 4
    },

    "Fire_Station": {
        "West_Terminal": 2
    },

    "Industrial_Zone": {
        "West_Terminal": 4
    },

    "East_Market": {
        "Central_Junction": 3,
        "City_Hospital": 3,
        "Stadium": 2
    },

    "City_Hospital": {
        "East_Market": 3,
        "South_Residential": 8
    },

    "South_Residential": {
        "City_Hospital": 8,
        "Central_Junction": 4,
        "Airport_Road": 2
    },

    "Airport_Road": {
        "South_Residential": 2,
        "Stadium": 5
    },

    "Stadium": {
        "Airport_Road": 5,
        "East_Market": 2
    }
}