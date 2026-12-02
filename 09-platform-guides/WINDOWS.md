# Windows setup

**PAIOS v1.1 | Documentation guide**

Requirements: Windows user account, File Explorer, text editor, optional PowerShell and supported AI tool. WSL is optional, not required.

1. In File Explorer, extract the ZIP into a fresh staging directory (Extract All).
2. Create the workspace in PowerShell:

```powershell
$workspace = Join-Path $HOME 'workspace'
'projects','knowledge','library','templates','content','portfolio','business','archive' | ForEach-Object {
  New-Item -ItemType Directory -Path (Join-Path $workspace $_) -Force | Out-Null
}
```

3. Move the extracted PAIOS folder to `$HOME\workspace\ai-native-operating-system` using Explorer, only if the destination does not exist. Otherwise use the upgrade procedure. Resolve the actual path with `Get-Item`.
4. Open the project in your editor or agent. Use PowerShell commands in PowerShell, not Bash syntax. If using WSL, choose a Linux-side workspace or a Windows-side workspace deliberately; avoid mixing environments and duplicating state. Linux paths and Windows paths are not interchangeable.
5. Use portable names (no case-only distinctions or reserved device names). Keep line endings consistent with existing repository conventions. Do not change execution policy merely to use Markdown.

## Verify and operate
Open the extracted PAIOS directory and confirm `AGENTS.md`, `MASTER_INDEX.md` and `QUICKSTART.md` exist. Give the agent the actual path (not a path from another OS), or upload the files if it lacks access. Ask it to name the files it could read, report permissions, and propose a small test task without modifying existing projects. Follow [daily workflow](../11-usage-guides/DAILY_WORKFLOW.md). Store secrets outside the workspace and make a backup before migration.
