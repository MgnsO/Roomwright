def printworld(world):
    # Highest row is north, so print it at the top of the map.
    coordinates = list(world.rooms)
    levels = sorted({coordinate[2] for coordinate in coordinates})
    rows = sorted({coordinate[0] for coordinate in coordinates}, reverse=True)
    columns = sorted({coordinate[1] for coordinate in coordinates})
    for level in levels:
        print(f"Level {level}")
        for row in rows:
            graphics = []
            for column in columns:
                room = world.get_room(level, row, column)
                if room is None:
                    graphics.append([" " * 14] * 7)
                    continue
                top = "------  ------" if 1 in room.openings else "--------------"
                bottom = "------  ------" if 3 in room.openings else "--------------"
                left = " " if 4 in room.openings else "|"
                right = " " if 2 in room.openings else "|"
                graphics.append([top, "|            |", "|            |",
                                 left + "            " + right,
                                 "|            |", "|            |", bottom])
            for line_number in range(7):
                print("  ".join(graphic[line_number] for graphic in graphics))
        print()
