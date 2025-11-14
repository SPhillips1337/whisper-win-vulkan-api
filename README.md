# whisper.cpp + Vulkan + FastAPI (Windows)

This workspace contains scripts to build `whisper.cpp` with Vulkan on Windows and a small FastAPI wrapper that calls the built CLI to provide an HTTP transcription endpoint.

Files created:
- `app.py` - FastAPI transcription endpoint (calls `main.exe` CLI)
- `build_whisper.ps1` - PowerShell script to clone and build `whisper.cpp` with Vulkan
- `run_api.ps1` - PowerShell script to create a venv and start the FastAPI app
- `requirements.txt` - Python deps for the API

Quick steps:

1. Install prerequisites on Windows:
   - Visual Studio with "Desktop development with C++" (MSVC toolset)
   - `cmake` and `git` in PATH
   - Vulkan drivers for your GPU (install latest AMD driver)
   - (optional) LunarG Vulkan SDK if you want headers/libs locally
2. Open PowerShell as Administrator and run:
   - `./build_whisper.ps1`
   This will clone and build `whisper.cpp` with `-DGGML_USE_VULKAN=ON`.
3. Download a ggml model and place it in `models\`, e.g. `models\ggml-small.bin`.
   - Models available from: https://huggingface.co/ggerganov/whisper.cpp/tree/main/models
4. Start the API:
   - Edit `run_api.ps1` or set env vars `WHISPER_BIN` and `MODEL_PATH` to point at your built `main.exe` and model file.
   - Run `.
un_api.ps1`
5. Call the API:
   - `curl -F file=@audio.wav http://localhost:8123/transcribe`

Notes and tips:
- The FastAPI app uses the CLI via subprocess; this is simple and stable.
- Concurrency is limited by the `CONCURRENCY` env var (default 1) to avoid GPU contention.
- If you prefer not to build, look for prebuilt Windows Vulkan-enabled binaries in the `whisper.cpp` releases or community builds.
