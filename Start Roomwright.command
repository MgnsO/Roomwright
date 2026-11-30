#!/bin/bash
# Start beside this file, regardless of Finder's current directory.
cd "$(dirname "$0")" || exit 1
for candidate in "$PWD/venv/bin/python" "$PWD/.venv/bin/python" /Library/Frameworks/Python.framework/Versions/Current/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 "$(command -v python3)"; do
    if [ -x "$candidate" ] && "$candidate" -B -c 'import tkinter' >/dev/null 2>&1; then
        if ! "$candidate" -B -c 'from PIL import Image, ImageTk' >/dev/null 2>&1; then
            printf '\nThe image library Pillow is missing. Run this in the project terminal:\n'
            printf '"%s" -m pip install -r requirements.txt\n' "$candidate"
            read -r -p "Press Enter to close. "
            exit 1
        fi
        "$candidate" -B gui.py
        result=$?
        if [ "$result" -ne 0 ]; then
            printf '\nRoomwright could not start. See the error above.\n'
            read -r -p "Press Enter to close. "
        fi
        exit "$result"
    fi
done
printf 'No Python installation with Tkinter was found. Install Python from python.org and try again.\n'
read -r -p "Press Enter to close. "
exit 1
