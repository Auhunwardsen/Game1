# Multi-PC AI Coordination & Handoff Rules (Game1 - Desktop Win64)
1. **Shared Drive:** The server share (\\tiroc\Game1-Share) is mapped as S:\ on all PCs (avoiding Aaron's local Z: SSD).
2. **File Locking:** Always check S:\TASKS.md and S:\locks\ before editing shared assets. Create <asset>.lock in S:\locks\ with your name and timestamp while editing, then delete it when finished.
3. **Branch Isolation:** Austin works on ustin/dev (G:\Projects\Game1). Aaron works on aron/dev (Z:\Projects\Game1). Server (	iroc) runs on main (D:\Game1). Never force-push main.
4. **Local vs. Server Agent Handoffs:**
   - **Local Agents** edit active branch code/Blueprints directly on the workstation.
   - **Server SSH Agents** run headless Blender (lender -b ... -P ...) and Unreal Win64 packaging (RunUAT.bat BuildCookRun -platform=Win64), outputting generated .fbx models to S:\builds\models\ and Win64 builds to S:\builds\win64\ to prevent Git binary conflicts.
5. **Desktop Win64 Only:** Target Windows x64 DirectX 12 only; do not add mobile or console target configs.
