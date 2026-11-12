#!/usr/bin/env python3
"""Analisi statica, sola lettura, degli aggiornamenti MIDI/SysEx Kurzweil PC1X.

Ricostruisce messaggi logici SysEx F0...F7 anche quando suddivisi su eventi
F0 (inizio) e F7 (continuazione) nello Standard MIDI File. Non invia MIDI.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import urllib.request
import zipfile

OFFICIAL_URL = "https://kurzweil.com/wp-content/uploads/2019/10/PC1X_COMB202.zip"


def read_vlq(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    for _ in range(4):
        if pos >= len(data):
            raise ValueError("VLQ incompleta")
        b = data[pos]
        pos += 1
        value = (value << 7) | (b & 0x7f)
        if b < 0x80:
            return value, pos
    raise ValueError("VLQ oltre 4 byte")


def chunk(data: bytes, pos: int) -> tuple[bytes, bytes, int]:
    if pos + 8 > len(data):
        raise ValueError("Header chunk troncato")
    tag, length = data[pos:pos+4], struct.unpack_from(">I", data, pos+4)[0]
    pos += 8
    if pos + length > len(data):
        raise ValueError("Chunk troncato")
    return tag, data[pos:pos+length], pos + length


def reconstruct_sysex(data: bytes) -> list[dict]:
    tag, header, pos = chunk(data, 0)
    if tag != b"MThd" or len(header) < 6:
        raise ValueError("Non è un Standard MIDI File")
    _, ntracks, _ = struct.unpack_from(">HHH", header)
    out = []
    for track_id in range(ntracks):
        tag, track, pos = chunk(data, pos)
        if tag != b"MTrk":
            raise ValueError("Traccia MTrk mancante")
        p, ticks, running, current, fragments = 0, 0, None, None, 0
        while p < len(track):
            delta, p = read_vlq(track, p)
            ticks += delta
            if p == len(track):
                raise ValueError("Evento privo di status")
            if track[p] >= 0x80:
                status = track[p]
                p += 1
                running = status if 0x80 <= status <= 0xEF else None
            elif running is not None:
                status = running
            else:
                raise ValueError("Running status non valido")
            if status in (0xF0, 0xF7):
                length, p = read_vlq(track, p)
                if p + length > len(track):
                    raise ValueError("Frammento SysEx troncato")
                frag = track[p:p+length]
                p += length
                if status == 0xF0:
                    if current is not None:
                        raise ValueError("Nuovo F0 prima della chiusura F7")
                    current, fragments = bytearray(b"\xF0"), 0
                if current is None:
                    # F7 'escape' autonomo: ammesso da SMF, non è una continuazione.
                    continue
                current.extend(frag)
                fragments += 1
                if current[-1:] == b"\xF7":
                    message = bytes(current)
                    if any(b > 127 for b in message[1:-1]):
                        raise ValueError("Byte non MIDI-safe nel messaggio SysEx")
                    out.append({"track": track_id, "tick_end": ticks,
                                "fragments": fragments, "data": message})
                    current = None
            elif status == 0xFF:
                if p >= len(track):
                    raise ValueError("Meta event troncato")
                p += 1  # tipo meta
                length, p = read_vlq(track, p)
                if p + length > len(track):
                    raise ValueError("Meta payload troncato")
                p += length
            elif 0x80 <= status <= 0xEF:
                p += 1 if status & 0xF0 in (0xC0, 0xD0) else 2
                if p > len(track):
                    raise ValueError("Channel event troncato")
            else:
                raise ValueError(f"Status non previsto: {status:02x}")
        if current is not None:
            raise ValueError("Messaggio SysEx non terminato")
    return out


def summarize_mid(filename: str, data: bytes) -> dict:
    segments = reconstruct_sysex(data)
    details = []
    for i, seg in enumerate(segments):
        raw = seg["data"]
        details.append({"index": i, "bytes": len(raw), "fragments": seg["fragments"],
                        "sha256": hashlib.sha256(raw).hexdigest(),
                        "prefix_hex": raw[:24].hex(" "), "suffix_hex": raw[-12:].hex(" ")})
    return {"filename": filename, "file_bytes": len(data),
            "file_sha256": hashlib.sha256(data).hexdigest(),
            "logical_sysex_messages": len(segments),
            "total_reassembled_bytes": sum(len(s["data"]) for s in segments),
            "segments": details}


def inspect_archive(path: Path) -> dict:
    raw = path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        result = {"archive": str(path), "archive_bytes": len(raw),
                  "archive_sha256": hashlib.sha256(raw).hexdigest(),
                  "members": [], "midi_files": []}
        for name in names:
            info = z.getinfo(name)
            result["members"].append({"name": name, "bytes": info.file_size})
            if name.lower().endswith((".mid", ".midi")):
                result["midi_files"].append(summarize_mid(name, z.read(info)))
    return result


def download_official(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(OFFICIAL_URL, headers={
        "User-Agent": "pc1x-research/0.1 (static firmware analysis)"})
    with urllib.request.urlopen(request, timeout=40) as response:
        content = response.read(20 * 1024 * 1024 + 1)
    if len(content) > 20 * 1024 * 1024 or not zipfile.is_zipfile(io.BytesIO(content)):
        raise ValueError("Download non valido oppure troppo grande")
    path.write_bytes(content)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path,
                        default=Path("firmware/PC1X_COMB202.zip"),
                        help="Archivio ZIP ufficiale oppure singolo file .MID")
    parser.add_argument("--download", action="store_true", help="Scarica il firmware da Kurzweil")
    parser.add_argument("--json", action="store_true", help="Rapporto JSON completo")
    parser.add_argument("--output", type=Path, help="Salva il rapporto JSON")
    args = parser.parse_args()
    try:
        if args.download:
            download_official(args.path)
        if args.path.suffix.lower() == ".zip":
            report = inspect_archive(args.path)
        else:
            report = {"midi_files": [summarize_mid(args.path.name, args.path.read_bytes())]}
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"Errore: {exc}", file=sys.stderr)
        return 2
    encoded = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded + "\n", encoding="utf-8")
    if args.json:
        print(encoded)
    else:
        for f in report["midi_files"]:
            print(f"{f['filename']}: {f['logical_sysex_messages']} messaggi SysEx, "
                  f"{f['total_reassembled_bytes']} byte ricostruiti")
            for s in f["segments"][:5]:
                print(f"  #{s['index']}: {s['bytes']} byte, {s['fragments']} frammenti, "
                      f"SHA256 {s['sha256'][:16]}…")
            if len(f["segments"]) > 5:
                print(f"  …altri {len(f['segments']) - 5} messaggi nel rapporto JSON")
        if args.output:
            print(f"Rapporto salvato: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
