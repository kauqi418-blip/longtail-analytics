"""Minimal Solana JSON-RPC client (read-only wallet + mint queries)."""
from __future__ import annotations

from .config import Config
from .http import HttpClient

TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
TOKEN_2022_PROGRAM = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"


class SolanaRpcError(RuntimeError):
    pass


class SolanaClient:
    def __init__(self, config: Config, http: HttpClient | None = None) -> None:
        self.config = config
        self.http = http or HttpClient(config.timeout, config.max_retries)
        self._id = 0

    def _rpc(self, method: str, params: list | None = None) -> dict:
        self._id += 1
        payload = {"jsonrpc": "2.0", "id": self._id, "method": method, "params": params or []}
        data = self.http.post_json(self.config.solana_rpc_url, payload,
                                   {"Content-Type": "application/json"})
        if isinstance(data, dict) and data.get("error"):
            raise SolanaRpcError(str(data["error"]))
        return data.get("result", {}) if isinstance(data, dict) else {}

    def get_health(self) -> str:
        return self._rpc("getHealth")

    def get_balance(self, pubkey: str) -> int:
        result = self._rpc("getBalance", [pubkey])
        return int(result.get("value", 0)) if isinstance(result, dict) else 0

    def get_token_accounts_by_owner(self, owner: str, program_id: str = TOKEN_PROGRAM) -> list:
        result = self._rpc("getTokenAccountsByOwner", [owner, {"programId": program_id},
                                                       {"encoding": "jsonParsed"}])
        return result.get("value", []) if isinstance(result, dict) else []

    def get_token_supply(self, mint: str) -> dict:
        result = self._rpc("getTokenSupply", [mint])
        return result.get("value", {}) if isinstance(result, dict) else {}

    def mint_authorities(self, mint: str) -> dict:
        result = self._rpc("getAccountInfo", [mint, {"encoding": "jsonParsed"}])
        info = ((result.get("value") or {}).get("data") or {}).get("parsed", {}).get("info", {})
        return {
            "mint_authority": info.get("mintAuthority"),
            "freeze_authority": info.get("freezeAuthority"),
            "decimals": info.get("decimals"),
        }
