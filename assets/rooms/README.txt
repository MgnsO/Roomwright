ROOM IMAGES

Replace outside.png, hallway.png, main_room.png or treasure_room.png with your
own PNG image, keeping the filename. For JPG/JPEG, use the actual .jpg or
.jpeg extension and update the corresponding image_path in games.py.
Restart the game to reload the files.
Alternatively, change room.image_path in games.py to point to a different PNG, JPG or JPEG.
Paths are relative to the project folder, not the current working directory.

Use landscape PNG or JPEG files, ideally 1536 x 1024 pixels. The GUI uses
Pillow to fit images without cropping or stretching and respects the EXIF
orientation of camera photos. Install dependencies with:
    python -m pip install -r requirements.txt
Images are illustrative room backgrounds, not a live depiction of item state.
The lantern/chair/rug may remain in the artwork after being moved in the game.
Dark rooms hide their images until there is light. Missing or unsupported
images show a message; gameplay continues. To have no picture, use None.

These four initial images were created with the built-in Imagegen tool.
See prompts.txt for the generation prompts.
