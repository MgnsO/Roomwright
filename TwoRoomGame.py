from pathlib import Path
from command_input import CommandInput
from item import Key
from directions import MOVEMENT
from games import the_two_room_cootage



def can_see(player):
    room = player.current_room
    if not room.dark:
        return True
    light_sources = room.items + player.held_items()
    return any(item.visible and item.provides_light for item in light_sources)


def show_room(player):
    if can_see(player):
        player.current_room.print_room_setting()
    else:
        print("It is pitch black. You cannot see anything. Use BACK to return.")


def enter_room(player, target):
    player.previous_room = player.current_room
    player.current_room = target
    show_room(player)


def find_item(items, name):
    for item in items:
        if item.visible and item.name.upper() == name:
            return item
    return None


def reveal_items(room, covering):
    for item in room.items:
        if item.under is covering and not item.visible:
            item.visible = True
            print("You discover a", item.name)


def handle_item_action(player, action, item):
    if action == "EXAMINE":
        print(item.description)
        return
    if item.is_blocked():
        print("It is blocked by the", item.blocked_by.name)
        return
    if not item.movable:
        print("You cannot move that.")
        return
    if action == "PICK":
        if not item.takeable:
            print("You can push or lift it, but cannot carry it with you.")
        elif player.hold(item):
            player.current_room.items.remove(item)
            item.moved = True
            print("You pick up the", item.name)
        else:
            print(f"You need {item.hands2hold} free hand(s); you have {player.free_hands}.")
    elif action in ("PUSH", "LIFT"):
        if player.free_hands < item.hands2hold:
            print(f"You need {item.hands2hold} free hand(s); you have {player.free_hands}.")
            return
        # These actions finish within the room: hands are free afterwards.
        if action == "PUSH":
            item.moved = True
            print("You push aside the", item.name)
        else:
            item.lifted = True
            item.moved = True
            print("You lift and move aside the", item.name)
        reveal_items(player.current_room, item)


def handle_command(player, world, command):
    parts = command.strip().upper().split(maxsplit=1)
    if not parts:
        return True
    action = parts[0]
    name = parts[1] if len(parts) == 2 else ""
    if action == "QUIT" and not name:
        return False
    if action == "BACK" and not name:
        if player.previous_room is None:
            print("There is nowhere to go back to yet.")
        else:
            row, column, level = player.current_room.coordinate
            back_direction = None
            for direction, (dr, dc, dl) in MOVEMENT.items():
                if (row + dr, column + dc, level + dl) == player.previous_room.coordinate:
                    back_direction = direction
                    break
            if back_direction is None or world.next_room(player.current_room, back_direction) is not player.previous_room:
                print("The way back is locked or blocked.")
            else:
                enter_room(player, player.previous_room)
        return True
    if not can_see(player) and action not in ("HELP", "LOOK", "INVENTORY"):
        print("It is too dark to do that. Use BACK to return.")
        return True
    if action in MOVEMENT and not name:
        target = world.next_room(player.current_room, action)
        if target is None:
            door = world.get_door(player.current_room, action)
            if door is not None and door.locked:
                print("The door is locked. Use UNLOCK " + action + " WITH <key>.")
            else:
                print("There is no connected passage in that direction.")
        else:
            enter_room(player, target)
            if target.is_ending:
                print("\nCongratulations! You have completed the adventure.")
    elif action == "UNLOCK":
        direction, separator, key_name = name.partition(" WITH ")
        if not separator or direction not in MOVEMENT or not key_name.strip():
            print("Use UNLOCK <N/E/S/W> WITH <key name>.")
        else:
            door = world.get_door(player.current_room, direction)
            if door is None:
                print("There is no lock in that direction.")
            elif not door.locked:
                print("The door is already unlocked.")
            else:
                key = find_item(player.held_items() + player.pocket, key_name.strip())
                if key is None:
                    print("You are not carrying that key.")
                elif not isinstance(key, Key):
                    print("That item is not a key.")
                elif door.unlock(key):
                    print("You unlock the door.")
                else:
                    print("The key does not fit the lock.")
    elif action == "LOOK" and not name:
        show_room(player)
    elif action == "INVENTORY" and not name:
        for label, item in (("Hand 1", player.hand1), ("Hand 2", player.hand2)):
            print(label + ":", item.name if item is not None else "empty")
        print("Pockets:", ", ".join(item.name for item in player.pocket) or "empty")
    elif action in ("EXAMINE", "PUSH", "LIFT", "PICK", "DROP", "STORE"):
        if not name:
            print("Which item?")
            return True
        if action in ("DROP", "STORE"):
            item = find_item(player.held_items(), name)
            if item is None:
                print("You are not holding that item.")
            elif action == "STORE" and not item.pocketable:
                print("That item does not fit in your pockets.")
            else:
                player.release(item)
                if action == "STORE":
                    player.pocket.append(item)
                    print("You put away the", item.name)
                else:
                    player.current_room.items.append(item)
                    print("You put down the", item.name)
        else:
            items = player.current_room.items
            if action == "EXAMINE":
                items = items + player.held_items() + player.pocket
            item = find_item(items, name)
            if item is None:
                print("You cannot see that item here!")
            else:
                handle_item_action(player, action, item)
    elif action == "HELP" and not name:
        help_file = Path(__file__).with_name("help.txt")
        try:
            print(help_file.read_text(encoding="utf-8"))
        except OSError:
            print("The help file could not be opened.")

    else:
        print("Unknown command. Type HELP to see the available commands.")
    return True


def main():
    player, world = the_two_room_cootage()
    show_room(player)
    with CommandInput(player, world, can_see) as command_input:
        while True:
            try:
                command = command_input.read("Action (help for help)?: ")
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break
            if not handle_command(player, world, command):
                break


if __name__ == "__main__":
    main()
