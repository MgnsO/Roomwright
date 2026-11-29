class Player:
    def __init__(self, name):
        self.name = name
        self.current_room = None
        self.previous_room = None
        self.hand1 = None
        self.hand2 = None
        self.pocket = []

    @property
    def free_hands(self):
        return int(self.hand1 is None) + int(self.hand2 is None)

    def get_both_hands_free(self):
        return self.free_hands == 2

    def get_one_hand_free(self):
        return self.free_hands >= 1

    def set_two_hands_occupied(self, item):
        if not self.get_both_hands_free():
            return False
        self.hand1 = item
        self.hand2 = item
        return True

    def set_one_hand_occupied(self, item):
        if self.hand1 is None:
            self.hand1 = item
        elif self.hand2 is None:
            self.hand2 = item
        else:
            return False
        return True

    def hold(self, item):
        if item in self.held_items():
            return False
        if item.hands2hold == 2:
            return self.set_two_hands_occupied(item)
        return self.set_one_hand_occupied(item)

    def held_items(self):
        items = []
        for item in (self.hand1, self.hand2):
            if item is not None and item not in items:
                items.append(item)
        return items

    def release(self, item):
        if self.hand1 is item:
            self.hand1 = None
        if self.hand2 is item:
            self.hand2 = None
