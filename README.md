<p align="center"><img src="site/public/logo.svg" width="380" alt="BrowRec"></p>

# BrowRec

The December 2018 version of Rec Room, running in a web browser, on your own computer. It is the real old game turned into a web page. It is not a video stream and not a remake.

**The game itself is not in here.** This project only has the tools and fixes we wrote. You need your own copy of the old game to use them. Please don't ask for game files, and don't upload any here.

## What works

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

1. **Unpack.** AssetRipper turns your copy of the game into a Unity 2018.1.5f1 project.
2. **Fix the code.** `tools/patch.ps1` takes out thousands of junk functions and swaps the parts a browser can't do (Steam, threads, sockets, microphone) for our own ones in `unity-code/PortShim.cs`.
3. **Fix the graphics.** `tools/shaders.py` writes new shaders for the web, `tools/light.py` fills in light that browsers can't calculate.
4. **Build.** `tools/full.ps1` runs Unity and then the last step by itself, so it fits in 16 GB of RAM. `tools/pack.py` makes the files for the page.
5. **Play.** `python site/serve.py` starts a small server that only your own PC can reach. It also plays the part of the old game servers. Then open http://localhost:8040.

There is more in [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md).

## What's in the folders

| Folder | What it is |
|---|---|
| `tools/` | Turns the game into a web build |
| `unity-code/` | Our code that goes inside the Unity project |
| `site/` | The web page and the small local server |
| `rename/` | Swaps the old name and logo for BrowRec in pictures, texts and voice lines |

## Before you try it

This is a hobby project and not a one-click install. The tools expect everything in `C:\RebornRec\port2018`, and a few of them need changes if your folders are different.

## Not official

BrowRec is a fan project. It is not made, approved or supported by Rec Room Inc. or Against Gravity. Rec Room and everything in it belongs to its owners.
