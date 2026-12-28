#!/usr/bin/env python3
"""Offline packet-capture filter builder for Tools > Packet Capture. It does not start a capture."""

from __future__ import annotations

import argparse
import ipaddress
import json
import re

SYMPTOMS = {
    "dhcp": "udp port 67 or udp port 68",
    "dns": "port 53",
    "captive-portal": "port 53 or tcp port 80 or tcp port 443",
    "voip": "udp",
    "arp": "arp",
}


def _bounded(low: int, high: int):
    def parse(text: str) -> int:
        value = int(text)
        if not low <= value <= high:
            raise argparse.ArgumentTypeError(f"must be {low}-{high}")
        return value

    return parse


def _mac(text: str) -> str:
    if not re.fullmatch(r"([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}", text):
        raise argparse.ArgumentTypeError("not a MAC address")
    return text.replace("-", ":").lower()


def _ip(text: str) -> str:
    try:
        return str(ipaddress.ip_address(text))
    except ValueError as err:
        raise argparse.ArgumentTypeError(str(err)) from err


def build_filter(symptom: str | None, host: str | None, mac: str | None, port: int | None) -> str:
    parts = []
    if symptom:
        parts.append(SYMPTOMS[symptom])
    if host:
        parts.append(f"host {host}")
    if mac:
        parts.append(f"ether host {mac}")
    if port:
        parts.append(f"port {port}")
    return " and ".join(f"({p})" if " or " in p else p for p in parts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--symptom", choices=sorted(SYMPTOMS))
    parser.add_argument("--host", type=_ip)
    parser.add_argument("--mac", type=_mac)
    parser.add_argument("--port", type=_bounded(1, 65535))
    parser.add_argument("--packet-size", type=_bounded(68, 1000), default=1000, help="Bytes per packet (68-1000).")
    parser.add_argument("--duration", type=_bounded(1, 300), default=60, help="Seconds (1-300).")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    report = {
        "filter": build_filter(args.symptom, args.host, args.mac, args.port),
        "packet_size_bytes": args.packet_size,
        "duration_seconds": args.duration,
        "notes": [
            "Download promptly: the file is kept 10 minutes, with at most 3 downloads.",
            "Check the filter against the note on the capture page; only src/dst forms are shown in TP-Link's example.",
            "Captures can contain personal data and credentials; store and share them accordingly.",
        ],
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"filter: {report['filter'] or '(none)'}")
        print(f"packet size: {args.packet_size}  duration: {args.duration}s")
        print("\n".join(report["notes"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
