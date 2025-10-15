import io
import os
import re
from pathlib import Path
from typing import Dict, Optional
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from openai import OpenAI, OpenAIError
import uvicorn


ALLOWED_CONTENT_TYPES = {
    "audio/mpeg",
    "audio/mp3",
    "audio/wav",
    "audio/x-wav",
    "audio/webm",
    "audio/ogg",
    "audio/x-m4a",
    "audio/aac",
}

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg"}
MAX_TRANSCRIPTIONS_STORED = 100

STATIC_DIR = Path(__file__).parent / "static"
INDEX_FILE = STATIC_DIR / "index.html"

app = FastAPI(title="Whisper Transcription App")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

_transcriptions: Dict[str, Dict[str, str]] = {}
_openai_client: Optional[OpenAI] = None
_openai_api_key: Optional[str] = None


def _sanitize_filename(value: str) -> str:
    sanitized = re.sub(r"[^0-9A-Za-z\-_.]+", "_", value or "")
    sanitized = sanitized.strip("._")
    return sanitized or "transcripcion"


def _get_openai_client() -> OpenAI:
    global _openai_client, _openai_api_key

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="La clave de API de OpenAI no está configurada. Define la variable de entorno OPENAI_API_KEY.",
        )

    if _openai_client is None or _openai_api_key != api_key:
        _openai_client = OpenAI(api_key=api_key)
        _openai_api_key = api_key

    return _openai_client


@app.get("/", response_class=HTMLResponse)
async def serve_index() -> HTMLResponse:
    if not INDEX_FILE.exists():
        raise HTTPException(status_code=500, detail="No se encontró el archivo de interfaz.")
    return HTMLResponse(INDEX_FILE.read_text(encoding="utf-8"))


@app.post("/api/transcribe")
async def transcribe_audio(file: UploadFile = File(...)) -> JSONResponse:
    extension = Path(file.filename).suffix.lower() if file.filename else ""
    if file.content_type not in ALLOWED_CONTENT_TYPES and extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Formato de archivo no soportado. Utiliza MP3, WAV, M4A u OGG.",
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="El archivo de audio está vacío.")

    audio_file = io.BytesIO(file_bytes)
    audio_file.name = file.filename or "audiofile"

    client = _get_openai_client()

    try:
        transcription = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="verbose_json",
        )
    except OpenAIError as exc:
        raise HTTPException(status_code=502, detail=f"Error al transcribir el audio: {exc}") from exc

    text = transcription.text if hasattr(transcription, "text") else ""
    if not text:
        raise HTTPException(status_code=500, detail="No se obtuvo texto de la transcripción.")

    transcription_id = str(uuid4())
    original_name = Path(file.filename).stem if file.filename else "transcripcion"
    _transcriptions[transcription_id] = {
        "text": text,
        "filename": _sanitize_filename(original_name),
    }

    if len(_transcriptions) > MAX_TRANSCRIPTIONS_STORED:
        oldest_key = next(iter(_transcriptions))
        if oldest_key != transcription_id:
            _transcriptions.pop(oldest_key, None)

    return JSONResponse({
        "id": transcription_id,
        "text": text,
        "filename": file.filename,
    })


@app.get("/api/transcriptions/{transcription_id}/download")
async def download_transcription(transcription_id: str) -> StreamingResponse:
    transcription_data = _transcriptions.get(transcription_id)
    if transcription_data is None:
        raise HTTPException(status_code=404, detail="Transcripción no encontrada o expiró.")

    text_bytes = transcription_data["text"].encode("utf-8")
    buffer = io.BytesIO(text_bytes)
    buffer.seek(0)

    filename = transcription_data["filename"] or "transcripcion"
    safe_filename = f"{filename}.txt"

    response = StreamingResponse(buffer, media_type="text/plain; charset=utf-8")
    response.headers["Content-Disposition"] = f"attachment; filename=\"{safe_filename}\""
    return response


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
