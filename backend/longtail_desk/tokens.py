"""Tokenized-stock catalogue (xStocks / Backed + Ondo), plus niche pool seeds.

Mint addresses are the public Backed/xStocks Solana mints. Always re-verify a
mint on Solscan before transacting: the ticker is a name, the mint is identity.
Ondo tokens use an "on" suffix; their mints are left blank on purpose and are
meant to be filled in per-deployment (they are not needed for the demo).
"""
from __future__ import annotations

XSTOCKS = [
    {"symbol": "AAPLx", "name": "Apple xStock", "issuer": "xStocks",
     "mint": "XsbEhLAtcf6HdfpFZ5xEMdqW8nfAvcsP5bdudRLJzJp", "ref_price": 233.10},
    {"symbol": "MSFTx", "name": "Microsoft xStock", "issuer": "xStocks",
     "mint": "XspzcW1PRtgf6Wj92HCiZdjzKCyFekVD8P5Ueh3dRMX", "ref_price": 468.20},
    {"symbol": "GOOGLx", "name": "Alphabet xStock", "issuer": "xStocks",
     "mint": "XsCPL9dNWBMvFtTmwcCA5v3xWPSMEBCszbQdiLLq6aN", "ref_price": 178.90},
    {"symbol": "AMZNx", "name": "Amazon xStock", "issuer": "xStocks",
     "mint": "Xs3eBt7uRfJX8QUs4suhyU8p2M6DoUDrJyWBa8LLZsg", "ref_price": 205.30},
    {"symbol": "METAx", "name": "Meta xStock", "issuer": "xStocks",
     "mint": "Xsa62P5mvPszXL1krVUnU5ar38bBSVcWAB6fmPCo5Zu", "ref_price": 612.40},
    {"symbol": "NVDAx", "name": "NVIDIA xStock", "issuer": "xStocks",
     "mint": "Xsc9qvGR1efVDFGLrVsmkzv3qi45LTBjeUKSPmx9qEh", "ref_price": 178.40},
    {"symbol": "TSLAx", "name": "Tesla xStock", "issuer": "xStocks",
     "mint": "XsDoVfqeBukxuZHWhdvWHBhgEHjGNst4MLodqsJHzoB", "ref_price": 412.55},
    {"symbol": "SPYx", "name": "S&P 500 xStock", "issuer": "xStocks",
     "mint": "XsoCS1TfEyfFhfvj8EtZ528L3CaKBDBRqRapnBbDF2W", "ref_price": 585.20},
    {"symbol": "QQQx", "name": "Nasdaq-100 xStock", "issuer": "xStocks",
     "mint": "Xs8S1uUs1zvS2p7iwtsG3b6fkhpvmwz4GYU3gWAmWHZ", "ref_price": 512.80},
    {"symbol": "GLDx", "name": "Gold Shares xStock", "issuer": "xStocks",
     "mint": "Xsv9hRk1z5ystj9MhnA7Lq4vjSsLwzL2nxrwmwtD3re", "ref_price": 268.40},
    {"symbol": "CRCLx", "name": "Circle xStock", "issuer": "xStocks",
     "mint": "XsueG8BtpquVJX9LVLLEGuViXUungE6WmK5YZ3p3bd1", "ref_price": 92.30},
    {"symbol": "MCDx", "name": "McDonald's xStock", "issuer": "xStocks",
     "mint": "XsqE9cRRpzxcGKDXj1BJ7Xmg4GRhZoyY1KpmGSxAWT2", "ref_price": 296.10},
    # Ondo-style tokens (mint left blank; fill in your own deployment)
    {"symbol": "AAPLon", "name": "Apple (Ondo)", "issuer": "Ondo", "mint": "", "ref_price": 233.10},
    {"symbol": "TSLAon", "name": "Tesla (Ondo)", "issuer": "Ondo", "mint": "", "ref_price": 412.55},
]

# a few "long tail" Solana assets used in the niche pool screen
NICHE_ASSETS = [
    {"symbol": "JUP", "name": "Jupiter", "ref_price": 0.92},
    {"symbol": "JTO", "name": "Jito", "ref_price": 2.41},
    {"symbol": "PYTH", "name": "Pyth", "ref_price": 0.38},
    {"symbol": "RAY", "name": "Raydium", "ref_price": 4.70},
    {"symbol": "BONK", "name": "Bonk", "ref_price": 0.0000241},
    {"symbol": "WIF", "name": "dogwifhat", "ref_price": 1.83},
]


def by_symbol(symbol: str) -> dict | None:
    for t in XSTOCKS:
        if t["symbol"].lower() == symbol.lower():
            return t
    return None
