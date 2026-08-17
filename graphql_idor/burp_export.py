"""
Formats generated PoC queries as raw HTTP requests suitable for
'Paste from file' / manual import into Burp Suite's Repeater.
"""

from __future__ import annotations

import json
import os
from typing import Iterable
from urllib.parse import urlparse

from .query_builder import PoCQuery


def _build_raw_request(url: str, headers: dict, body: dict) -> str:
    parsed = urlparse(url)
    path = parsed.path or "/"
    if parsed.query:
        path += f"?{parsed.query}"

    lines = [f"POST {path} HTTP/1.1", f"Host: {parsed.netloc}"]
    for name, value in headers.items():
        if name.lower() == "host":
            continue
        lines.append(f"{name}: {value}")

    body_json = json.dumps(body)
    lines.append(f"Content-Length: {len(body_json)}")
    lines.append("")  # blank line before body
    lines.append(body_json)
    return "\n".join(lines)


def export_requests(
    poc_queries: Iterable[PoCQuery],
    url: str,
    headers: dict,
    output_dir: str,
    filename: str = "burp_requests.txt",
) -> str:
    """
    Writes each PoC query as a raw HTTP request, separated by a delimiter,
    to a single file for manual review/import.
    """
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, filename)

    with open(out_path, "w", encoding="utf-8") as fh:
        for i, poc in enumerate(poc_queries, start=1):
            body = {"query": poc.query, "variables": poc.variables}
            raw = _build_raw_request(url, headers, body)
            fh.write(f"### Request {i}: {poc.description}\n")
            fh.write(raw)
            fh.write("\n\n" + ("=" * 60) + "\n\n")

    return out_path
