#!/usr/bin/env python
"""send-web: send a vector, feature or region to the local OpenCloning web app.

Used by ``oc-bridge.exe send-web ...`` (wired from ``opencloning_bridge.py``)
and by Workflow Designer / AGENTS integrations. The receiver API lives in
``UGENE/opencloning/web/ugene_receiver.py`` and is served by the bundled local
OpenCloning web app.
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
import webbrowser
from pathlib import Path


def _bridge():
    import opencloning_bridge

    return opencloning_bridge


def _str2bool(value) -> bool:
    if isinstance(value, bool):
        return value
    v = str(value).strip().lower()
    if v in ("1", "true", "yes", "y", "on"):
        return True
    if v in ("0", "false", "no", "n", "off", ""):
        return False
    raise ValueError(f"Invalid boolean value: {value!r}")


def _safe_label(value: str, fallback: str = "sequence") -> str:
    value = re.sub(r"\s+", "_", (value or "").strip())
    value = re.sub(r"[^A-Za-z0-9_.-]", "_", value).strip("._")
    return value[:60] or fallback


def _feature_candidate_names(feature) -> list[str]:
    names: list[str] = []
    for key in ("label", "gene", "product", "note"):
        for value in feature.qualifiers.get(key) or []:
            text = str(value).strip()
            if text and text not in names:
                names.append(text)
    if feature.type and feature.type not in names:
        names.append(str(feature.type))
    return names


def _find_feature(record, query: str):
    BridgeError = _bridge().BridgeError
    query = (query or "").strip()
    if not query:
        raise BridgeError("--feature requires a non-empty feature label or type.")
    exact = []
    partial = []
    all_names = []
    for feature in record.features:
        names = _feature_candidate_names(feature)
        all_names.extend(n for n in names if n not in all_names)
        if query in names:
            exact.append(feature)
        elif any(query.lower() == n.lower() for n in names):
            partial.append(feature)
    matches = exact or partial
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        labels = []
        for f in matches:
            ns = _feature_candidate_names(f)
            labels.append(ns[0] if ns else f.type)
        raise BridgeError(
            f"Feature '{query}' is ambiguous; matches: {', '.join(labels[:20])}"
        )
    available = ", ".join(all_names[:40]) or "(none)"
    raise BridgeError(f"Feature '{query}' not found. Available features: {available}")


def _send_payload(args):
    """Return (file_bytes, upload_filename, file_format, source_name, info)."""
    BridgeError = _bridge().BridgeError
    input_path = Path(args.input).expanduser()
    if not input_path.is_file():
        raise BridgeError(f"Input file not found: {input_path}")
    if args.feature and args.region:
        raise BridgeError("Use either --feature or --region, not both.")

    feature_query = args.feature
    region_text = args.region
    needs_parse = bool(feature_query or region_text or args.circular is not None)
    explicit_name = _safe_label(args.source_name, "") if args.source_name else ""

    if not needs_parse:
        data = input_path.read_bytes()
        if not data:
            raise BridgeError(f"Input file is empty: {input_path}")
        suffix = input_path.suffix.lower()
        fmt = None
        if suffix in (".fa", ".fasta", ".fna", ".fas"):
            fmt = "fasta"
        elif suffix in (".gb", ".gbk", ".genbank", ".ape"):
            fmt = "genbank"
        elif suffix == ".embl":
            fmt = "embl"
        elif suffix == ".dna":
            fmt = "snapgene"
        source_name = explicit_name or _safe_label(input_path.stem)
        return data, input_path.name, fmt, source_name, {"selection": "whole", "length": None, "circular": None}

    records = _bridge()._load_records(str(input_path))
    if len(records) != 1:
        raise BridgeError(
            f"send-web with --feature/--region/--circular needs exactly one sequence; "
            f"{input_path.name} contains {len(records)}."
        )
    record = records[0]
    info = {"selection": "whole", "length": len(record), "circular": bool(getattr(record, "circular", False))}

    if feature_query:
        feature = _find_feature(record, feature_query)
        start = int(feature.location.start)
        end = int(feature.location.end)
        sub = record[start:end]
        if feature.location.strand == -1:
            sub = sub.reverse_complement()
        names = _feature_candidate_names(feature)
        default_name = _safe_label(names[0] if names else feature.type, "feature")
        source_name = explicit_name or default_name
        sub.name = source_name
        sub.id = source_name
        sub.description = f"Feature '{default_name}' extracted from {record.name}"
        sub.seq.circular = bool(args.circular) if args.circular is not None else False
        info.update(
            {
                "selection": "feature",
                "feature": default_name,
                "region": f"{start + 1}..{end}",
                "length": len(sub),
                "circular": bool(sub.circular),
            }
        )
        return sub.format("genbank").encode("utf-8"), source_name + ".gb", "genbank", source_name, info

    if region_text:
        m = re.match(r"^\s*(\d+)\s*(?:\.\.|-)\s*(\d+)\s*$", region_text)
        if not m:
            raise BridgeError("--region must look like START..END (1-based, inclusive), e.g. 188..1813")
        start, end = int(m.group(1)), int(m.group(2))
        seq_len = len(record)
        if start < 1 or end < start or end > seq_len:
            raise BridgeError(f"Region {start}..{end} is outside sequence bounds 1..{seq_len}")
        sub = record[start - 1 : end]
        default_name = _safe_label(f"{record.name}_{start}_{end}", "region")
        source_name = explicit_name or default_name
        sub.name = source_name
        sub.id = source_name
        sub.description = f"Region {start}..{end} extracted from {record.name}"
        sub.seq.circular = bool(args.circular) if args.circular is not None else False
        info.update(
            {
                "selection": "region",
                "region": f"{start}..{end}",
                "length": len(sub),
                "circular": bool(sub.circular),
            }
        )
        return sub.format("genbank").encode("utf-8"), source_name + ".gb", "genbank", source_name, info

    # Whole sequence with an explicit topology override
    default_name = explicit_name or _safe_label(record.name, _safe_label(input_path.stem))
    record.name = default_name
    record.id = default_name
    if args.circular is not None:
        record.seq.circular = bool(args.circular)
    info["circular"] = bool(getattr(record, "circular", False))
    info["length"] = len(record)
    return record.format("genbank").encode("utf-8"), default_name + ".gb", "genbank", default_name, info


def _probe_receiver(base_url: str, timeout: float = 1.0) -> bool:
    try:
        with urllib.request.urlopen(base_url.rstrip("/") + "/api/ugene/ping", timeout=timeout) as resp:
            if resp.status != 200:
                return False
            payload = json.loads(resp.read().decode("utf-8"))
            return bool(payload.get("ok") and payload.get("ugene_receiver"))
    except Exception:  # noqa: BLE001
        return False


def _ensure_receiver(args):
    """Return (base_url, started_by_us)."""
    BridgeError = _bridge().BridgeError
    if args.url:
        base = args.url.rstrip("/")
        if not _probe_receiver(base, timeout=3.0):
            raise BridgeError(f"No UGENE receiver found at {base} (is the local OpenCloning web app running?)")
        return base, False

    start_port = int(args.port)
    for port in range(start_port, start_port + 20):
        base = f"http://127.0.0.1:{port}"
        if _probe_receiver(base):
            return base, False

    chosen = None
    for port in range(start_port, start_port + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                chosen = port
                break
            except OSError:
                continue
    if chosen is None:
        raise BridgeError(f"No free local port found in range {start_port}..{start_port + 19}")

    web_script = Path(__file__).resolve().parents[1] / "web" / "opencloning_web.py"
    if not web_script.is_file():
        raise BridgeError(f"Local OpenCloning web launcher not found: {web_script}")
    env = os.environ.copy()
    env["OPENCLONING_NO_BROWSER"] = "1"
    env["OPENCLONING_WEB_PORT"] = str(chosen)
    log_path = web_script.parent / "_ugene_receiver_server.log"
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    try:
        with log_path.open("ab") as log_file:
            subprocess.Popen(
                [sys.executable, str(web_script)],
                cwd=str(web_script.parent),
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=log_file,
                stderr=subprocess.STDOUT,
                creationflags=creationflags,
                close_fds=True,
            )
    except Exception as exc:  # noqa: BLE001
        raise BridgeError(f"Could not start local OpenCloning web server: {exc}") from exc

    base = f"http://127.0.0.1:{chosen}"
    deadline = time.time() + 45
    while time.time() < deadline:
        if _probe_receiver(base, timeout=1.0):
            return base, True
        time.sleep(0.5)
    tail = ""
    try:
        tail = log_path.read_text(encoding="utf-8", errors="replace")[-600:]
    except Exception:  # noqa: BLE001
        pass
    raise BridgeError(f"Local OpenCloning web server did not start on port {chosen}. Log tail: {tail}")


def _post_multipart_import(base_url: str, fields: dict, filename: str, data: bytes, timeout: float = 120.0) -> dict:
    BridgeError = _bridge().BridgeError
    boundary = "----ocbridge" + uuid.uuid4().hex
    parts: list[bytes] = []
    for key, value in fields.items():
        if value is None or value == "":
            continue
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode("utf-8")
        )
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n".encode("utf-8")
    )
    parts.append(data)
    parts.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)
    req = urllib.request.Request(
        base_url.rstrip("/") + "/api/ugene/import",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            if not payload.get("ok"):
                raise BridgeError(f"OpenCloning receiver rejected the import: {payload}")
            return payload
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise BridgeError(f"OpenCloning receiver returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise BridgeError(f"Could not connect to OpenCloning receiver at {base_url}: {exc}") from exc


def cmd_send_web(args) -> int:
    data, upload_name, file_format, source_name, info = _send_payload(args)
    base_url, started = _ensure_receiver(args)
    fields = {
        "source_name": source_name,
        "file_format": file_format,
        "metadata": args.metadata or "",
    }
    payload = _post_multipart_import(base_url, fields, upload_name, data)
    result = {
        "ok": True,
        "url": payload.get("url"),
        "token": payload.get("token"),
        "filename": payload.get("filename"),
        "source_name": payload.get("source_name"),
        "sequences": payload.get("sequences"),
        "lengths": payload.get("lengths"),
        "circular": payload.get("circular"),
        "server": base_url,
        "server_started": started,
        "selection": info.get("selection"),
    }
    if info.get("feature"):
        result["feature"] = info["feature"]
    if info.get("region"):
        result["region"] = info["region"]
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        result["output"] = str(out.resolve())
    if not args.no_browser and result.get("url"):
        try:
            webbrowser.open(result["url"])
        except Exception:  # noqa: BLE001
            pass
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def add_send_web_parser(sub) -> None:
    p = sub.add_parser(
        "send-web",
        help="Send a whole vector, selected feature or region to the local OpenCloning web app",
    )
    p.add_argument("--input", required=True, help="Input GenBank / FASTA file")
    p.add_argument("--feature", default=None, help="Feature label/gene/product/type to extract and send")
    p.add_argument("--region", default=None, help="1-based inclusive region START..END to extract and send")
    p.add_argument(
        "--circular",
        nargs="?",
        const=True,
        default=None,
        type=_str2bool,
        help="Override output topology (true/false); default preserves whole file and makes extracted parts linear",
    )
    p.add_argument("--source-name", default=None, help="Name shown in OpenCloning (default: file/feature name)")
    p.add_argument("--metadata", default=None, help="Optional metadata string forwarded to the receiver")
    p.add_argument("--port", type=int, default=8000, help="Preferred local OpenCloning web port (default 8000)")
    p.add_argument("--url", default=None, help="Use an already-running local OpenCloning base URL")
    p.add_argument("--no-browser", action="store_true", help="Do not open the browser")
    p.add_argument("--output", default=None, help="Write result JSON to this file")
    p.set_defaults(func=cmd_send_web)
