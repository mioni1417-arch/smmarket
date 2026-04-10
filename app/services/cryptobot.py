import aiohttp

from app.config import load_config


class CryptoBotAPIError(Exception):
    pass


class CryptoBotClient:
    BASE_URL = "https://pay.crypt.bot/api"

    def __init__(self):
        config = load_config()
        self.token = config.cryptopay.token

    @property
    def headers(self) -> dict[str, str]:
        return {
            "Crypto-Pay-API-Token": self.token,
            "Content-Type": "application/json",
        }

    async def _post(self, method: str, payload: dict | None = None) -> dict:
        async with aiohttp.ClientSession(headers=self.headers) as session:
            async with session.post(f"{self.BASE_URL}/{method}", json=payload or {}) as resp:
                data = await resp.json()

        if not data.get("ok"):
            raise CryptoBotAPIError(data.get("error", "Unknown CryptoBot API error"))

        return data["result"]

    async def _get(self, method: str, params: dict | None = None) -> dict:
        async with aiohttp.ClientSession(headers=self.headers) as session:
            async with session.get(f"{self.BASE_URL}/{method}", params=params or {}) as resp:
                data = await resp.json()

        if not data.get("ok"):
            raise CryptoBotAPIError(data.get("error", "Unknown CryptoBot API error"))

        return data["result"]

    async def create_invoice(self, user_id: int, amount_usd: float) -> dict:
        payload = {
            "currency_type": "fiat",
            "fiat": "USD",
            "amount": f"{amount_usd:.2f}",
            "accepted_assets": "USDT,TON,BTC,ETH,LTC,TRX",
            "description": f"SmartMarket balance top-up for user {user_id}",
            "hidden_message": "Payment received. Return to SmartMarket and tap “Check payment”.",
            "payload": f"topup:{user_id}:{amount_usd:.2f}",
            "expires_in": 3600,
            "allow_comments": False,
            "allow_anonymous": True,
        }
        return await self._post("createInvoice", payload)

    async def get_invoice(self, invoice_id: int) -> dict | None:
        result = await self._get("getInvoices", {"invoice_ids": str(invoice_id)})
        items = result.get("items", [])
        return items[0] if items else None