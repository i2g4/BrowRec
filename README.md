<p align="center"><img src="site/public/logo.svg" width="380" alt="BrowRec"></p>

# BrowRec

The December 2018 version of Rec Room, running in a web browser, on your own computer. It is the real old game turned into a web page. It is not a video stream and not a remake.

**The game itself is not in here.** This project only has the tools and fixes we wrote. You need your own copy of the old game to use them. Please don't ask for game files, and don't upload any here.

## The easy way

1. Get your own copy of the Rec Room build named exactly **`2018-12-07T02-26-17Z`**, without mods. Other builds don't work, also not the one that starts with 2018-12-06.
2. Download **`BrowRec-Tester.zip`** from the [newest release](https://github.com/i2g4/BrowRec/releases/latest).
3. Right-click it, choose **Extract All**, and pick a short folder, like `C:\BrowRec`.
4. Double-click **`Start BrowRec.bat`** and do what the window says.

It looks for your game copy, checks your PC, helps you get the right Unity, and turns the game into a web page. That takes 35 to 60 minutes on a fast PC, but only once. After that, the same file starts the game.

You need Windows 10 or 11, **16 GB of memory** and **15 GB of free space**. PCs with **8 GB** can try it too, but that is new: it takes a lot longer (maybe hours), needs **25 GB** of free space, and you really want an SSD.

## Set it up yourself

This does the same thing step by step.

Right now this makes the **Dorm Room** and the **Rec Center**, with the BrowRec name, logo and voice lines. The other rooms come later.

1. Get your own copy of the Rec Room build named exactly **`2018-12-07T02-26-17Z`**, without mods. Other builds don't work, also not the one that starts with 2018-12-06.
2. Download BrowRec: green **Code** button, then **Download ZIP**. Unzip it somewhere short, like `C:\BrowRec`.
3. Unzip the game into the folder `builds\2018`. It is right when `builds\2018\Recroom_Release_Data` exists.
4. Install **Unity 2018.1.5f1** with **WebGL Build Support** from [Unity's archive](https://unity.com/releases/editor/archive). Open it once, sign in with a free account, and close it.
5. Double-click **`Convert.bat`**. The first time it also gets the free tools it needs from their official pages. It took 35 to 60 minutes on a PC with an i5-14400F.
6. Double-click **`Play.bat`** to play alone. The game opens in your browser at http://localhost:8040.

## Play with others

This is a small test, so you need a code. You get one on the BrowRec Discord.

1. Double-click **`Start BrowRec.bat`** and choose 1, or use **`Play Online.bat`**. A page opens at http://localhost:8081.
2. Type your code and pick an @ name. Don't use your real name.
3. The page shows a number. Send it on Discord to the person who gave you the code. They let you in when it matches.

The code works once and only for you. After that your PC remembers you, in the file `online\key.txt`. Never give that file to anybody: whoever has it can play as you.

What goes over the internet: your moves, chat, clothes, photos and rooms go to the BrowRec server. The game files never do. There is no voice chat.

Is Unity in an unusual place? Make a text file named `unity.txt` next to `Convert.bat` with the folder in it.

If `Convert.bat` stops, it says why. Start it again and it goes on where it stopped. Close your browser and games while it works, because it needs a lot of memory.

## What works in the full version

- Dorm Room: mirror, clothes, watch menu, camera, bucket, whiteboard
- Rec Center
- Golden Trophy (the goblin quest)
- Disc Golf Lake
- Maker Pen and the old Sandbox Machine
- First person and third person view, mouse and keyboard

## What doesn't

- Rooms you didn't convert. The game says that the room does not exist, also when a friend is in one.
- No microphone and no VR.
- Phones: it starts, but runs out of memory.

## How it works

`Convert.bat` does steps 1 to 5 for you.

1. **Unpack.** AssetRipper turns your copy of the game into a Unity 2018.1.5f1 project.
2. **Rename.** `converter/rename.py` changes the old name and logo to BrowRec: 235 pictures, the 3D sign, the texts and 25 sounds. It also hangs a poster with the controls in the Rec Center. This always runs. `converter/brand` only has the differences and lists of cut points, so it does nothing without your own copy of the game.
3. **Fix the code.** `converter/code/patch.ps1` takes out thousands of junk functions and swaps the parts a browser can't do (Steam, threads, sockets, microphone) for our own ones in `converter/code/PortShim.cs`.
4. **Fix the graphics.** `converter/shaders` has new shaders for the web, Unity bakes the light again, and `converter/light.py` repairs what gets lost on the way.
5. **Build.** Unity builds the game, and the last step runs by itself, so it fits in 16 GB of RAM. On a PC with 8 GB, Windows uses the disk as extra memory. `converter/pack.py` makes the files for the page.
6. **Play.** `Play.bat` starts a small server that only your own PC can reach. It also plays the part of the old game servers. Then open http://localhost:8040.
7. **Play with others.** `Play Online.bat` starts `online/client.py`. It shows your own copy of the game too, and passes only the online things on to the BrowRec server.

There is more in [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md).

## What's in the folders

| Folder | What it is |
|---|---|
| `converter/` | Turns your copy of the game into a web build of the Dorm Room and the Rec Center |
| `online/` | The page for playing with others |
| `builds/` | Your copy of the game goes here |
| `tools/`, `unity-code/` | The workshop version of the same thing, for all rooms |
| `site/` | The web page and the small local server |
| `rename/` | The workshop scripts that made the BrowRec pictures and voice lines. You don't need to run them, `Convert.bat` does the rename by itself |

## Before you try it

This is a hobby project. The scripts in `tools/` and `rename/` are not a one-click install: they expect everything in `C:\RebornRec\port2018`. In the game from `Convert.bat`, the buttons for the other rooms only say that the room does not exist.

## Not official

BrowRec is a fan project. It is not made, approved or supported by Rec Room Inc. or Against Gravity. Rec Room and everything in it belongs to its owners.
