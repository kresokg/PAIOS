# Android usage

**PAIOS v1.1 | Documentation guide**

## Recommended mode: capture, review, handoff
1. Download the ZIP, extract using the Files app or a trusted archive utility if supported, and choose a private location accessible to your editor (for example a workspace under Documents).
2. Keep PAIOS, a small notes inbox and current project STATUS.md available offline. Use a Markdown editor or plain text app.
3. In an AI chat, attach the handbook or relevant instructions and a sanitized status file. Ask for research, design, content drafts or a handoff. Save the resulting Markdown back to the canonical workspace manually unless verified file editing is available.
4. Sync or transfer approved files to the desktop; resolve conflicts before resuming development.

## Optional terminal mode
Termux or another supported terminal environment can host a workspace in its own home directory. Install tools using that environment's official instructions. Shared Android storage and app-private storage have different permissions and filesystem behavior. Do not expose private storage merely to make an AI integration work. Some development stacks and coding agents are not supported or may be impractical on mobile. Use a remote server for builds when appropriate.

## Example prompt
> Use the attached PAIOS handbook and STATUS.md. Help me explore the next feature. Return a proposed design and a Markdown handoff only; do not claim changes to my desktop repository.

Verify the exported file opens on desktop. See [multi-device workflow](../11-usage-guides/MULTI_DEVICE_WORKFLOW.md).
