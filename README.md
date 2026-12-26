<p align="center"><img src="site/public/logo.svg" width="380" alt="BrowRec"></p>

# BrowRec

The December 2018 version of Rec Room, running in a web browser, on your own computer. It is the real old game turned into a web page. It is not a video stream and not a remake.

**The game itself is not in here.** This project only has the tools and fixes we wrote. You need your own copy of the old game to use them. Please don't ask for game files, and don't upload any here.

## Set it up

You need a Windows PC with **16 GB of memory** and about **12 GB of free space**. Right now this makes the **Dorm Room**. The other rooms come later.

1. Get your own copy of the Rec Room build of **6 December 2018**. Other builds don't work.
2. Download BrowRec: green **Code** button, then **Download ZIP**. Unzip it somewhere short, like `C:\BrowRec`.
3. Unzip the game into the folder `builds\2018`. It is right when `builds\2018\Recroom_Release_Data` exists.
4. Install **Unity 2018.1.5f1** with **WebGL Build Support** from [Unity's archive](https://unity.com/releases/editor/archive). Open it once, sign in with a free account, and close it.
5. Double-click **`Convert.bat`**. The first time it also gets the free tools it needs from their official pages. It took a bit under 50 minutes on a PC with an i5-14400F.
6. Double-click **`Play.bat`**. The game opens in your browser at http://localhost:8040.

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

- No other players. It runs alone on your PC, there are no online servers.
- No microphone and no VR.
- Phones: it starts, but runs out of memory.

## How it works

`Convert.bat` does steps 1 to 4 for you.

1. **Unpack.** AssetRipper turns your copy of the game into a Unity 2018.1.5f1 project.
2. **Fix the code.** `converter/code/patch.ps1` takes out thousands of junk functions and swaps the parts a browser can't do (Steam, threads, sockets, microphone) for our own ones in `converter/code/PortShim.cs`.
3. **Fix the graphics.** `converter/shaders` has new shaders for the web, Unity bakes the light again, and `converter/light.py` repairs what gets lost on the way.
4. **Build.** Unity builds the game, and the last step runs by itself, so it fits in 16 GB of RAM. `converter/pack.py` makes the files for the page.
5. **Play.** `Play.bat` starts a small server that only your own PC can reach. It also plays the part of the old game servers. Then open http://localhost:8040.

There is more in [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md).

## What's in the folders

| Folder | What it is |
|---|---|
| `converter/` | Turns your copy of the game into a web build of the Dorm Room |
| `builds/` | Your copy of the game goes here |
| `tools/`, `unity-code/` | The workshop version of the same thing, for all rooms |
| `site/` | The web page and the small local server |
| `rename/` | Swaps the old name and logo for BrowRec in pictures, texts and voice lines |

## Before you try it

This is a hobby project. The scripts in `tools/` and `rename/` are not a one-click install: they expect everything in `C:\RebornRec\port2018`. The Dorm Room from `Convert.bat` still has the old name and logo in its pictures, and the Rec Center button only says that the room does not exist.

## Not official

BrowRec is a fan project. It is not made, approved or supported by Rec Room Inc. or Against Gravity. Rec Room and everything in it belongs to its owners.
