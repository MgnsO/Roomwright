from directions import DIRECTIONS
from item import Key


class Room:
    def __init__(self, name, row, column, level, openings):
        self.name = name
        self.coordinate = (row, column, level)
        self.description = ""
        self.image_path = None
        self.dark = False
        self.items = []
        self.openings = openings
        self.doors = {}
        self.is_ending = False

    @property
    def openings(self):
        # Return a copy so changes must pass through validation.
        return self._openings.copy()

    @openings.setter
    def openings(self, values):
        values = list(values)
        if len(values) > 4:
            raise ValueError("A room can have at most four openings.")
        if any(type(value) is not int or value not in DIRECTIONS for value in values):
            raise ValueError("Opening numbers must be integers from 1 to 4.")
        if len(set(values)) != len(values):
            raise ValueError("Opening numbers must be unique.")
        self._openings = values

    def print_room_setting(self):
        print(self.description)
        for opening in self.openings:
            door = self.doors.get(opening)
            state = " (locked)" if door is not None and door.locked else ""
            print("There is a door leading to", DIRECTIONS[opening] + state)
        for item in self.items:
            if item.visible:
                print("You can see:", item.name)

    def print_room_info(self):
        self.print_room_setting()

    # Keep earlier exercises working while using snake_case in new code.
    printRoomSetting = print_room_setting
    printRoomInfo = print_room_info

class Door:
    def __init__(self, key_id, locked=True):
        self.key_id = key_id
        self.locked = locked

    def unlock(self, key):
        if not self.locked:
            return True
        if not isinstance(key, Key) or key.key_id != self.key_id:
            return False
        self.locked = False
        return True


# Compatibility with earlier code.
door = Door
