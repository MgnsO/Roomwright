"""Terminal input with session history and context-sensitive Tab completion."""
import sys

from directions import MOVEMENT
from item import Key

try:
    import readline
except ImportError:
    readline = None


COMMANDS = (
    "N", "E", "S", "W", "BACK", "LOOK", "INVENTORY", "HELP", "QUIT",
    "EXAMINE", "PUSH", "LIFT", "PICK", "DROP", "STORE", "UNLOCK",
)
ITEM_ACTIONS = ("EXAMINE", "PUSH", "LIFT", "PICK", "DROP", "STORE")
DARK_COMMANDS = ("BACK", "LOOK", "INVENTORY", "HELP", "QUIT")


def command_suggestions(player, world, can_see):
    """Build suggestions afresh so moving and revealing items updates completion."""
    if not can_see(player):
        return list(DARK_COMMANDS)

    suggestions = list(COMMANDS)
    room_items = [item for item in player.current_room.items if item.visible]
    held = [item for item in player.held_items() if item.visible]
    carried = held + [item for item in player.pocket if item.visible]
    for action in ITEM_ACTIONS:
        if action in ("DROP", "STORE"):
            items = held
        elif action == "EXAMINE":
            items = room_items + carried
        else:
            items = room_items
        for item in items:
            suggestions.append(action + " " + item.name.upper())

    # Only suggest locks in this room and keys the player actually carries.
    for direction in MOVEMENT:
        if world.get_door(player.current_room, direction) is not None:
            prefix = "UNLOCK " + direction + " WITH "
            suggestions.append(prefix)
            for item in carried:
                if isinstance(item, Key):
                    suggestions.append(prefix + item.name.upper())
    return sorted(set(suggestions))


class CommandInput:
    def __init__(self, player, world, can_see):
        self.player = player
        self.world = world
        self.can_see = can_see
        self.matches = []
        self.enabled = False

    def complete(self, text, state):
        if state == 0:
            # Empty delimiters make text the entire line, including item spaces.
            prefix = text.upper()
            self.matches = [
                candidate for candidate in command_suggestions(
                    self.player, self.world, self.can_see
                ) if candidate.startswith(prefix)
            ]
            # After a unique action, insert a space ready for the item name.
            if prefix and " " not in prefix:
                commands = [candidate for candidate in COMMANDS
                            if candidate.startswith(prefix)]
                if len(commands) == 1:
                    action = commands[0]
                    self.matches = [action + " " if action in ITEM_ACTIONS
                                    or action == "UNLOCK" else action]
        if state < len(self.matches):
            return self.matches[state]
        return None

    def __enter__(self):
        if readline is None or not sys.stdin.isatty() or not sys.stdout.isatty():
            print("Tip: run in a terminal to use command history and Tab completion.")
            return self
        self.old_completer = readline.get_completer()
        self.old_delimiters = readline.get_completer_delims()
        readline.set_completer_delims("")
        readline.set_completer(self.complete)
        backend = getattr(readline, "backend", "")
        if backend == "editline" or "libedit" in (readline.__doc__ or ""):
            readline.parse_and_bind("bind ^I rl_complete")
            readline.parse_and_bind("bind ^P ed-prev-history")
            readline.parse_and_bind("bind ^N ed-next-history")
        else:
            readline.parse_and_bind("tab: complete")
            readline.parse_and_bind('"\\e[A": previous-history')
            readline.parse_and_bind('"\\e[B": next-history')
        readline.set_auto_history(True)
        self.enabled = True
        return self

    def read(self, prompt):
        return input(prompt)

    def __exit__(self, exc_type, exc_value, traceback):
        if self.enabled:
            readline.set_completer(self.old_completer)
            readline.set_completer_delims(self.old_delimiters)
