#!/usr/bin/env python3
"""Offline metadata validator. Valid syntax cannot verify the truth of a physical claim."""
import argparse
import datetime
import json
import re
from pathlib import Path

MAX_BYTES = 65536
SCENARIOS = ("preflight", "permission_denied", "connect", "disconnect", "hotplug", "background_foreground", "reconnect", "receive_event")
SCOPES = ("ANDROID_MIDI_RX", "DEVICE_PC1X")
STATUSES = ("not_tested", "passed", "failed", "blocked")
ERRORS = ("none", "permission_denied", "unavailable", "disconnected", "other")

class InvalidReport(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise InvalidReport(message)

def obj(value, keys, path):
    require(isinstance(value, dict) and set(value) == set(keys), path + ": missing or unsupported fields")

def choice(value, allowed, path):
    require(isinstance(value, str) and value in allowed, path + ": invalid value")

def label(value, path):
    require(isinstance(value, str) and 1 <= len(value) <= 48 and re.fullmatch(r"[A-Za-z0-9 ._+()\-]+", value) is not None, path + ": invalid redacted label")
    # Heuristics reject common serials, IP addresses and contact-like strings;
    # they cannot establish that a human name or other personal data is absent.
    require(not re.search(r"\b(?:serial|imei|uuid|mac|email|phone)\b", value, re.I), path + ": potentially identifying label")
    require(not re.search(r"\d{7,}|\b(?:\d{1,3}\.){3}\d{1,3}\b", value), path + ": potentially identifying label")

def validate(report):
    obj(report, ("schema_version", "session_kind", "date_utc", "setup", "consent", "safety", "evidence", "results"), "report")
    require(report["schema_version"] == "1.0", "schema_version: unsupported")
    choice(report["session_kind"], ("synthetic", "physical"), "session_kind")
    date = report["date_utc"]
    try:
        require(isinstance(date, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date) is not None, "date_utc: invalid")
        datetime.date.fromisoformat(date)
    except ValueError as exc:
        raise InvalidReport("date_utc: invalid") from exc
    setup = report["setup"]
    obj(setup, ("tablet_model", "android_version", "interface_model", "transport", "usb_host", "pc1x_firmware", "cable_direction", "rx_port"), "setup")
    for key in ("tablet_model", "android_version", "interface_model"):
        label(setup[key], "setup." + key)
    choice(setup["transport"], ("android_midi", "direct_usb", "unknown"), "setup.transport")
    require(setup["usb_host"] is None or type(setup["usb_host"]) is bool, "setup.usb_host: invalid")
    choice(setup["pc1x_firmware"], ("unknown", "1.01", "2.02", "other"), "setup.pc1x_firmware")
    choice(setup["cable_direction"], ("pc1x_out_to_interface_in", "unknown"), "setup.cable_direction")
    port = setup["rx_port"]
    require(port is None or type(port) is int and 0 <= port <= 255, "setup.rx_port: invalid")
    consent = report["consent"]
    obj(consent, ("specific_session_authorized", "receive_only_opt_in"), "consent")
    require(all(type(x) is bool for x in consent.values()), "consent: boolean required")
    safety = report["safety"]
    obj(safety, ("midi_tx", "device_write", "firmware_flash"), "safety")
    require(all(x is False for x in safety.values()), "safety: outbound or write forbidden")
    evidence = report["evidence"]
    require(isinstance(evidence, list) and len(evidence) <= 64, "evidence: invalid size")
    seen = {}
    for item in evidence:
        obj(item, ("id", "kind", "origin", "storage", "redacted", "sha256"), "evidence item")
        ident = item["id"]
        require(isinstance(ident, str) and re.fullmatch(r"e[1-9][0-9]{0,2}", ident) is not None and ident not in seen, "evidence.id: invalid or duplicate")
        choice(item["kind"], ("operator_observation", "redacted_screenshot"), "evidence.kind")
        choice(item["origin"], ("synthetic", "physical_session"), "evidence.origin")
        require(item["storage"] == "local_only" and item["redacted"] is True, "evidence: redaction and local storage required")
        digest = item["sha256"]
        if item["kind"] == "redacted_screenshot":
            require(isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest) is not None, "evidence.sha256: required")
        else:
            require(digest is None, "evidence.sha256: observation must be null")
        require(item["origin"] == ("synthetic" if report["session_kind"] == "synthetic" else "physical_session"), "evidence.origin: inconsistent with session")
        seen[ident] = item
    results = report["results"]
    require(isinstance(results, list) and 9 <= len(results) <= 32, "results: invalid size")
    indexed = {}
    for item in results:
        obj(item, ("scope", "scenario", "status", "error", "evidence_ids"), "result")
        choice(item["scope"], SCOPES, "result.scope")
        choice(item["scenario"], SCENARIOS, "result.scenario")
        choice(item["status"], STATUSES, "result.status")
        choice(item["error"], ERRORS, "result.error")
        key = (item["scope"], item["scenario"])
        require(key not in indexed, "result: duplicate scope/scenario")
        refs = item["evidence_ids"]
        require(isinstance(refs, list) and len(refs) <= 10 and all(isinstance(x, str) and x in seen for x in refs), "result: invalid evidence references")
        require(len(set(refs)) == len(refs), "result: duplicate evidence references")
        if item["status"] in ("passed", "not_tested"):
            require(item["error"] == "none", "result: unexpected error")
        else:
            require(item["error"] != "none", "result: error category required")
        if item["status"] == "not_tested":
            require(not refs, "result: untested item must not claim evidence")
        if item["status"] == "passed":
            require(bool(refs), "result: passed requires evidence")
        if report["session_kind"] == "synthetic" and item["scope"] == "DEVICE_PC1X":
            require(item["status"] == "not_tested", "synthetic session cannot assert physical PC1X results")
        indexed[key] = item
    require(all(("ANDROID_MIDI_RX", s) in indexed for s in SCENARIOS), "results: Android matrix incomplete")
    require(("DEVICE_PC1X", "receive_event") in indexed, "results: PC1X receive event missing")
    attempted = any(x["status"] != "not_tested" for x in results)
    if report["session_kind"] == "physical" and (attempted or evidence or consent["receive_only_opt_in"]):
        require(consent["specific_session_authorized"], "consent: specific physical session authorization required")
    if any(x["status"] == "passed" and x["scenario"] in ("permission_denied", "connect", "receive_event", "reconnect") for x in results):
        require(consent["receive_only_opt_in"], "consent: receive-only opt-in required")
    device = indexed[("DEVICE_PC1X", "receive_event")]
    if device["status"] == "passed":
        require(report["session_kind"] == "physical", "physical session required")
        require(indexed[("ANDROID_MIDI_RX", "connect")]["status"] == "passed" and indexed[("ANDROID_MIDI_RX", "receive_event")]["status"] == "passed", "PC1X claim requires Android connection and receive evidence")
        require(setup["usb_host"] is True and setup["transport"] != "unknown" and setup["cable_direction"] == "pc1x_out_to_interface_in" and port is not None, "PC1X claim requires concrete RX setup")
    return True

def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result: raise InvalidReport("duplicate JSON field")
        result[key] = value
    return result

def main():
    parser = argparse.ArgumentParser(description="Validate redacted RX evidence metadata offline; does not verify real events.")
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        with args.report.open("rb") as stream: data = stream.read(MAX_BYTES + 1)
        require(len(data) <= MAX_BYTES, "report exceeds size limit")
        report = json.loads(data.decode("utf-8"), object_pairs_hook=reject_duplicates)
        validate(report)
    except InvalidReport as exc:
        print("INVALID:", str(exc)); return 1
    except (OSError, UnicodeError, ValueError, RecursionError):
        print("INVALID: report is unreadable or malformed"); return 1
    print("VALID metadata only; physical claims and redaction are not independently verified.")
    return 0

if __name__ == "__main__": raise SystemExit(main())
