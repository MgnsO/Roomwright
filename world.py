from room import Room
from directions import MOVEMENT, OPENING_NUMBERS, OPPOSITE


class World:
    def __init__(self, name):
        self.name = name
        self.rooms = {}

    def add_room(self, room):
        if room.coordinate in self.rooms:
            raise ValueError("There is already a room at that coordinate.")
        self.rooms[room.coordinate] = room

    def get_room(self, level, row, column):
        return self.rooms.get((row, column, level))

    def create_world(self, rows, columns, levels):
        if any(type(size) is not int or size < 1 for size in (rows, columns, levels)):
            raise ValueError("World dimensions must be positive integers.")
        self.rooms.clear()
        for level in range(levels):
            for row in range(rows):
                for column in range(columns):
                    self.add_room(Room("Default room", row, column, level, []))

    def define_room(self, level, row, column, openings, name, description):
        room = self.get_room(level, row, column)
        if room is None:
            raise ValueError("There is no room at that coordinate.")
        room.openings = openings
        room.name = name
        room.description = description
        return room

    def connected_room(self, room, command):
        command = command.strip().upper()
        if command not in MOVEMENT:
            return None
        opening = OPENING_NUMBERS[command]
        if opening not in room.openings:
            return None
        row, column, level = room.coordinate
        dr, dc, dl = MOVEMENT[command]
        target = self.get_room(level + dl, row + dr, column + dc)
        if target is None or OPPOSITE[opening] not in target.openings:
            return None
        return target

    def get_door(self, room, command):
        target = self.connected_room(room, command)
        if target is None:
            return None
        opening = OPENING_NUMBERS[command.strip().upper()]
        return room.doors.get(opening) or target.doors.get(OPPOSITE[opening])

    def next_room(self, room, command):
        target = self.connected_room(room, command)
        door = self.get_door(room, command)
        if door is not None and door.locked:
            return None
        return target

    def open_door(self, command, room):
        if command.strip().upper() not in MOVEMENT:
            print("Invalid command")
        elif self.next_room(room, command) is None:
            print("There is no connected passage in that direction.")
        else:
            print("The passage is open.")

    createworld = create_world
    defineRoom = define_room
    openDoor = open_door
