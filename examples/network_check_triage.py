#!/usr/bin/env python3
"""Offline decision helper for results you read from Tools > Network Check. It sends no traffic."""

from __future__ import annotations

import argparse
import json


def _pct(text: str) -> float:
    value = float(text)
    if not 0 <= value <= 100:
        raise argparse.ArgumentTypeError("must be 0-100")
    return value


def triage(gateway_loss: float | None, client_loss: float | None, internet_loss: float | None,
           dns: str | None, threshold: float = 2.0) -> list[str]:
    def bad(value: float | None) -> bool:
        return value is not None and value > threshold

    steps = []
    if bad(gateway_loss):
        if client_loss is not None and not bad(client_loss):
            steps.append("Loss to gateway but clean AP-to-client: check switch trunk, PVID, PoE and cabling before changing AP channels.")
        elif bad(client_loss):
            steps.append("Loss on both legs: check the AP's uplink and power first, then retest the radio side.")
        else:
            steps.append("Loss to gateway: run AP-to-client ping to separate the wired and radio legs.")
    elif bad(client_loss):
        steps.append("Wired path clean but client loss: check RSSI, interference and channel width.")
    if bad(internet_loss) and gateway_loss is not None and not bad(gateway_loss):
        steps.append("LAN clean but internet loss: traceroute, then check WAN status and the ISP.")
    if dns == "fail":
        steps.append("DNS lookup failed: check the DHCP-provided DNS servers and test another resolver.")
    if not steps:
        given = [v for v in (gateway_loss, client_loss, internet_loss, dns) if v is not None]
        steps.append("No fault in the values given; retest during the symptom." if given else "No results given.")
    return steps


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gateway-loss", type=_pct, help="Percent loss, device to gateway.")
    parser.add_argument("--client-loss", type=_pct, help="Percent loss, AP to client.")
    parser.add_argument("--internet-loss", type=_pct, help="Percent loss to an external host.")
    parser.add_argument("--dns", choices=("ok", "fail"))
    parser.add_argument("--threshold", type=_pct, default=2.0, help="Loss above this is a fault (default 2).")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    steps = triage(args.gateway_loss, args.client_loss, args.internet_loss, args.dns, args.threshold)
    print(json.dumps({"next_steps": steps}, indent=2) if args.json else "\n".join(steps))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
