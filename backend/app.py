from __future__ import annotations

import hashlib
import mimetypes
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles

from detectors import DetectorUnavailable, classify
from explainer import explain

MAX_UPLOAD_BYTES = 250 * 1024 * 1024
ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
app = FastAPI(title="FakeBox Core", version="2.0.0")


def media_type(content_type: str) -> str:
    return next((kind for kind in ("image", "video", "audio") if content_type.startswith(f"{kind}/")), "unknown")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ready", "privacy": "local-only"}


@app.post("/api/check")
async def check_media(file: UploadFile = File(...)) -> dict:
    content_type = (file.content_type or mimetypes.guess_type(file.filename or "")[0] or "").lower()
    kind = media_type(content_type)
    if kind == "unknown":
        raise HTTPException(415, "Choose an image, video, or audio file.")
    payload = await file.read(MAX_UPLOAD_BYTES + 1)
    if not payload:
        raise HTTPException(400, "The selected file is empty.")
    if len(payload) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "The file is larger than the 250 MB local limit.")

    suffix = Path(file.filename or "upload").suffix
    digest = hashlib.sha256(payload).hexdigest()
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as handle:
            handle.write(payload)
            temp_path = Path(handle.name)
        result = classify(temp_path, kind)
    except DetectorUnavailable as error:
        raise HTTPException(503, str(error)) from error
    finally:
        if temp_path:
            temp_path.unlink(missing_ok=True)

    file_info = {"name": Path(file.filename or "upload").name, "media_type": kind, "content_type": content_type, "size_bytes": len(payload), "sha256": digest}
    return {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "file": file_info,
        "result": result,
        "explanation": explain(result, file_info),
        "disclaimer": "This is an automated assessment from an open-source model, not proof of who created the media or whether it is authentic.",
    }


app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")

