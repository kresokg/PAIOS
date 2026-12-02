# macOS setup

**PAIOS v1.1 | Documentation guide**

Requirements: Finder, a Markdown/text editor and optional terminal or coding agent. No Homebrew or admin rights required for the documentation system.

1. Download and extract the ZIP using Finder/Archive Utility into a fresh directory.
2. In Terminal (zsh or POSIX shell):

```sh
for d in projects knowledge library templates content portfolio business archive; do
  mkdir -p "$HOME/workspace/$d"
done
```

3. Move PAIOS using Finder to `~/workspace/ai-native-operating-system/` if the destination is absent. If it exists, stage and compare versions. Do not reuse the Linux-only `mv -T` option.
4. Open the agent or editor in the current project. macOS may require explicit file-access permission; approve only the scope needed. Use Git if installed, otherwise work directly with Markdown.
5. Avoid case-only filenames even if your disk supports them. Confirm the actual root if using iCloud Drive or another sync folder.

## Verify and operate
Open the extracted PAIOS directory and confirm `AGENTS.md`, `MASTER_INDEX.md` and `QUICKSTART.md` exist. Give the agent the actual path (not a path from another OS), or upload the files if it lacks access. Ask it to name the files it could read, report permissions, and propose a small test task without modifying existing projects. Follow [daily workflow](../11-usage-guides/DAILY_WORKFLOW.md). Store secrets outside the workspace and make a backup before migration.
