from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass
class TgBot:
    token: str


@dataclass
class CryptoPay:
    token: str


@dataclass
class Wallets:
    usdt_trc20: str
    usdt_erc20: str
    ton: str
    btc: str
    eth: str
    ltc: str
    trx: str


@dataclass
class Support:
    chat_id: int | None
    username: str | None


@dataclass
class Admin:
    ids: list[int]


@dataclass
class Config:
    bot: TgBot
    cryptopay: CryptoPay
    wallets: Wallets
    support: Support
    admin: Admin


def load_config() -> Config:
    bot_token = os.getenv("BOT_TOKEN")
    cryptopay_token = os.getenv("CRYPTOPAY_TOKEN")

    if not bot_token:
        raise ValueError("BOT_TOKEN is not set in .env")

    if not cryptopay_token:
        raise ValueError("CRYPTOPAY_TOKEN is not set in .env")

    support_chat_raw = os.getenv("SUPPORT_CHAT_ID")
    support_chat_id = int(support_chat_raw) if support_chat_raw else None
    support_username = os.getenv("SUPPORT_USERNAME")

    admin_ids_raw = os.getenv("ADMIN_IDS", "")
    admin_ids = [
        int(x.strip())
        for x in admin_ids_raw.split(",")
        if x.strip().isdigit()
    ]

    return Config(
        bot=TgBot(token=bot_token),
        cryptopay=CryptoPay(token=cryptopay_token),
        wallets=Wallets(
            usdt_trc20=os.getenv("WALLET_USDT_TRC20", ""),
            usdt_erc20=os.getenv("WALLET_USDT_ERC20", ""),
            ton=os.getenv("WALLET_TON", ""),
            btc=os.getenv("WALLET_BTC", ""),
            eth=os.getenv("WALLET_ETH", ""),
            ltc=os.getenv("WALLET_LTC", ""),
            trx=os.getenv("WALLET_TRX", ""),
        ),
        support=Support(
            chat_id=support_chat_id,
            username=support_username,
        ),
        admin=Admin(ids=admin_ids),
    )