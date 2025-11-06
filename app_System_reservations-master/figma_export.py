#!/usr/bin/env python3
"""
Figma Frames Exporter (Python, no external deps)

Quick start:
  1) Create a Figma personal access token and set env var:
       Windows (PowerShell):  $env:FIGMA_TOKEN = "<YOUR_TOKEN>"
  2) Find your Figma File Key (the part after /file/<KEY>/ in the URL)
  3) Run examples:
       - Export by names:  python figma_export.py --file-key <KEY> --names "Home,Login" --format png --scale 2
       - Export by IDs:    python figma_export.py --file-key <KEY> --ids "1:2,15:34" --format svg

Notes:
  - Requires network access to Figma's API.
  - Supported formats: png, jpg, svg, pdf
  - By default, outputs to ./exports

Tip: If you prefer a .env file, create one with a line like:
  FIGMA_TOKEN=YOUR_TOKEN
This script will try to read it from the current directory.
"""

from __future__ import annotations

import json
import os
import sys
import argparse
import time
import urllib.parse
import urllib.request
from typing import Dict, Iterable, List, Optional, Set, Tuple


API_BASE = "https://api.figma.com/v1"


def _read_dotenv_into_env(path: str = ".env") -> None:
    """A tiny .env loader to avoid external dependencies.
    Lines like KEY=VALUE are added to os.environ if KEY not set.
    Comments (#) and blank lines are ignored.
    """
    if not os.path.isfile(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                key, val = line.split("=", 1)
                key = key.strip()
                val = val.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = val
    except Exception:
        # Non-fatal if .env cannot be parsed
        pass


def _http_get_json(path: str, params: Optional[Dict[str, str]] = None, token: str = "", timeout: int = 30) -> Dict:
    if not token:
        raise ValueError("Figma API token is required. Set FIGMA_TOKEN env var or pass --token.")

    url = f"{API_BASE}{path}"
    if params:
        q = urllib.parse.urlencode(params, doseq=True)
        url = f"{url}?{q}"

    req = urllib.request.Request(url)
    # Use header appropriate to token type.
    # Personal Access Tokens (PAT) usually start with 'figd_' and require X-Figma-Token.
    # OAuth access tokens typically work with Authorization: Bearer.
    if str(token).startswith("figd_"):
        req.add_header("X-Figma-Token", token)
    else:
        req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/json")

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                raise RuntimeError(f"HTTP {resp.status} calling {url}")
            data = resp.read()
            return json.loads(data.decode("utf-8"))
    except urllib.error.HTTPError as e:
        # Print Figma's error message if available for easier debugging
        try:
            raw = e.read()
            body = raw.decode("utf-8", errors="ignore") if raw else ""
            msg = body
            try:
                j = json.loads(body)
                msg = j.get("err") or j
            except Exception:
                pass
        except Exception:
            msg = ""
        raise RuntimeError(f"HTTP {e.code} {e.reason} calling {url}: {msg}")


def _download_file(url: str, dest_path: str, timeout: int = 60) -> None:
    # Figma returns pre-signed URLs (S3) without auth headers.
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        if resp.status != 200:
            raise RuntimeError(f"Download failed HTTP {resp.status} for {url}")
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        with open(dest_path, "wb") as f:
            f.write(resp.read())


def get_file(file_key: str, token: str) -> Dict:
    return _http_get_json(f"/files/{file_key}", token=token)


def iter_nodes(node: Dict) -> Iterable[Dict]:
    yield node
    for child in node.get("children", []) or []:
        yield from iter_nodes(child)


def sanitize_filename(name: str) -> str:
    keep = [c if c.isalnum() or c in ("-", "_", ".", " ") else "_" for c in name]
    s = "".join(keep).strip()
    return s or "node"


def find_nodes_by_names(file_json: Dict, target_names: Set[str]) -> List[Tuple[str, str]]:
    """Return list of (node_id, node_name) whose name is in target_names.
    Searches entire document tree.
    """
    root = file_json.get("document", {})
    found: List[Tuple[str, str]] = []
    targets_lower = {n.strip().lower() for n in target_names if n.strip()}
    for n in iter_nodes(root):
        name = str(n.get("name", "")).strip()
        if not name:
            continue
        if name.lower() in targets_lower:
            node_id = n.get("id")
            if node_id:
                found.append((node_id, name))
    return found


def export_images(
    file_key: str,
    token: str,
    node_ids: List[str],
    id_to_name: Optional[Dict[str, str]] = None,
    out_dir: str = "exports",
    fmt: str = "png",
    scale: float = 2.0,
    batch_size: int = 20,
) -> List[str]:
    """Export images for given node IDs via Figma /images endpoint.
    Returns list of file paths saved.
    """

    fmt = fmt.lower().strip()
    if fmt not in {"png", "jpg", "svg", "pdf"}:
        raise ValueError("format must be one of: png, jpg, svg, pdf")

    saved_paths: List[str] = []
    # Figma allows multiple ids in one request; chunk to be safe.
    for i in range(0, len(node_ids), batch_size):
        chunk = node_ids[i : i + batch_size]
        params = {
            "ids": ",".join(chunk),
            "format": fmt,
        }
        if fmt in {"png", "jpg"}:
            # scale only applies to raster
            params["scale"] = str(scale)

        data = _http_get_json(f"/images/{file_key}", params=params, token=token)
        images: Dict[str, str] = data.get("images", {}) or {}

        for nid, url in images.items():
            if not url:
                # Node not renderable; skip with a note.
                print(f"Warning: No image URL for node {nid}; type may be unsupported.")
                continue
            base_name = id_to_name.get(nid, nid) if id_to_name else nid
            file_name = f"{sanitize_filename(base_name)}_{nid.replace(':','-')}.{fmt}"
            dest = os.path.join(out_dir, file_name)
            try:
                _download_file(url, dest)
                saved_paths.append(dest)
                print(f"Saved: {dest}")
            except Exception as e:
                print(f"Error downloading {nid}: {e}")
            # Be polite with a tiny delay
            time.sleep(0.05)

    return saved_paths


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Export Figma frames by name or ID")
    p.add_argument("--file-key", required=True, help="Figma file key (from URL)")
    p.add_argument("--token", help="Figma API token (or set FIGMA_TOKEN env)")
    p.add_argument("--names", help="Comma-separated frame/node names to export")
    p.add_argument("--names-file", help="Path to a text file with one name per line (or comma-separated)")
    p.add_argument("--ids", help="Comma-separated node IDs to export (e.g., 1:2,15:34)")
    p.add_argument("--format", default="png", help="png|jpg|svg|pdf (default: png)")
    p.add_argument("--scale", type=float, default=2.0, help="Raster scale for png/jpg (default: 2.0)")
    p.add_argument("--out", default="exports", help="Output directory (default: exports)")
    return p.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    _read_dotenv_into_env()  # optional, non-fatal
    args = parse_args(argv)

    token = args.token or os.environ.get("FIGMA_TOKEN", "").strip()
    if not token:
        print("Error: Missing FIGMA token. Set FIGMA_TOKEN or pass --token.")
        return 2

    file_key = args.file_key.strip()
    fmt = args.format.strip().lower()
    scale = float(args.scale)
    out_dir = args.out

    node_ids: List[str] = []
    id_to_name: Dict[str, str] = {}

    collected_names: List[str] = []
    if args.names:
        collected_names.extend([n.strip() for n in args.names.split(",") if n.strip()])
    if args.names_file:
        try:
            with open(args.names_file, "r", encoding="utf-8") as f:
                raw = f.read()
            parts = [p.strip() for p in raw.replace("\n", ",").split(",")]
            collected_names.extend([p for p in parts if p])
        except Exception as e:
            print(f"Error reading --names-file: {e}")
            return 2

    if collected_names:
        names = collected_names
        if not names:
            print("Error: --names provided but empty after parsing.")
            return 2
        print("Fetching file document to resolve names -> IDs ...")
        file_json = get_file(file_key, token)
        pairs = find_nodes_by_names(file_json, set(names))
        if not pairs:
            print("No nodes found matching given names.")
            return 1
        node_ids = [nid for nid, _ in pairs]
        id_to_name = {nid: nm for nid, nm in pairs}
        print(f"Found {len(node_ids)} nodes by name.")

    if args.ids:
        ids_from_cli = [i.strip() for i in args.ids.split(",") if i.strip()]
        node_ids.extend(ids_from_cli)

    # Deduplicate preserving order
    seen = set()
    node_ids = [x for x in node_ids if not (x in seen or seen.add(x))]

    if not node_ids:
        print("Error: Provide at least one target via --names or --ids.")
        return 2

    print(f"Exporting {len(node_ids)} node(s) as {fmt} -> {out_dir}")
    try:
        export_images(
            file_key=file_key,
            token=token,
            node_ids=node_ids,
            id_to_name=id_to_name,
            out_dir=out_dir,
            fmt=fmt,
            scale=scale,
        )
    except Exception as e:
        print(f"Export failed: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
