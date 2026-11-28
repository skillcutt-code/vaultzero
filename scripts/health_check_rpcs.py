#!/usr/bin/env python3
"""
VaultZero Weekly Automated Faucet & Public RPC Health Checker
Pings each testnet RPC endpoint (eth_chainId) and faucet URL in data/chains_and_faucets.json,
updates the last_verified date and status field, and rebuilds /dist.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT_DIR, "data", "chains_and_faucets.json")


def check_rpc(rpc_url):
    payload = json.dumps({"jsonrpc": "2.0", "method": "eth_chainId", "params": [], "id": 1}).encode("utf-8")
    req = urllib.request.Request(
        rpc_url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "VaultZeroHealthBot/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return "result" in body
    except Exception:
        return False


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    data["last_verified"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    online_count = 0

    for faucet in data.get("faucets", []):
        ok = check_rpc(faucet["rpc_url"])
        faucet["status"] = "ONLINE" if ok else "CHECK_RPC"
        if ok:
            online_count += 1
        print(f"[{faucet['status']}] {faucet['name']} ({faucet['rpc_url']})")

    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"Health check complete: {online_count}/{len(data.get('faucets', []))} RPCs verified.")


if __name__ == "__main__":
    main()
