# Local LLM integration

**PAIOS v1.1 | Documentation guide**

A local LLM is a model runtime, not automatically a file-capable or autonomous agent. Choose a runtime suitable for your hardware, operating system and model license. PAIOS requires no specific runtime.

1. Install a supported local inference tool using its official guide. Verify model loading with a simple prompt.
2. Supply concise PAIOS instructions through the system/instruction field if supported; otherwise include them in the task prompt. Add only relevant project context to fit the model's context window.
3. If using a local agent wrapper, expose read-only workspace access first. Whitelist approved commands and paths; do not give arbitrary shell access by default.
4. Test with a task such as summarizing STATUS.md and proposing next steps. Verify output manually; smaller models may miss instructions or hallucinate file contents.
5. Save the handoff locally. If using retrieval, verify index refresh and provenance; a vector index is not the canonical source of truth.

Local inference can reduce external data exposure but does not guarantee privacy: verify networking, telemetry, plugins, model downloads, logs and permissions. Keep secrets out of prompts and use an approved secret mechanism. No model, runtime or agent wrapper is bundled with PAIOS.
