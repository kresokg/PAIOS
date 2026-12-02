# PAIOS v3.3 quickstart: build a reusable library

Requires Python 3.9+ (Linux tested; Windows/macOS instructions are intended, not independently tested). No extra packages or AI keys for the library. Keep the distribution outside the managed workspace. Extract v3.3 separately, open its directory, and use `python3` on Linux/macOS or `py -3` on Windows. Commands below work in either shell when using single-line commands and the appropriate Python launcher.

## Setup or upgrade

```sh
python3 paios.py --version
python3 paios.py init
python3 paios.py doctor
```

Expected version: `3.3.0`. Default workspace is `~/workspace`; use `--workspace PATH` before the command to select another. For an existing workspace, stop all writers, back up canonical data and the library, then run `doctor`, `project list`, `library verify`. No project or knowledge schema conversion is required. Inspect `library/promoted/` before first use: this is a newly reserved namespace. Existing files there are not automatically adopted and are excluded from new global indexing unless committed in the library catalog. Move unrelated files out after review. If the previous index contains this namespace, refresh the approved scope. No automatic migration or reindexing occurs. Keep old software for rollback, but do not use old writers concurrently or use old indexers to process managed library files.

## First reviewed asset

Create two projects if these names are not already used:

```sh
python3 paios.py project new demo --template standard
python3 paios.py project new next-demo --template standard
```

Create `projects/demo/docs/collector-guide.md` in your workspace with a small self-authored, non-confidential example. For example, describe separating data acquisition from normalization, adding retries and testing the input schema. Register the source:

```sh
python3 paios.py asset register demo docs/collector-guide.md --kind knowledge --description "Collector design notes"
python3 paios.py library discover --project demo
```

Copy the returned asset ID (replace `ASSET_ID` in the next command with the actual ID, without angle brackets). Explicitly specify why the material is reusable, its licensing/permission basis, and any requirements. Values in this example are illustrative; do not claim ownership or testing you have not verified.

```sh
python3 paios.py library propose ASSET_ID --name collector-guide --description "Reusable collector design notes" --license "Self-authored; internal reuse authorized" --requirements "Adapt to each source; verify schema and tests"
```

Read the proposal and source in an editor. Check confidentiality, permission to reuse, accuracy, generality, dependencies, and test evidence. Copy the proposal's `id` and `sha256` (not the asset ID). A human should perform approval, not an unattended agent. The following commands record self-reported approval and then copy the exact reviewed bytes. Replace `ITEM_ID`, `SHA256` and the example notes with actual values.

```sh
python3 paios.py library approve ITEM_ID --sha256 SHA256 --reviewer "Owner" --notes "Reviewed source and permission; documentation only, tests not applicable"
python3 paios.py library promote ITEM_ID
python3 paios.py library verify
python3 paios.py library search collector
```

Reuse into the new project (file must not exist):

```sh
python3 paios.py library reuse ITEM_ID --project next-demo --path docs/collector-guide.md
python3 paios.py library show ITEM_ID
```

Review and adapt the copy; the library is not a package manager and does not execute or install code. Use `library show` to inspect source, version and reuse history. To update a version, edit a project source, propose again with the same name, then review and promote again. Older promoted versions remain intact. Duplicate content is refused.

## Make promoted text discoverable by the context engine

The library's own search works independently of the knowledge index, including code asset metadata. For Markdown/plain-text assets, refresh the explicitly authorized knowledge scope to include global directories, e.g.:

```sh
python3 paios.py knowledge index --project next-demo --global
python3 paios.py knowledge search collector
python3 paios.py context next-demo --task "Design a collector" --include-global
```

Important: `--global` covers all supported global directories, not only the managed library. The selected scope replaces the previous index scope. Review exclusions first. No model or network call is required. Use `--include-project` only when authorized. See the knowledge and context guides for scope control.

## Daily operating pattern

Discover registered assets -> generalize a copy in the source project if needed -> propose -> human review -> promote -> find and reuse -> test in the new project -> preserve lessons. Record a new version instead of modifying a promoted file. Back up `.paios/library.json`, the managed library and source projects. Use `library verify` to detect missing/tampered files or incomplete promotions, and never blindly delete or overwrite them.
