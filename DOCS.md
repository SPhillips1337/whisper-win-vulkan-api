Project: whisper.cpp (Vulkan) + FastAPI wrapper

Purpose

- Local transcription service using the whisper.cpp native binary exposed over HTTP.
- Intended for live/single-shot transcription on a local machine (optional GPU acceleration via Vulkan).

Quick file map

- `app.py` - FastAPI app providing `/transcribe` endpoint. Calls `whisper-cli.exe` as a subprocess. Default paths set at top of file.
- `INSTALL.md` - Installation and build notes (Vulkan, drivers, build commands, model instructions).
- `project.json` - Project state, history, goals (this file).
- `models/ggml-tiny.en.bin` - The downloaded tiny English-only ggml model used for testing.
- `whisper.cpp/build/bin/Release/whisper-cli.exe` - Built binary used by `app.py`.
- `uvicorn.log` - Uvicorn server log (created when server is launched).

How to run (recommended)

1. Activate virtualenv (created at `.venv`):
   - PowerShell: `C:\Users\[user]]\temp\.venv\Scripts\Activate.ps1`
2. Ensure env vars (optional):
   - `WHISPER_BIN` -> path to `whisper-cli.exe`
   - `MODEL_PATH` -> path to `ggml-*.bin`
3. Start server:
   - `python -m uvicorn app:app --host 0.0.0.0 --port 8123`
   - Or use the full venv python: `C:\Users\[user]]\temp\.venv\Scripts\python.exe -m uvicorn app:app --host 0.0.0.0 --port 8123`
4. Transcribe an audio file (example):
   - `curl -X POST "http://localhost:8123/transcribe?language=en&translate=false" -H "accept: application/json" -F "file=@C:\\Users\\[user]]\\temp\\audio.wav;type=audio/wav"`
   - Python requests example is in `INSTALL.md`.

Notes and troubleshooting

- If `whisper-cli` reports "no GPU found", verify Vulkan SDK is installed and `vulkaninfo` lists the AMD GPU. Rebuild with Vulkan enabled (`-DGGML_VULKAN=1` or repo-specific flag) if needed.
- Large models require significant RAM/VRAM; use quantized models (`q5_1`, `q8_0`) for lower memory.
- For streaming/low-latency use-cases consider `whisper-stream` example in the repo.

Maintenance tips for the next developer

- Check `project.json` for history and goals.
- Look at `uvicorn.log` for server startup/runtime errors.
- The current server uses subprocesses; moving to a native binding reduces latency and avoids process overhead.

End of day: progress checkpoint

- Model downloaded and verified.
- Sample transcription ran successfully for a 20s snippet.
- FastAPI server implemented, venv created, requirements installed, and server launched.
- This repo is ready for extension into streaming and production hardening.
