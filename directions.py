# Directions run clockwise from north. Coordinates are (row, column, level).
DIRECTIONS = {1: "N", 2: "E", 3: "S", 4: "W"}
OPENING_NUMBERS = {name: number for number, name in DIRECTIONS.items()}
MOVEMENT = {"N": (1, 0, 0), "E": (0, 1, 0), "S": (-1, 0, 0), "W": (0, -1, 0)}
OPPOSITE = {1: 3, 2: 4, 3: 1, 4: 2}
