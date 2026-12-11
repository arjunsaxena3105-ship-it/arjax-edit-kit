# ARJAX Edit MCP

An MCP server that gives Claude (Desktop, Code, or any MCP app) four video tools from this kit:

| Tool | What it does | Output |
|---|---|---|
| `video_info` | duration, size, fps, HDR flag | (info only) |
| `cut_pauses` | removes pauses longer than 0.45 s, keeps 0.1 s of air around words | `<name>_cut.mp4` |
| `add_captions` | Whisper transcript (Roman Hinglish by default) + burned-in 2-3 word pill captions | `<name>_captions.mp4` |
| `export_reel` | 1080x1920, 30 fps, -14 LUFS | `<name>_reel.mp4` |

Every tool writes a new file next to the input and never touches the original. iPhone HDR clips are tone-mapped to
normal colour, and sideways-stored phone clips are handled.

Then just ask Claude: *"C:\Videos\raw.mov ke pauses kaat do, captions lagao, aur reel export karo."*

## Install
1. Kit set up already (`setup.ps1`: ffmpeg, `tools\venv`, Whisper model).
2. `tools\venv\Scripts\python -m pip install mcp`  (needs mcp 2.x)

## Connect: Claude Desktop
Settings > Developer > Edit Config, add this inside `"mcpServers"` (use your own paths), save, restart Claude Desktop:
```json
{
  "mcpServers": {
    "arjax-edit": {
      "command": "C:\\path\\to\\arjax-edit-kit\\tools\\venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\arjax-edit-kit\\tools\\mcp\\arjax_edit_mcp.py"],
      "env": { "ARJAX_MODELS": "C:\\path\\to\\arjax-edit-kit\\tools\\models" }
    }
  }
}
```
`ARJAX_MODELS` is only needed if your Whisper model lives somewhere other than `tools\models`.

## Connect: Claude Code
```
claude mcp add arjax-edit -e ARJAX_MODELS=C:\path\to\models -- C:\path\to\tools\venv\Scripts\python.exe C:\path\to\tools\mcp\arjax_edit_mcp.py
```

## Notes
- NVIDIA GPU: encodes with NVENC; without one it falls back to libx264 automatically.
- Speed on an RTX laptop, 20 s phone clip: cut 6 s, captions 6 s, export 2 s. Long recordings take longer; if your MCP
  app times out, cut the video into parts first.
- Captions are only as good as Whisper's hearing. Read the transcript it returns before posting.
