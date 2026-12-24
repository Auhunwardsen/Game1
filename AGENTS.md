# Multi-PC AI Coordination, Game Structure & Token-Saving Rules (Game1 - Desktop Win64)

## 1. Shared Drive, Locks & Branch Isolation
1. **Shared Drive:** The server share (`\\192.168.1.18\Game1-Share`) is mapped as `S:\` on all PCs (avoiding Aaron's local `Z:` SSD).
2. **File Locking:** Always check `S:\TASKS.md` and `S:\locks\` before editing shared assets or systems. Create `<asset-or-system>.lock` in `S:\locks\` with your name and timestamp while editing, then delete it when finished.
3. **Branch Isolation:**
   - Austin works on `austin/dev` (`G:\Projects\Game1`)
   - Aaron works on `aaron/dev` (`Z:\Projects\Game1`)
   - Server (`tiroc`) runs on `main` (`D:\Game1`)
   - Cloud Claude sessions work on `claude/*` branches and open pull requests into `main`. They cannot reach `S:\`, so check locks before merging their changes to shared assets.
   - Never force-push `main`.
4. **Local vs. Server Agent Handoffs:**
   - **Local Agents** edit active branch code/Blueprints directly on the workstation.
   - **Server SSH Agents** (`ssh game1-server`) run headless Blender (`blender -b ... -P ...`) and Unreal Win64 packaging (`RunUAT.bat BuildCookRun -platform=Win64`), outputting generated `.fbx` models to `S:\builds\models\` and Win64 builds to `S:\builds\win64\` to prevent Git binary conflicts.

## 2. Token & Credit Conservation (Strict)
- **No Whole-File Rewrites:** Output targeted search/replace diffs or only the modified function with 3 lines of context. Never print full files unless creating a brand-new file.
- **No Blind Scanning:** Read `REPO-MAP.md` first. Never scan `Content/`, `Saved/`, `Intermediate/`, or `Binaries/`. Read only specific line ranges needed.
- **Terse Replies:** Skip intros, summaries, and explanations unless asked. Reply with code diffs, commands, or a 1-sentence status.
- **Filtered Logs Only:** Read only `errors-*.log` in `S:\logs\`; never load raw compiler output into context.
- **One Task Per Chat:** After completing a task in `S:\TASKS.md`, tell the user to start a fresh chat session so context does not snowball.

## 3. Desktop Win64 Only & Game Organization
- **Target Platform:** Windows x64 (`Win64`) DirectX 12 SM6 only (Mouse/Keyboard + Gamepad via Enhanced Input). Do not add mobile or console target configs.
- **Folder Structure:**
  - `Source/Game1/<Feature>/`: Modular C++ classes (`Player/`, `UI/`, `Systems/`). Prefix classes (`A`, `U`, `F`).
  - `Content/<Feature>/`: UE5 assets grouped by system (`Blueprints/`, `Maps/`, `Meshes/`, `Materials/`). Prefix assets (`BP_`, `WBP_`, `SM_`, `SK_`, `M_`, `T_`).
  - `ArtSource/`: Raw Blender `.blend` files (`Characters/`, `Environment/`, `Props/`)—never inside `Content/`.
  - `Tools/`: Python automation scripts for Blender exports and build helpers.
- **Maintain `REPO-MAP.md`:** Append a 1-line summary to `REPO-MAP.md` whenever creating a new C++ class or Python script.

## 4. Pull Requests, Checks & Main Branch Protection
- **Never push to `main`.** Every change, including rule syncs from `S:\`, goes on your own branch and into `main` through a pull request. Never delete `main`, `austin/dev` or `aaron/dev`.
- **Checks:** `.github/workflows/repo-checks.yml` runs `Tools/check_repo.py` on each pull request as the check `repo-checks`. Run `python Tools/check_repo.py` after staging and before pushing. Fix what it reports; never weaken or skip the check to get it green.
- **Auto-merge is opt-in per pull request.** `repo-checks` does not compile the project. Turn auto-merge on only for changes that need no Unreal build (docs, rules, scripts). C++, `.uproject`, `Config/` or asset changes need a local Unreal build first; say in the pull request whether that was done.
- **Merge method:** Use a merge commit, not squash, for `austin/dev` and `aaron/dev`, so those long-lived branches do not conflict with `main` later. Then merge `main` back into them.
- **Planned, not set up: full Unreal build check.** It will run on one of our own PCs as a self-hosted GitHub runner, once there is real gameplay code. Do not register a self-hosted runner while the repo is public: a stranger's pull request could run code on that PC.
- **If the repo goes private on GitHub's free plan,** rulesets and auto-merge stop working (they need GitHub Pro). Keep following these rules by hand.
