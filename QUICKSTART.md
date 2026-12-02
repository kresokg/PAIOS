# PAIOS quickstart

PAIOS is a local workspace and command-line tool for AI-assisted projects. You direct the work; AI agents only act on what you approve. This page gets you from a fresh clone to your first project. For the full picture, see [README.md](README.md) and [PAIOS_HANDBOOK.md](PAIOS_HANDBOOK.md).

## 1. Install

Requires Python 3.9+ and nothing else. On Windows, use `python` if `python3` isn't available.

```bash
git clone https://github.com/kresokg/PAIOS.git
cd PAIOS
python3 paios.py --version     # 7.0.0
python3 paios.py init          # create or repair the workspace
python3 paios.py doctor        # read-only health check
```

The workspace defaults to `~/workspace`. Set `PAIOS_WORKSPACE`, or put `--workspace PATH` before any command, to use another location. `init` never overwrites existing files. Keep the PAIOS code and your workspace separate, and back up the workspace, including its hidden `.paios/` folder.

Platform notes: [Linux](09-platform-guides/LINUX.md) · [Windows](09-platform-guides/WINDOWS.md) · [macOS](09-platform-guides/MACOS.md) · [Android](09-platform-guides/ANDROID.md) · [iOS/iPadOS](09-platform-guides/IOS.md) · [Cloud](09-platform-guides/CLOUD.md) · [Remote server](09-platform-guides/REMOTE_SERVER.md)

## 2. Open the dashboard

```bash
python3 paios.py dashboard
```

Open `http://127.0.0.1:8765/`. Keep the terminal running; Ctrl+C stops it. The dashboard is for you alone on this machine; don't expose it to a network. Everything it does is also available from the CLI. See the [dashboard user guide](19-dashboard/DASHBOARD_USER_GUIDE.md).

## 3. Connect your AI

Load [AGENTS.md](AGENTS.md) into your AI agent's context, then use [MASTER_INDEX.md](MASTER_INDEX.md) to load only the procedure a task needs. Notes for specific tools are in [10-ai-integrations](10-ai-integrations/). No AI provider is required by PAIOS itself.

A starting prompt:

> Apply PAIOS. Read AGENTS.md and MASTER_INDEX.md at the path I give you. Load the relevant procedure and the current project's instructions and status. Tell me which files you actually accessed and any limitations. Don't change existing projects until I authorize a specific task.

## 4. Start a project

```bash
python3 paios.py project new my-first-project
```

Then follow [first project](11-usage-guides/FIRST_PROJECT.md). Use the smallest template that fits, define acceptance criteria, then authorize the work and verify it.

To take an idea through the full production pipeline instead, follow the [factory quickstart](20-factory/QUICKSTART_V7.md).

## 5. End and resume

Before you stop, save a handoff with the actual changes, tests, blockers and next step (`python3 paios.py session --help`). Next time, export context with `python3 paios.py context` and give it to your agent. See [daily workflow](11-usage-guides/DAILY_WORKFLOW.md).

## 6. Go further

| To… | Read |
|---|---|
| Search your projects' knowledge | [Knowledge](13-knowledge/QUICKSTART_V3.md) · [Context](14-context/QUICKSTART_V31.md) |
| Add optional semantic search | [Semantic search](15-semantic/QUICKSTART_V32.md) |
| Reuse assets across projects | [Library](16-library/QUICKSTART_V33.md) |
| Automate repeated steps | [Workflows](17-workflows/QUICKSTART_V4.md) |
| Hand tasks to AI agents | [Agents](18-agents/QUICKSTART_V5.md) |
| Run an idea through production | [Factory](20-factory/QUICKSTART_V7.md) |

## Checklist

- [ ] `doctor` reports a healthy workspace, and the workspace is backed up.
- [ ] Your agent loaded AGENTS.md and the project's instructions.
- [ ] One small milestone has a clear deliverable and acceptance criteria.
- [ ] Results are verified, or clearly marked untested.
- [ ] Another session can resume from the handoff.
- [ ] No secrets, unauthorized uploads, writes or publications.
