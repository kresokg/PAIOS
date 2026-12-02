# ChatGPT integration

**PAIOS v1.1 | Documentation guide**

## Chat-only setup
1. Start a chat or a ChatGPT Project if available on your account. Projects support reference files and project instructions.
2. Upload `PAIOS_HANDBOOK.md` or the minimal context bundle from [generic integration](GENERIC_AGENT.md). Use a separate project for distinct confidential work. Avoid bulk-uploading raw traces.
3. In project instructions (if available) paste the generic activation prompt or concise PAIOS rules. In the first conversation identify the current objective and project state.
4. Ask for a plan, research, documentation or code draft. Save the resulting Markdown yourself unless using an environment with verified write access.
5. At session end request a status/handoff, download it and update your canonical project. In a new session attach the current status rather than assuming memory is complete.

ChatGPT web chat does not gain access to `~/workspace` merely because you mention it. File-capable modes and connected tools depend on account and permissions. Review uploaded content and data controls. If file upload limits apply, use a concise bundle rather than all 54 documents.

Official references (checked 2026-12-02): [Projects](https://help.openai.com/en/articles/10169521-projects-in-chatgpt), [file uploads](https://help.openai.com/en/articles/8555545-uploading-files-and-audio-to-chatgpt).
