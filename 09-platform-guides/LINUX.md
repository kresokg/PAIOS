# Linux setup (including Ubuntu)

**PAIOS v1.1 | Documentation guide**

Requirements: a user account, file manager or shell, Markdown editor, and an optional AI coding agent. Git and unzip are optional; use your distribution's package manager if needed.

1. Download the v1.1 ZIP and extract with your file manager into a new staging directory.
2. Create your workspace using a POSIX shell:

```sh
for d in projects knowledge library templates content portfolio business archive; do
  mkdir -p "$HOME/workspace/$d"
done
```

3. Move the extracted `PAIOS` folder into the workspace and optionally rename to `ai-native-operating-system`. If that name exists, follow the upgrade procedure instead of overwriting. Typical path: `~/workspace/ai-native-operating-system/`.
4. Open your coding agent from the current project or workspace. Grant only necessary access. Do not use sudo for ordinary workspace operations.
5. For a terminal-only environment use any Markdown editor or `less`; use Git if desired. Distribution-specific package commands are not part of the core.

## Verify and operate
Open the extracted PAIOS directory and confirm `AGENTS.md`, `MASTER_INDEX.md` and `QUICKSTART.md` exist. Give the agent the actual path (not a path from another OS), or upload the files if it lacks access. Ask it to name the files it could read, report permissions, and propose a small test task without modifying existing projects. Follow [daily workflow](../11-usage-guides/DAILY_WORKFLOW.md). Store secrets outside the workspace and make a backup before migration.
