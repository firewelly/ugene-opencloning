"""UGENE -> OpenCloning local receiver API.

Exposes local-only endpoints for sending a sequence (whole vector, selected
region, or extracted feature) from UGENE or the oc-bridge CLI into the
bundled OpenCloning web app:

  POST /api/ugene/import          multipart upload -> strategy job + URL token
  GET  /api/ugene/inbox           list undelivered jobs (polled by the frontend)
  GET  /api/ugene/job/{token}.json  strategy JSON for OpenCloning URL loader
  GET  /api/ugene/ping            service probe used by oc-bridge send-web

Jobs live in memory for 10 minutes. No arbitrary local filesystem paths are
accepted by this API; uploads are parsed using OpenCloning's own
``read_from_file`` parsing helpers and converted into a cloning-strategy JSON.
"""

from __future__ import annotations

import io
import re
import secrets
import threading
import time
import warnings
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/api/ugene")

_JOB_TTL_SECONDS = 600
_MAX_JOBS = 32
_LOCK = threading.Lock()
_JOBS: dict[str, dict] = {}

_FORMAT_BY_EXT = {
    "gb": "genbank",
    "gbk": "genbank",
    "genbank": "genbank",
    "ape": "genbank",
    "fa": "fasta",
    "fasta": "fasta",
    "fna": "fasta",
    "fas": "fasta",
    "embl": "embl",
    "dna": "snapgene",
}


def _cleanup_locked() -> None:
    now = time.time()
    expired = [t for t, j in _JOBS.items() if now - j["created"] > _JOB_TTL_SECONDS]
    for t in expired:
        _JOBS.pop(t, None)
    if len(_JOBS) > _MAX_JOBS:
        oldest = sorted(_JOBS, key=lambda t: _JOBS[t]["created"])[: len(_JOBS) - _MAX_JOBS]
        for t in oldest:
            _JOBS.pop(t, None)


def _safe_name(name: str | None, fallback: str = "sequence") -> str:
    value = re.sub(r"\s+", "_", (name or "").strip())
    value = re.sub(r"[^A-Za-z0-9_.-]", "_", value).strip("._")
    return value[:60] or fallback


def _strategy_from_upload(
    filename: str,
    content: bytes,
    file_format: str | None = None,
    circularize: bool = False,
    source_name: str | None = None,
) -> tuple[dict, list, list]:
    """Parse an uploaded sequence file into an OpenCloning cloning strategy JSON."""
    from opencloning.dna_functions import (
        custom_file_parser,
        format_sequence_genbank,
        read_dsrecord_from_json,
    )
    from opencloning.pydantic_models import BaseCloningStrategy
    from opencloning_linkml.datamodel import SequenceFileFormat, UploadedFileSource

    if not content:
        raise HTTPException(422, "Uploaded file is empty.")

    ext = Path(filename or "upload.gb").suffix.lower().lstrip(".")
    fmt = (file_format or _FORMAT_BY_EXT.get(ext) or "").strip().lower()
    if fmt not in {"genbank", "fasta", "embl", "snapgene"}:
        raise HTTPException(
            422,
            f"Unsupported sequence format for '{filename}'. Supported: .gb/.gbk/.fa/.fasta/.embl/.dna",
        )

    if fmt == "snapgene":
        stream = io.BytesIO(content)
    else:
        stream = io.StringIO(content.decode("utf-8", errors="replace"))

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            dseqs = list(custom_file_parser(stream, fmt, bool(circularize)))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(422, f"Could not parse {filename}: {exc}") from exc

    if not dseqs:
        raise HTTPException(422, f"No sequences found in {filename}.")

    clean_source_name = _safe_name(source_name, "") if source_name else None
    sources = []
    sequences = []
    lengths = []
    circular_flags = []
    for i, dseq in enumerate(dseqs):
        # OpenCloning requires positive ids; a source and its output sequence share the same id.
        record_id = i + 1
        src = UploadedFileSource(
            id=record_id,
            sequence_file_format=SequenceFileFormat(fmt),
            file_name=filename or f"upload.{ext or 'gb'}",
            circularize=bool(circularize),
            coordinates=None,
        ).model_copy(update={"index_in_file": i})
        name_override = clean_source_name if (clean_source_name and len(dseqs) == 1) else None
        try:
            tfs = format_sequence_genbank(dseq, name_override)
            tfs.id = record_id
            dseq.id = str(record_id)
            read_dsrecord_from_json(tfs)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(422, f"Could not convert {filename} to OpenCloning sequence: {exc}") from exc
        sources.append(src)
        sequences.append(tfs)
        lengths.append(len(dseq))
        circular_flags.append(bool(getattr(dseq, "circular", False)))

    strategy = BaseCloningStrategy(
        sequences=sequences,
        sources=sources,
        primers=[],
        description="Imported from UGENE",
        files=None,
    ).model_dump(mode="json")
    return strategy, lengths, circular_flags


@router.get("/ping")
def ping() -> dict:
    return {"ok": True, "service": "opencloning-local", "ugene_receiver": True}


@router.post("/import")
async def import_from_ugene(
    request: Request,
    file: UploadFile = File(...),
    source_name: str | None = Form(None),
    file_format: str | None = Form(None),
    circularize: bool = Form(False),
    metadata: str | None = Form(None),
) -> dict:
    """Receive a GenBank/FASTA sequence from UGENE or oc-bridge send-web."""
    content = await file.read()
    # OpenCloning's standard upload limit (10 MB default, configurable by env)
    try:
        from opencloning.app_settings import settings

        max_bytes = int(settings.MAX_SEQUENCE_FILE_SIZE_MB) * 1024 * 1024
    except Exception:  # noqa: BLE001
        max_bytes = 10 * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(413, f"File too large (max {max_bytes // (1024 * 1024)} MB).")

    strategy, lengths, circular_flags = _strategy_from_upload(
        file.filename or "sequence.gb",
        content,
        file_format=file_format,
        circularize=circularize,
        source_name=source_name,
    )
    token = secrets.token_hex(8)
    base = str(request.base_url).rstrip("/")
    url = f"{base}/?ugene_import={token}"
    with _LOCK:
        _cleanup_locked()
        _JOBS[token] = {
            "token": token,
            "created": time.time(),
            "delivered": False,
            "filename": file.filename or "sequence.gb",
            "source_name": _safe_name(source_name, Path(file.filename or "sequence").stem),
            "url": url,
            "strategy": strategy,
            "metadata": metadata or "",
            "sequences": len(lengths),
            "lengths": lengths,
            "circular": circular_flags,
        }
    return {
        "ok": True,
        "token": token,
        "url": url,
        "filename": file.filename,
        "source_name": _safe_name(source_name, Path(file.filename or "sequence").stem),
        "sequences": len(lengths),
        "lengths": lengths,
        "circular": circular_flags,
    }


@router.get("/inbox")
def inbox(request: Request) -> dict:
    """Return undelivered jobs; polled by an already-open OpenCloning tab."""
    base = str(request.base_url).rstrip("/")
    with _LOCK:
        _cleanup_locked()
        jobs = [
            {
                "token": t,
                "filename": j["filename"],
                "source_name": j["source_name"],
                "created": j["created"],
                "url": f"{base}/?ugene_import={t}",
                "sequences": j["sequences"],
                "lengths": j["lengths"],
                "circular": j["circular"],
            }
            for t, j in _JOBS.items()
            if not j["delivered"]
        ]
    return {"ok": True, "count": len(jobs), "jobs": jobs}


@router.get("/job/{token}.json")
def job_strategy(token: str) -> JSONResponse:
    """Serve a strategy JSON and mark it delivered (one-shot inbox semantics)."""
    with _LOCK:
        _cleanup_locked()
        job = _JOBS.get(token)
        if job is None:
            raise HTTPException(404, "UGENE import job not found or expired.")
        job["delivered"] = True
        strategy = job["strategy"]
    return JSONResponse(strategy)


@router.post("/ack/{token}")
def ack(token: str) -> dict:
    with _LOCK:
        job = _JOBS.get(token)
        if job is not None:
            job["delivered"] = True
    return {"ok": True}


@router.get("/status")
def status() -> dict:
    with _LOCK:
        _cleanup_locked()
        pending = sum(1 for j in _JOBS.values() if not j["delivered"])
        return {"ok": True, "pending": pending, "jobs": len(_JOBS)}
