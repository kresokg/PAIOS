# PAIOS v3.2 quickstart — optional semantic intelligence

PAIOS 3.2.0 adds embedding-based similarity search, hybrid retrieval, related records and an evaluation utility. The default CLI and keyword context still work with Python 3.9+ and the standard library only. Learned semantic retrieval requires a compatible embedding model. No model weights, API subscription or optional Python packages are included. Linux/Python 3.13 is the tested environment.

## Install or upgrade

1. Stop PAIOS processes. Back up your workspace including hidden `.paios` metadata, knowledge index, and customized instructions. Extract the complete ZIP into a new directory. Do not overwrite your project directories.
2. In the extracted `PAIOS/` folder, run `python3 paios.py --version` (expected `3.2.0`) and `python3 paios.py --help`. On Windows use `py -3` or your installed Python executable.
3. For an existing workspace: `python3 paios.py --workspace ~/workspace doctor` and `python3 paios.py --workspace ~/workspace project list`. Substitute your actual location. No v3.1 metadata/index migration is required. Fresh workspace: `python3 paios.py init`.
4. Check `python3 paios.py knowledge status` and `python3 paios.py semantic status`. The latter reports `exists: false` until you explicitly build a cache. `--workspace PATH` comes before the command; examples use the default `~/workspace`.

## Start with the existing offline keyword engine

If `demo` is not already registered, run:

```bash
python3 paios.py project new demo --template standard
```

Create `~/workspace/projects/demo/docs/architecture.md` using your editor. For example, write a note about using SQLite to persist tasks. Choose the approved indexing scope:

```bash
python3 paios.py knowledge index --project demo
python3 paios.py knowledge search "SQLite"
python3 paios.py context demo --task "Design task persistence"
```

These commands never call an embedding provider. The semantic engine is optional; use it only if keyword retrieval is insufficient.

## Option A: trusted local embedding model

Install the optional Sentence Transformers package into a dedicated Python environment, and obtain a compatible sentence-embedding model from a trusted source yourself. PAIOS does not download the model or install packages. Installing packages and acquiring weights may require internet access; inference is configured for local files and CPU. Use an isolated, trusted environment. Example setup on Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install sentence-transformers
```

See the [provider guide](EMBEDDING_PROVIDERS.md) for Windows activation, model constraints and safety. Replace `/absolute/path/to/model` with the actual existing model directory. Use a user-chosen immutable revision label; change it if weights, tokenizer, prompts or package behavior change.

```bash
python paios.py semantic build --project demo \
  --provider local --model /absolute/path/to/model --revision model-v1
python paios.py semantic search "durable job storage" --project demo \
  --provider local --model /absolute/path/to/model --revision model-v1
python paios.py context demo --task "Design durable job storage" \
  --retrieval hybrid --provider local --model /absolute/path/to/model \
  --revision model-v1 --budget 12000
```

If the model/package is unavailable, continue with `knowledge search` and default `context`. There is no silent download or fallback to an external provider.

## Option B: compatible HTTP embedding service

Run or obtain access to a trusted embeddings service that implements the OpenAI-style JSON contract described in the [provider guide](EMBEDDING_PROVIDERS.md). The following URL and model identifier are examples, not a bundled server. A local service may still relay requests externally; verify its behavior. Explicit consent is required for every HTTP command, even loopback. Review the approved source scope, endpoint, terms, cost and confidentiality first. Set `PAIOS_EMBEDDING_API_KEY` securely in the environment only if the endpoint requires a bearer token. Do not put keys in command arguments or project files.

```bash
python3 paios.py semantic build --project demo --provider http \
  --endpoint http://127.0.0.1:8000/v1/embeddings --model YOUR_MODEL_ID \
  --revision model-v1 --allow-network
python3 paios.py semantic search "durable job storage" --project demo \
  --provider http --endpoint http://127.0.0.1:8000/v1/embeddings \
  --model YOUR_MODEL_ID --revision model-v1 --allow-network
```

For remote services use HTTPS. The build transmits selected verified document chunks and asset descriptions not already cached; search/context/evaluate transmit queries. Charges and provider retention may apply. Related-record lookup uses cached vectors only.

## Maintain the cache

- Refresh the existing authorized knowledge scope after edits, then run `semantic build` again with the same model identity and approved scope. Unchanged vectors are reused. Build scope replaces the previous vector-cache scope; `--all` means the *current knowledge index scope*.
- `semantic status` reports cached model identity, scope and counts. Use `semantic related RECORD_ID --project demo` with a returned record ID to find related records without contacting a model.
- `semantic clear` removes only the derived vector cache. Clear or rebuild after shrinking scope or removing sensitive information; the keyword index and backups may separately contain sensitive data. This is not secure erasure.
- `semantic build ... --rebuild` bypasses an old or corrupted vector cache, after backup. Do not delete the knowledge index to fix a vector-cache problem.
- Stop competing processes before upgrade or rollback. Older v3.1 can use the same canonical files and keyword index; it ignores the new cache. Keep a backup and do not mix runtime writers.

Read [semantic CLI](SEMANTIC_CLI.md), [architecture and privacy](SEMANTIC_ARCHITECTURE.md), and [evaluation and AI workflow](SEMANTIC_EVALUATION.md) before wider adoption.
