from player import Player
from room import Room, Door
from item import Item, Furniture, Key
from world import World

def the_two_room_cootage():
    player = Player("Magnus")
    world = World("The cottage")
    outside = Room("Outside", 0, 0, 0, [1])
    hallway = Room("Hallway", 1, 0, 0, [1, 3])
    main_room = Room("Main room", 2, 0, 0, [2, 3])


    outside.image_path = "assets/rooms/outside.png"
    hallway.image_path = "assets/rooms/hallway.png"
    main_room.image_path = "assets/rooms/main_room.png"

    # The locked room
    the_locked_room = Room("The locked room", 2, 1, 0, [4])
    the_locked_room.description = "You enter a quiet room beyond the locked door. The room is filled with gold, and a princess awaits you. You will live happily ever after."
    the_locked_room.is_ending = True
    the_locked_room.image_path = "assets/rooms/treasure_room.png"
    locked_door = Door(key_id="side_room")
    main_room.doors[2] = locked_door
    the_locked_room.doors[4] = locked_door


    outside.description = (
        "You are standing outside a small cottage. Rain is pouring down and the "
        "wind is howling. A small lantern lights the cottage door."
    )
    hallway.dark = True
    hallway.description = "You enter a small, windowless hallway."
    main_room.description = (
        "A fire burns in the northwest corner of the large room. "
        "An old rugged chair stands on a rug."
    )
    lantern = Item("Lantern", "A battered lantern with a flickering flame.", movable=True)
    lantern.provides_light = True
    chair = Furniture("Old rugged chair", "An old chair with a worn cushion.", movable=True)
    rug = Furniture("Rug", "An old rug that smells like old cheese.", movable=True)
    key = Key("side_room", "Key", "An old rusty key.")
    rug.blocked_by = chair
    key.blocked_by = rug
    key.under = rug
    key.visible = False
    outside.items.append(lantern)
    main_room.items.extend([rug, chair, key])
    for room in (outside, hallway, main_room, the_locked_room):
        world.add_room(room)
    player.current_room = outside
    return player, world
