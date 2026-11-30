class Item:
    def __init__(self, name, description, movable=False, hands2hold=1,
                 takeable=True, pocketable=False):
        if type(hands2hold) is not int or hands2hold not in (1, 2):
            raise ValueError("An item must require one or two hands.")
        self.name = name
        self.description = description
        self.movable = movable
        self.hands2hold = hands2hold
        self.takeable = takeable
        self.pocketable = pocketable
        self.blocked_by = None
        self.under = None
        self.visible = True
        self.provides_light = False
        self.moved = False
        self.lifted = False

    def is_blocked(self):
        if self.blocked_by is None:
            return False
        return not (self.blocked_by.moved or self.blocked_by.lifted)


class Furniture(Item):
    def __init__(self, name, description, movable=False, hands2hold=2):
        super().__init__(name, description, movable, hands2hold, takeable=False)

class Key(Item):
    def __init__(self, key_id,name, description):
        super().__init__(name, description, movable = True, pocketable=True)
        self.key_id = key_id

# Compatibility with earlier code.
key = Key

