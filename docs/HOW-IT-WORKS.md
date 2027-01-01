# How BrowRec works

These are the problems we ran into and how each one was solved. `Convert.bat` does all of this by itself for the Dorm Room, the Rec Center, Golden Trophy, Disc Golf Lake, the Maker Room, the empty dorm and Spotlight, in the folder `work`. The text below is about the workshop version for all rooms, with folders inside `C:\RebornRec\port2018`.

## Folders and programs you need

- `game/`: your own copy of the December 2018 build. It is only read, never changed.
- `ripped/ExportedProject`: the Unity project AssetRipper makes from it.
- `Unity/`: Unity 2018.1.5f1 with WebGL support.
- Mono.Cecil (changes the game's code), UnityPy, numpy and Pillow (Python), ffmpeg (sounds).

`unity-code/PortShim.cs` goes in `Assets/PortShim/`, and also in `port_src/`. `unity-code/Port.cs` goes in `Assets/Editor/`.

## The code

- The game's code was scrambled and stuffed with about 206,000 junk functions. `Prune.cs` removes them, and `Reach.cs` keeps only the code the built rooms can use.
- `Hooks.cs` connects the game to `PortShim.cs`, which replaces what a browser can't do: sockets, threads, Steam and the microphone.
- The changed DLL is named `RecRoomCode.dll`, because Unity keeps the name `Assembly-CSharp` for itself.
- The start order of 39 scripts gets lost when unpacking. Without it the player never loads. `Port.cs` puts it back from `tools/order.txt`, a list you make from your own copy (number|script name|order).
- With null checks on, a missing object gives a normal error instead of stopping the page.

## Building with 16 GB of RAM

Unity runs out of memory in its last step. `full.ps1` lets it work until then, closes it, and runs that step alone (`link.ps1`, `wasm.ps1`).

## Pictures and light

- Shaders can't be unpacked, so `shaders.py` writes new ones with the same names and settings.
- The theater ceiling in the Rec Center sits inside an invisible glowing box, so its baked light came out as blocks. `PortCeil.cs` finds that ceiling in the light picture and makes it smooth.
- Browsers can't calculate live bounced light, so everything in the shade was black. `light.py` fills it in from each room's own colors.
- `pack.py` also fixes a Unity bug that loaded some squashed pictures the wrong way.

## The server

`site/serve.py` only answers pages on your own PC. It gives the game the answers the old servers used to give, such as your name, rooms and settings. Everything is saved in one small file. Buttons for old websites open copies in the Wayback Machine.

## Playing with others

- The old game talked to a company's servers for everything live. Those are never contacted. The page opens its own line to the BrowRec server (`BrowNet.jslib`, `PortSocket` in `PortShim.cs`), and that server speaks the old language.
- `online/client.py` runs on your PC. It shows your own copy of the game and passes the online questions on. Your key stays in a file on your PC and never goes into the page.
- `rooms.txt` next to the built game says which rooms your copy has. `client.py` refuses the others before the server hears about it, so the game says that the room does not exist instead of getting stuck.

## The new name

- `browface.py`, `browword.py` and `browroom.py` find the old logo in the pictures by its shape, clean it away and draw the BrowRec one in the same colors.
- `tall.py` finds the logos that search misses: a little taller than wide, very small, or turned like the one on the Store bag. `browbag.py`, `browpistol.py`, `browball.py` and `browgun.py` repair the pictures it found. `browquad.py` does the turned and slanted ones, `browrest.py`, `browbump.py` and `browgift.py` the bump and shine maps, `browwindow.py` the castle window.
- The letters RR (Rec Room) are BR now: `browbanner.py` for the mirrored letters on the castle banners, `browbr.py` and `browlux.py` for the fancy pattern. `findrr.py` looks for more of them.
- `swaptex.py` puts changed pictures straight into a finished build, so Unity does not have to run again.
- `brow3d.py` rebuilds the big 3D sign above the merch booth from the same drawing. `meshfile.py` reads and writes the 3D models. `brow3dlight.py` repairs its light.
- `browtext.py` changes the written texts, and `Hooks.cs` the ones inside the code.
- `browvoice.py` puts "BrowRec" into the voice lines.
- Room names like Rec Center stay the same.
