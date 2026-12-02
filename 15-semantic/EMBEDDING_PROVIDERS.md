# Optional embedding providers

The embedding adapter contract accepts a bounded batch of strings and returns one equal-dimension finite numeric vector per string in input order. PAIOS normalizes vectors and validates dimensionality and count. Vectors are compared using cosine similarity. Different model identities cannot be mixed in one cache. The identity records provider, model identifier or absolute local directory, user-managed revision, chunker version and HTTP endpoint if used. A revision label is not an automatically verified model checksum; use immutable local model snapshots or stable service revisions and change the label when anything affecting output changes.

## Local adapter

`--provider local --model PATH --revision LABEL`

The local model path must already be a directory. PAIOS loads it with Sentence Transformers `local_files_only=True`, `trust_remote_code=False`, CPU and batched `encode`. It does not import the optional package until an embedding is needed. It uses ordinary text encoding, not provider-specific instruction prefixes; select a compatible symmetric sentence-embedding model. Models that require query/document prefixes or custom remote code are not supported in this initial adapter. Review model license, files, serialization format and dependencies; run only trusted packages/models, preferably isolated from sensitive files and with network disabled if strict offline enforcement is needed. These flags are not a sandbox or proof that arbitrary third-party code cannot make requests. Model token limits may truncate inputs; select a suitable model and evaluate actual results.

Linux/macOS setup example: `python3 -m venv .venv`, `source .venv/bin/activate`, then `python -m pip install sentence-transformers`. Windows PowerShell: `py -3 -m venv .venv`, then `.venv\Scripts\python.exe -m pip install sentence-transformers`; use that interpreter for PAIOS. You can avoid activating the environment by using its full interpreter path. Check package/model compatibility with your Python version. No optional package/version was installed in the release build environment; real model inference must be validated on your machine.

Official API reference: https://www.sbert.net/docs/package_reference/sentence_transformer/model.html

## HTTP adapter

`--provider http --endpoint URL --model ID --revision LABEL --allow-network`

The full endpoint must be HTTPS, or HTTP to a loopback host (`localhost`, `127.0.0.1`, `::1`). No credentials, query parameters, fragments, redirects or implicit proxy environment settings. HTTPS certificate verification uses the Python standard-library defaults. PAIOS does not discover endpoints, test credentials or choose models for you. This adapter implements a generic compatible JSON protocol, not every provider's proprietary API.

Request: POST with `Content-Type: application/json`, optional `Authorization: Bearer ...` from the process environment variable `PAIOS_EMBEDDING_API_KEY`.

```json
{"model":"YOUR_MODEL_ID","input":["text A","text B"],"encoding_format":"float"}
```

Response contract:

```json
{"data":[{"index":0,"embedding":[0.1,0.2]},{"index":1,"embedding":[0.2,0.1]}]}
```

Each input index must appear exactly once. Maximum 16 input chunks per build batch, 4096 vector dimensions, 8 MiB response body and 30-second per-request socket timeout. No automatic retries. Provider error bodies are not printed. These are local limits, not provider rate or cost guarantees. An HTTP build may already have transmitted text or incurred costs even if it later fails; preserving the old cache cannot undo requests. No session reports, project metadata or entire context bundles are sent by this adapter; however a document or query can itself contain confidential data. Exclusions and regex detection are not a complete privacy filter. Check the destination and terms, and obtain specific user approval before transmitting data.

Use a narrowly scoped test project first. The HTTP transport was tested against a local mock server, not a commercial service. Actual credentials, quotas, model quality and service-specific compatibility are your responsibility. Never reuse a bearer token for an untrusted endpoint. The adapter sends the configured bearer token to the selected endpoint; clear the environment variable when switching services or working with a keyless server.

## When a provider fails

An explicit semantic operation returns an error instead of silently contacting a different provider or claiming successful retrieval. Existing `knowledge search` and default task `context` remain offline. `semantic related` does not require the embedding model to be installed because it compares cached vectors. Rebuild if model identity/dimension changes; do not combine embeddings across incompatible models.
