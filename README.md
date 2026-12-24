# Game1

Unreal Engine 5 C++ project for Windows (Win64, DirectX 12). The kind of game is not decided yet.

## Set up a PC
1. Install Unreal Engine (version is `EngineAssociation` in `Game1.uproject`), Visual Studio with the "Game development with C++" workload, Git and Git LFS.
2. Run `git lfs install`, then clone the repo and check out your branch (`austin/dev` or `aaron/dev`).
3. Map `\\192.168.1.18\Game1-Share` as `S:`.
4. Open `Game1.uproject` and accept the prompt to build the `Game1` module.

## Day to day
1. Merge `main` into your branch before you start.
2. Pick a task in `S:\TASKS.md` and lock shared assets in `S:\locks\`.
3. Commit to your own branch, then open a pull request into `main`.

Agent rules are in `CLAUDE.md` and `AGENTS.md` (keep them identical). The folder index is `REPO-MAP.md`.
