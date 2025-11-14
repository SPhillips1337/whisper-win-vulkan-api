# whisper.cpp (Vulkan) — INSTALL

This document describes a concise, ordered checklist to build and run whisper.cpp using the Vulkan backend for an AMD Radeon GPU on Windows.

## Preparation

- Install latest AMD Adrenalin / Radeon drivers.
- Install the LunarG Vulkan SDK and restart the terminal so `vulkaninfo` is on `PATH`.

Verify Vulkan is available:

- Run: `vulkaninfo`
  - It should list your AMD GPU and supported Vulkan version.

If `vulkaninfo` is not found, ensure the Vulkan SDK bin directory is in `PATH` and that you restarted your shell.

## Build tools

- Install Visual Studio (Desktop development with C++) or Visual Studio Build Tools.
- Install CMake (add to PATH or use the Visual Studio CMake integration).

## Clone & build whisper.cpp (Vulkan)

1. Clone the repo:
   `git clone https://github.com/ggerganov/whisper.cpp.git`
2. Enter the repo:
   `cd whisper.cpp`
3. Create and enter a build directory:
   `mkdir build && cd build`
4. Configure with Vulkan enabled (example — confirm exact flag in the repo README/CMakeLists):
   `cmake .. -G "Visual Studio 17 2022" -A x64 -DGGML_USE_VULKAN=ON`
   - If your Visual Studio version differs, adjust generator accordingly.
5. Build release:
   `cmake --build . --config Release`

Note: some forks or later versions may use a different CMake option to enable Vulkan; if the configure step errors, open `CMakeLists.txt` or the project README and follow the repo-specific flag.

## Models & running

- Download or convert a model to the ggml format per the repo's model conversion instructions.
- Example run using Vulkan (from the repository root or build output):
  `\.\main.exe -m path\to\ggml-model.bin -f path\to\audio.wav --device vulkan`

- If the program accepts a device index, use `--device <index>` to select the 5700 XT (check `main.exe --help`).

## Tuning & troubleshooting

- If `vulkaninfo` fails: reinstall Vulkan SDK and GPU driver.
- If you see multiple Vulkan devices, check the CLI help for device selection (index or name).
- Use quantized/ggml models for best performance on AMD GPU's.
- Tune threads and context-related flags (e.g. `-t` or `-n-ctx`) as supported by the build to balance performance and memory.
- If CMake can't find Vulkan, install the Vulkan SDK and set `VULKAN_SDK` environment variable or point CMake to Vulkan via documented variables.

## Safety & notes

- Prefer `RemoteSigned` for persistent shell policies; use `Bypass` only for trusted one-off runs. To run a blocked script once:
  `powershell -NoProfile -ExecutionPolicy Bypass -File .\build_whisper.ps1`
- If the script was downloaded, unblock it first:
  `Unblock-File -Path .\build_whisper.ps1`
- If Group Policy prevents changing execution policy, run with `-ExecutionPolicy Bypass` for that invocation.

---

## FastAPI (Transcription server)

This repository includes a minimal FastAPI server (`app.py`) that runs `whisper-cli.exe` as a subprocess and returns JSON output.

Prerequisites

- Python packages: `fastapi`, `uvicorn[standard]`, and `requests` for the example client.
  - Install: `pip install fastapi uvicorn[standard] requests`
- Ensure `WHISPER_BIN` and `MODEL_PATH` environment variables point to your `whisper-cli.exe` and `ggml` model, or use the defaults in `app.py`.

Run the server (PowerShell):

- Start Uvicorn:
  `uvicorn app:app --host 0.0.0.0 --port 8123`

Example `curl` request (upload file):

- Single-shot transcription (JSON response):
  `curl -X POST "http://localhost:8123/transcribe?language=en&translate=false" -H "accept: application/json" -F "file=@C:\\Users\\[user]]\\temp\\audio.wav;type=audio/wav"`

Python example client (requests):

```python
import requests

url = "http://localhost:8123/transcribe"
params = {"language": "en", "translate": "false"}
files = {
    "file": ("audio.wav", open(r"C:\\Users\\[user]]\\temp\\audio.wav", "rb"), "audio/wav")
}
resp = requests.post(url, params=params, files=files)
print(resp.status_code)
print(resp.json())
```

Notes

- `app.py` returns the `whisper-cli` JSON output when run with `-oj` (see `app.py` for available query params: `translate`, `language`, `duration_ms`).
- For live/low-latency streaming, consider using the `whisper-stream` example, or modify the server to accept short chunks and run partial inference.

---
