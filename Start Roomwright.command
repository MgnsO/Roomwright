#!/bin/bash
# Start beside this file, regardless of Finder's current directory.
cd "$(dirname "$0")" || exit 1
for candidate in "$PWD/venv/bin/python" "$PWD/.venv/bin/python" /Library/Frameworks/Python.framework/Versions/Current/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 "$(command -v python3)"; do
    if [ -x "$candidate" ] && "$candidate" -B -c 'import tkinter' >/dev/null 2>&1; then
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
