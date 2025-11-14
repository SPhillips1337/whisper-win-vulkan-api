import os
import shutil
import tempfile
import uuid
import json
from fastapi import FastAPI, UploadFile, File, HTTPException
import asyncio

app = FastAPI()

# Defaults tuned for this environment
WHISPER_BIN = os.environ.get(
    "WHISPER_BIN",
    os.path.join(os.getcwd(), "whisper.cpp", "build", "bin", "Release", "whisper-cli.exe"),
)
MODEL_PATH = os.environ.get(
    "MODEL_PATH",
    os.path.join(os.getcwd(), "models", "ggml-tiny.en.bin"),
)
# Limit concurrent subprocesses to avoid GPU contention; set via env CONCURRENCY (default 1)
CONCURRENCY = int(os.environ.get("CONCURRENCY", "1"))
sem = asyncio.Semaphore(CONCURRENCY)


@app.post("/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    translate: bool = False,
    language: str = "en",
    duration_ms: int = 0,
):
    """Upload an audio file and receive transcription JSON.

    Query params:
    - translate: whether to translate to English
    - language: language code or 'auto'
    - duration_ms: process only the first N milliseconds (0 = full file)
    """
    if not os.path.isfile(WHISPER_BIN):
        raise HTTPException(status_code=500, detail=f"WHISPER_BIN not found: {WHISPER_BIN}")
    if not os.path.isfile(MODEL_PATH):
        raise HTTPException(status_code=500, detail=f"MODEL_PATH not found: {MODEL_PATH}")

    suffix = os.path.splitext(file.filename)[1] or ".wav"
    tmp_in = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4()}{suffix}")

    try:
        with open(tmp_in, "wb") as f:
            shutil.copyfileobj(file.file, f)

        # Build CLI args
        args = [WHISPER_BIN, "-m", MODEL_PATH, "-f", tmp_in, "-oj"]  # output JSON
        if translate:
            args.append("--translate")
        if language and language != "auto":
            args += ["-l", language]
        if duration_ms and duration_ms > 0:
            args += ["-d", str(duration_ms)]

        # Acquire semaphore to limit concurrency
        async with sem:
            proc = await asyncio.create_subprocess_exec(
                *args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await proc.communicate()

        if proc.returncode != 0:
            raise HTTPException(status_code=500, detail=(stderr.decode() or "transcription failed"))

        # Try to parse JSON output, fallback to raw text
        try:
            result = json.loads(stdout.decode())
            return result
        except Exception:
            text = stdout.decode().strip()
            return {"text": text}

    finally:
        try:
            os.remove(tmp_in)
        except Exception:
            pass
