"""A small window around the existing Roomwright game rules."""
from contextlib import redirect_stdout
from io import StringIO
from os.path import commonprefix
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageOps, ImageTk

from TwoRoomGame import handle_command, can_see, show_room
from games import the_two_room_cootage
from command_input import command_suggestions, COMMANDS, ITEM_ACTIONS


class GameWindow:
    def __init__(self, root):
        self.root = root
        root.title("Roomwright — The cottage")
        root.geometry("900x850")
        root.minsize(560, 620)
        frame = ttk.Frame(root, padding=16)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)
        self.help_window = None
        header = ttk.Frame(frame)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(header, text="ROOMWRIGHT", font=("Helvetica", 19, "bold")).pack(side="left")
        ttk.Button(header, text="New game", command=self.new_game).pack(side="right")
        ttk.Button(header, text="Help", command=self.show_help).pack(side="right", padx=8)
        self.image_source = None
        self.image_display = None
        self.image_key = None
        self.image_area = tk.Canvas(frame, height=260, background="#111820", highlightthickness=0)
        self.image_area.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self.image_area.bind("<Configure>", self.draw_room_image)
        self.output = ScrolledText(frame, wrap="word", state="disabled", font=("Helvetica", 14),
                                   background="#17202a", foreground="#f0eadc",
                                   padx=16, pady=14, spacing3=6)
        self.output.grid(row=2, column=0, sticky="nsew")
        self.output.tag_configure("command", foreground="#e8b866")
        ttk.Label(frame, text="Enter: send    ↑ / ↓: history    Tab: complete", padding=(0, 10)).grid(row=3, column=0, sticky="w")
        bottom = ttk.Frame(frame)
        bottom.grid(row=4, column=0, sticky="ew")
        self.entry = ttk.Entry(bottom, font=("Helvetica", 14))
        self.entry.pack(side="left", fill="x", expand=True)
        self.send = ttk.Button(bottom, text="Send", command=self.submit)
        self.send.pack(side="right", padx=(10, 0))
        self.entry.bind("<Return>", self.submit)
        self.entry.bind("<Up>", lambda event: self.browse_history(-1))
        self.entry.bind("<Down>", lambda event: self.browse_history(1))
        self.entry.bind("<Tab>", self.complete)
        self.new_game()

    def update_room_image(self):
        room = self.player.current_room
        visible = can_see(self.player)
        key = (room.coordinate, room.image_path, visible)
        if key == self.image_key:
            return
        self.image_key = key
        self.image_source = None
        self.image_message = "It is pitch black." if not visible else "No room image available."
        if visible and room.image_path:
            path = Path(room.image_path)
            if not path.is_absolute():
                path = Path(__file__).parent / path
            try:
                with Image.open(path) as source:
                    self.image_source = ImageOps.exif_transpose(source).convert("RGBA")
            except (tk.TclError, OSError, ValueError, Image.DecompressionBombError):
                self.image_message = "Room image could not be loaded."
        self.draw_room_image()

    def draw_room_image(self, event=None):
        self.image_area.delete("all")
        width = max(1, self.image_area.winfo_width())
        height = max(1, self.image_area.winfo_height())
        if self.image_source is None:
            self.image_display = None
            self.image_area.create_text(width / 2, height / 2,
                                        text=getattr(self, "image_message", ""),
                                        fill="#cfc6b5", font=("Helvetica", 14))
            return
        # Fit without cropping or stretching, preserving the original image.
        preview = ImageOps.contain(self.image_source, (width, height), Image.Resampling.LANCZOS)
        self.image_display = ImageTk.PhotoImage(preview, master=self.root)
        self.image_area.create_image(width / 2, height / 2, image=self.image_display)

    def show_help(self):
        if self.help_window is not None and self.help_window.winfo_exists():
            self.help_window.lift()
            return
        window = tk.Toplevel(self.root)
        self.help_window = window
        window.title("Roomwright — Help")
        window.geometry("680x540")
        window.minsize(420, 300)
        window.transient(self.root)
        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)
        text = ScrolledText(window, wrap="word", font=("Helvetica", 13), padx=12, pady=12)
        text.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        try:
            help_text = Path(__file__).with_name("help.txt").read_text(encoding="utf-8")
        except OSError:
            help_text = "The help file could not be opened."
        text.insert("1.0", help_text)
        text.configure(state="disabled")
        ttk.Button(window, text="Back to game", command=self.close_help).grid(row=1, column=0, pady=(0, 12))
        window.protocol("WM_DELETE_WINDOW", self.close_help)
        window.bind("<Escape>", lambda event: self.close_help())

    def close_help(self):
        if self.help_window is not None and self.help_window.winfo_exists():
            self.help_window.destroy()
        self.help_window = None
        self.root.lift()
        self.entry.focus_set()

    def write(self, text, tag=None):
        self.output.configure(state="normal")
        self.output.insert("end", text, tag or ())
        self.output.configure(state="disabled")
        self.output.see("end")

    def capture(self, function, *args):
        # The existing rules print text; this adapter sends it to the window.
        buffer = StringIO()
        with redirect_stdout(buffer):
            result = function(*args)
        self.write(buffer.getvalue())
        return result

    def new_game(self):
        self.player, self.world = the_two_room_cootage()
        self.history = []
        self.history_index = 0
        self.draft = ""
        self.running = True
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")
        self.entry.configure(state="normal")
        self.send.configure(state="normal")
        self.set_entry("")
        self.write("The cottage\nType HELP for commands.\n\n")
        self.capture(show_room, self.player)
        self.image_key = None
        self.update_room_image()
        self.root.after_idle(self.entry.focus_set)

    def set_entry(self, text):
        self.entry.delete(0, "end")
        self.entry.insert(0, text)
        self.entry.icursor("end")

    def submit(self, command=None):
        if not self.running:
            return "break"
        # Tk passes an event on Enter; buttons can pass a command string.
        text = command if isinstance(command, str) else self.entry.get()
        text = text.strip()
        if not text:
            return "break"
        if text.upper() == "HELP":
            self.show_help()
            return "break"
        self.history.append(text)
        self.history_index = len(self.history)
        self.draft = ""
        self.set_entry("")
        self.write("\n> " + text + "\n", "command")
        self.running = self.capture(handle_command, self.player, self.world, text)
        self.update_room_image()
        if not self.running:
            self.write("\nGame ended. Choose New game to play again.\n")
            self.entry.configure(state="disabled")
            self.send.configure(state="disabled")
        else:
            self.entry.focus_set()
        return "break"

    def browse_history(self, direction):
        if self.running and self.history:
            if self.history_index == len(self.history):
                self.draft = self.entry.get()
            self.history_index = max(0, min(len(self.history), self.history_index + direction))
            text = self.draft if self.history_index == len(self.history) else self.history[self.history_index]
            self.set_entry(text)
        return "break"

    def complete(self, event=None):
        if not self.running:
            return "break"
        prefix = self.entry.get().upper()
        matches = [candidate for candidate in command_suggestions(self.player, self.world, can_see)
                   if candidate.startswith(prefix)]
        if prefix and " " not in prefix:
            actions = [action for action in COMMANDS if action.startswith(prefix)]
            if len(actions) == 1:
                action = actions[0]
                self.set_entry(action + " " if action in ITEM_ACTIONS or action == "UNLOCK" else action)
                return "break"
        if matches:
            self.set_entry(commonprefix(matches))
            if len(matches) > 1:
                self.write("\nSuggestions: " + ", ".join(matches) + "\n")
        else:
            self.root.bell()
        return "break"


def main():
    root = tk.Tk()
    GameWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
