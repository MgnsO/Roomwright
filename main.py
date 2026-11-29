from world import World
from worlbuilder import printworld


def main():
    # Skapa en våning med två rader och tre kolumner.
    world = World("Roomwright testvärld")
    world.create_world(rows=2, columns=3, levels=1)

    # Beskriv två rum som ligger bredvid varandra.
    world.define_room(
        level=0, row=0, column=0, openings=[2], name="Hallen",
        description="Du står i en hall. En dörr leder österut till biblioteket.",
    )
    world.define_room(
        level=0, row=0, column=1,openings= [4],name="Biblioteket",
        description="Du står i biblioteket. En dörr leder västerut till hallen.",
    )



    print(world.name)
    printworld(world)

    # Visa information och prova befintliga och saknade dörrar.
    for column in range(3):
        room = world.get_room(level=0, row=0, column=column)
        print(f"\n{room.name} – koordinat {room.coordinate}")
        room.print_room_setting()


        for command in ("S", "W", "N", "E", " e ", "X"):
            print(f"Kommando: {command!r}")
            world.open_door(command, room)

    # Kontrollera även ett rum utan öppningar.
    print("\nRum utan öppningar:")
    world.open_door("N", world.get_room(level=0, row=1, column=2))


if __name__ == "__main__":
    main()
