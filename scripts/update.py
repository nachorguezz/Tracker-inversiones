#!/usr/bin/env python3
"""Refresca data/latest.json: acciones vía Yahoo Finance, fondos desde data/funds.json."""
import argparse
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STOCKS = [
    {"id": "nextil", "name": "Nextil", "ticker": "NXT.MC"},
    {"id": "amper", "name": "Amper", "ticker": "AMP.MC"},
]


def pct_change(new, old):
    if new is None or not old:
        return None
    return round((new / old - 1) * 100, 2)


def parse_yahoo(payload):
    result = payload["chart"]["result"][0]
    stamps = result.get("timestamp") or []
    closes = result["indicators"]["quote"][0].get("close") or []
    history = [
        {"date": datetime.fromtimestamp(ts, tz=timezone.utc).date().isoformat(),
         "close": round(close, 4)}
        for ts, close in zip(stamps, closes) if close is not None
    ]
    if not history:
        raise ValueError("sin cierres en la respuesta")
    last, prev = history[-1], history[-2] if len(history) > 1 else None
    return last["close"], last["date"], pct_change(last["close"], prev["close"] if prev else None), history[-90:]


def fetch_stock(stock):
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{stock['ticker']}"
           "?range=3mo&interval=1d")
    req = urllib.request.Request(url, headers={"User-Agent": "tracker-inversiones/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    price, as_of, change, history = parse_yahoo(payload)
    return {**stock, "kind": "stock", "price": price, "currency": "EUR",
            "as_of": as_of, "change_pct": change, "history": history}


def fund_holdings():
    funds = json.loads((ROOT / "data" / "funds.json").read_text(encoding="utf-8"))
    return [{"id": fid, "name": f["name"], "kind": "fund", "isin": f["isin"],
             "price": f["nav"], "currency": "EUR", "as_of": f["nav_date"],
             "change_pct": f.get("change_pct"), "history": f.get("history", [])}
            for fid, f in funds.items()]


def validate(data):
    assert len(data["holdings"]) == 4, "deben ser 4 posiciones"
    for h in data["holdings"]:
        assert h["price"] and h["price"] > 0, h["id"]
        assert h["as_of"], f"{h['id']} sin fecha: nunca mostrar un VL sin fechar"
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate-only", action="store_true",
                    help="solo valida data/latest.json, sin red")
    args = ap.parse_args()
    if args.validate_only:
        validate(json.loads((ROOT / "data" / "latest.json").read_text(encoding="utf-8")))
        print("latest.json válido")
        return 0
    holdings, errors = [], []
    for stock in STOCKS:
        try:
            holdings.append(fetch_stock(stock))
        except Exception as exc:  # conserva el resto; el fallo se ve en consola/CI
            errors.append(f"{stock['ticker']}: {exc}")
    holdings += fund_holdings()
    if errors and len(holdings) < 4:
        print("No se actualiza, faltan acciones:\n" + "\n".join(errors), file=sys.stderr)
        return 1
    data = {"generated_at": datetime.now(timezone.utc).isoformat(),
            "holdings": holdings}
    validate(data)
    (ROOT / "data" / "latest.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Actualizado:", ", ".join(f"{h['name']} {h['price']} ({h['as_of']})" for h in holdings))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
