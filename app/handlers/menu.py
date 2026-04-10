from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.config import load_config
from app.database.balance_repo import add_balance, get_balance, get_last_transactions
from app.database.cryptobot_repo import (
    create_crypto_invoice,
    get_crypto_invoice,
    mark_crypto_invoice_credited,
    mark_crypto_invoice_paid,
)
from app.database.deposit_repo import (
    approve_deposit_request,
    create_deposit_request,
    get_deposit_request_by_id,
    reject_deposit_request,
    set_deposit_support_message,
)
from app.database.repo import get_user
from app.keyboards.inline import (
    balance_kb,
    cancel_deposit_kb,
    cryptobot_amounts_kb,
    cryptobot_invoice_kb,
    deposit_methods_kb,
    deposit_review_kb,
    direct_payment_kb,
    main_menu_kb,
    nav_back_main_kb,
    support_kb,
)
from app.services.cryptobot import CryptoBotAPIError, CryptoBotClient
from app.states.user_states import DepositStates, CryptoBotStates
from app.ui.formatters import (
    balance_text,
    cryptobot_ask_amount_text,
    cryptobot_amounts_text,
    cryptobot_expired_text,
    cryptobot_invoice_text,
    cryptobot_paid_text,
    cryptobot_pending_text,
    cryptobot_invalid_amount_text,
    cryptobot_amount_too_low_text,
    deposit_approved_text,
    deposit_methods_text,
    deposit_need_photo_text,
    deposit_rejected_text,
    deposit_request_created_text,
    direct_crypto_text,
    main_menu_text,
    profile_text,
    referrals_text,
    send_proof_text,
    support_text,
)
from app.ui.render import send_or_update_screen

router = Router()
config = load_config()

DIRECT_METHODS = {
    "btc": {
        "title": "₿ BTC",
        "network": "Bitcoin",
        "address": config.wallets.btc,
    },
    "eth": {
        "title": "◆ ETH",
        "network": "Ethereum",
        "address": config.wallets.eth,
    },
    "ltc": {
        "title": "Ł LTC",
        "network": "Litecoin",
        "address": config.wallets.ltc,
    },
    "trx": {
        "title": "✳️ TRX",
        "network": "Tron",
        "address": config.wallets.trx,
    },
    "usdt_trc20": {
        "title": "💵 USDT",
        "network": "TRC20",
        "address": config.wallets.usdt_trc20,
    },
    "usdt_erc20": {
        "title": "💶 USDT",
        "network": "ERC20",
        "address": config.wallets.usdt_erc20,
    },
    "ton": {
        "title": "💎 TON",
        "network": "TON",
        "address": config.wallets.ton,
    },
}


@router.callback_query(F.data == "menu:main")
async def menu_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await send_or_update_screen(
        callback,
        main_menu_text(),
        reply_markup=main_menu_kb(),
    )


@router.callback_query(F.data == "menu:profile")
async def menu_profile(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    lang = user["language"] if user else "ru"
    balance = float(user["balance"]) if user else 0.0

    await send_or_update_screen(
        callback,
        profile_text(
            user_id=callback.from_user.id,
            lang=lang,
            balance=balance,
        ),
        reply_markup=nav_back_main_kb(),
    )


@router.callback_query(F.data == "menu:balance")
async def menu_balance(callback: CallbackQuery, state: FSMContext):
    await state.clear()

    balance = await get_balance(callback.from_user.id)
    transactions = await get_last_transactions(callback.from_user.id, limit=5)

    await send_or_update_screen(
        callback,
        balance_text(balance, transactions),
        reply_markup=balance_kb(),
    )


@router.callback_query(F.data == "balance:deposit")
async def balance_deposit(callback: CallbackQuery, state: FSMContext):
    await state.clear()

    await send_or_update_screen(
        callback,
        deposit_methods_text(),
        reply_markup=deposit_methods_kb(),
    )


@router.callback_query(F.data == "deposit:cryptobot")
async def deposit_cryptobot(callback: CallbackQuery, state: FSMContext):
    await state.set_state(CryptoBotStates.waiting_for_amount)
    
    await send_or_update_screen(
        callback,
        cryptobot_ask_amount_text(),
        reply_markup=nav_back_main_kb(),
    )


@router.message(CryptoBotStates.waiting_for_amount, F.text)
async def cryptobot_receive_amount(message: Message, state: FSMContext):
    """Handle user input for CryptoBot top-up amount"""
    
    amount_text = message.text.strip()
    
    # Handle /cancel command
    if amount_text.lower() == "/cancel":
        await state.clear()
        balance = await get_balance(message.from_user.id)
        transactions = await get_last_transactions(message.from_user.id, limit=5)
        
        await message.answer(
            balance_text(balance, transactions),
            reply_markup=balance_kb(),
        )
        return
    
    # Try to parse the amount
    try:
        amount = float(amount_text)
    except ValueError:
        await message.answer(
            cryptobot_invalid_amount_text(),
            reply_markup=nav_back_main_kb(),
        )
        return
    
    # Validate amount is not negative or zero
    if amount <= 0:
        await message.answer(
            cryptobot_invalid_amount_text(),
            reply_markup=nav_back_main_kb(),
        )
        return
    
    # Validate minimum amount
    if amount < 25:
        await message.answer(
            cryptobot_amount_too_low_text(),
            reply_markup=nav_back_main_kb(),
        )
        return
    
    # Clear state before creating invoice
    await state.clear()
    
    # Create CryptoBot invoice
    client = CryptoBotClient()
    
    try:
        invoice = await client.create_invoice(
            user_id=message.from_user.id,
            amount_usd=amount,
        )
    except CryptoBotAPIError as e:
        await message.answer(f"❌ CryptoBot error: {e}")
        
        # Return to balance screen
        balance = await get_balance(message.from_user.id)
        transactions = await get_last_transactions(message.from_user.id, limit=5)
        await message.answer(
            balance_text(balance, transactions),
            reply_markup=balance_kb(),
        )
        return
    except Exception as e:
        await message.answer("❌ Не удалось создать счёт. Попробуйте позже.")
        
        # Return to balance screen
        balance = await get_balance(message.from_user.id)
        transactions = await get_last_transactions(message.from_user.id, limit=5)
        await message.answer(
            balance_text(balance, transactions),
            reply_markup=balance_kb(),
        )
        return
    
    # Extract invoice details
    invoice_id = int(invoice["invoice_id"])
    bot_invoice_url = invoice["bot_invoice_url"]
    
    # Save invoice to database
    await create_crypto_invoice(
        user_id=message.from_user.id,
        invoice_id=invoice_id,
        amount_usd=amount,
        bot_invoice_url=bot_invoice_url,
        mini_app_invoice_url=invoice.get("mini_app_invoice_url"),
        web_app_invoice_url=invoice.get("web_app_invoice_url"),
        status=invoice.get("status", "active"),
        payload=invoice.get("payload"),
    )
    
    # Send invoice to user
    await message.answer(
        cryptobot_invoice_text(amount, invoice_id),
        reply_markup=cryptobot_invoice_kb(bot_invoice_url, invoice_id),
    )


@router.message(CryptoBotStates.waiting_for_amount)
async def cryptobot_wrong_input_type(message: Message):
    """Handle non-text input in CryptoBot amount state"""
    await message.answer(
        cryptobot_invalid_amount_text(),
        reply_markup=nav_back_main_kb(),
    )


@router.callback_query(F.data.startswith("cryptobot:amount:"))
async def cryptobot_create_invoice(callback: CallbackQuery):
    amount = float(callback.data.split(":")[2])

    if amount < 25:
        await callback.answer("Минимальное пополнение — 25 USDT", show_alert=True)
        return

    client = CryptoBotClient()

    try:
        invoice = await client.create_invoice(
            user_id=callback.from_user.id,
            amount_usd=amount,
        )
    except CryptoBotAPIError as e:
        await callback.answer(f"CryptoBot error: {e}", show_alert=True)
        return
    except Exception:
        await callback.answer("Не удалось создать invoice", show_alert=True)
        return

    invoice_id = int(invoice["invoice_id"])
    bot_invoice_url = invoice["bot_invoice_url"]

    await create_crypto_invoice(
        user_id=callback.from_user.id,
        invoice_id=invoice_id,
        amount_usd=amount,
        bot_invoice_url=bot_invoice_url,
        mini_app_invoice_url=invoice.get("mini_app_invoice_url"),
        web_app_invoice_url=invoice.get("web_app_invoice_url"),
        status=invoice.get("status", "active"),
        payload=invoice.get("payload"),
    )

    await send_or_update_screen(
        callback,
        cryptobot_invoice_text(amount, invoice_id),
        reply_markup=cryptobot_invoice_kb(bot_invoice_url, invoice_id),
    )


@router.callback_query(F.data.startswith("cryptobot:check:"))
async def cryptobot_check_invoice(callback: CallbackQuery):
    invoice_id = int(callback.data.split(":")[2])

    local_invoice = await get_crypto_invoice(invoice_id)
    if not local_invoice:
        await callback.answer("Invoice не найден", show_alert=True)
        return

    client = CryptoBotClient()

    try:
        remote_invoice = await client.get_invoice(invoice_id)
    except CryptoBotAPIError as e:
        await callback.answer(f"CryptoBot error: {e}", show_alert=True)
        return
    except Exception:
        await callback.answer("Не удалось проверить оплату", show_alert=True)
        return

    if not remote_invoice:
        await callback.answer("Invoice не найден в CryptoBot", show_alert=True)
        return

    status = remote_invoice.get("status", "active")

    if status == "paid":
        await mark_crypto_invoice_paid(
            invoice_id=invoice_id,
            status="paid",
            paid_at=remote_invoice.get("paid_at"),
        )

        if not int(local_invoice["credited"]):
            amount_usd = float(local_invoice["amount_usd"])
            await add_balance(
                user_id=callback.from_user.id,
                amount=amount_usd,
                description=f"CryptoBot invoice #{invoice_id}",
            )
            await mark_crypto_invoice_credited(invoice_id)

            # Send notification to support
            support_message = (
                "<b>💰 CryptoBot платёж получен</b>\n"
                f"• Invoice ID: <code>{invoice_id}</code>\n"
                f"• User ID: <code>{callback.from_user.id}</code>\n"
                f"• Username: @{callback.from_user.username if callback.from_user.username else 'no_username'}\n"
                f"• Сумма: <b>{amount_usd:.2f} USD</b>\n"
                f"• Статус: ✅ Подтверждено\n"
                f"• Время: {remote_invoice.get('paid_at', 'N/A')}"
            )

            if config.support.chat_id:
                try:
                    await callback.bot.send_message(
                        chat_id=config.support.chat_id,
                        text=support_message,
                        parse_mode="HTML",
                    )
                except Exception:
                    pass

        balance = await get_balance(callback.from_user.id)

        await send_or_update_screen(
            callback,
            cryptobot_paid_text(float(local_invoice["amount_usd"]), balance),
            reply_markup=balance_kb(),
        )
        return

    if status == "expired":
        await mark_crypto_invoice_paid(invoice_id=invoice_id, status="expired")
        await send_or_update_screen(
            callback,
            cryptobot_expired_text(invoice_id),
            reply_markup=cryptobot_amounts_kb(),
        )
        return

    await send_or_update_screen(
        callback,
        cryptobot_pending_text(float(local_invoice["amount_usd"]), invoice_id),
        reply_markup=cryptobot_invoice_kb(local_invoice["bot_invoice_url"], invoice_id),
    )


@router.callback_query(
    F.data.in_([
        "deposit:btc",
        "deposit:eth",
        "deposit:ltc",
        "deposit:trx",
        "deposit:usdt_trc20",
        "deposit:usdt_erc20",
        "deposit:ton",
    ])
)
async def deposit_direct_crypto(callback: CallbackQuery, state: FSMContext):
    key = callback.data.split("deposit:")[1]
    method = DIRECT_METHODS.get(key)

    if not method:
        await callback.answer("Способ не найден", show_alert=True)
        return

    await state.update_data(
        deposit_method=method["title"],
        deposit_network=method["network"],
        deposit_address=method["address"],
    )

    await send_or_update_screen(
        callback,
        direct_crypto_text(
            asset_name=method["title"],
            address=method["address"],
            network=method["network"],
        ),
        reply_markup=direct_payment_kb(config.support.username),
    )


@router.callback_query(F.data == "deposit:send_proof")
async def deposit_send_proof(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    if not data.get("deposit_method"):
        await callback.answer("Сначала выберите способ оплаты", show_alert=True)
        return

    await state.set_state(DepositStates.waiting_for_screenshot)

    await send_or_update_screen(
        callback,
        send_proof_text(),
        reply_markup=cancel_deposit_kb(config.support.username),
    )


@router.callback_query(F.data == "deposit:cancel")
async def deposit_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()

    balance = await get_balance(callback.from_user.id)
    transactions = await get_last_transactions(callback.from_user.id, limit=5)

    await send_or_update_screen(
        callback,
        balance_text(balance, transactions),
        reply_markup=balance_kb(),
    )


@router.message(DepositStates.waiting_for_screenshot, F.photo)
async def handle_deposit_screenshot(message: Message, state: FSMContext):
    data = await state.get_data()

    method = data.get("deposit_method")
    network = data.get("deposit_network")
    address = data.get("deposit_address")

    if not method or not network or not address:
        await state.clear()
        await message.answer("Данные пополнения потеряны. Начните заново через раздел баланса.")
        return

    photo = message.photo[-1]

    request_id = await create_deposit_request(
        user_id=message.from_user.id,
        method=method,
        network=network,
        address=address,
        screenshot_file_id=photo.file_id,
        status="pending",
    )

    support_caption = (
        "<b>💸 Новая заявка на пополнение</b>\n"
        f"• ID заявки: <code>#{request_id}</code>\n"
        f"• User ID: <code>{message.from_user.id}</code>\n"
        f"• Username: @{message.from_user.username if message.from_user.username else 'no_username'}\n"
        f"• Метод: {method}\n"
        f"• Сеть: {network}\n"
        f"• Адрес: <code>{address}</code>"
    )

    if config.support.chat_id:
        try:
            sent = await message.bot.send_photo(
                chat_id=config.support.chat_id,
                photo=photo.file_id,
                caption=support_caption,
                parse_mode="HTML",
                reply_markup=deposit_review_kb(request_id),
            )
            await set_deposit_support_message(request_id, sent.message_id)
        except Exception:
            pass

    await state.clear()

    await message.answer(
        deposit_request_created_text(request_id),
        reply_markup=balance_kb(),
    )


@router.message(DepositStates.waiting_for_screenshot)
async def handle_deposit_wrong_input(message: Message):
    await message.answer(
        deposit_need_photo_text(),
        reply_markup=cancel_deposit_kb(config.support.username),
    )


@router.callback_query(F.data.startswith("deposit:approve:"))
async def approve_deposit(callback: CallbackQuery):
    _, _, request_id_raw, amount_raw = callback.data.split(":")
    request_id = int(request_id_raw)
    amount = float(amount_raw)

    request = await get_deposit_request_by_id(request_id)
    if not request:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    if request["status"] != "pending":
        await callback.answer("Заявка уже обработана", show_alert=True)
        return

    await add_balance(
        user_id=int(request["user_id"]),
        amount=amount,
        description=f"Подтверждённое пополнение #{request_id}",
    )
    await approve_deposit_request(request_id, amount, callback.from_user.id)

    try:
        new_balance = await get_balance(int(request["user_id"]))
        await callback.bot.send_message(
            chat_id=int(request["user_id"]),
            text=deposit_approved_text(amount, new_balance),
            parse_mode="HTML",
        )
    except Exception:
        pass

    try:
        if callback.message:
            await callback.message.edit_caption(
                caption=(
                    callback.message.caption
                    + f"\n\n✅ Подтверждено: <b>{amount:.2f} USDT</b>\n"
                    + f"• Admin ID: <code>{callback.from_user.id}</code>"
                ),
                parse_mode="HTML",
                reply_markup=None,
            )
    except Exception:
        pass

    await callback.answer("Пополнение подтверждено")


@router.callback_query(F.data.startswith("deposit:reject:"))
async def reject_deposit(callback: CallbackQuery):
    _, _, request_id_raw = callback.data.split(":")
    request_id = int(request_id_raw)

    request = await get_deposit_request_by_id(request_id)
    if not request:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    if request["status"] != "pending":
        await callback.answer("Заявка уже обработана", show_alert=True)
        return

    await reject_deposit_request(request_id, callback.from_user.id)

    try:
        await callback.bot.send_message(
            chat_id=int(request["user_id"]),
            text=deposit_rejected_text(),
            parse_mode="HTML",
        )
    except Exception:
        pass

    try:
        if callback.message:
            await callback.message.edit_caption(
                caption=(
                    callback.message.caption
                    + "\n\n❌ Заявка отклонена\n"
                    + f"• Admin ID: <code>{callback.from_user.id}</code>"
                ),
                parse_mode="HTML",
                reply_markup=None,
            )
    except Exception:
        pass

    await callback.answer("Заявка отклонена")


@router.callback_query(F.data == "menu:support")
async def menu_support(callback: CallbackQuery):
    await send_or_update_screen(
        callback,
        support_text(),
        reply_markup=support_kb(),
    )


@router.callback_query(F.data == "menu:referrals")
async def menu_referrals(callback: CallbackQuery):
    await send_or_update_screen(
        callback,
        referrals_text(),
        reply_markup=nav_back_main_kb(),
    )


@router.callback_query(F.data.startswith("support:"))
async def support_open(callback: CallbackQuery):
    texts = {
        "support:payment": "<b>💳 Оплата</b>\nВыберите удобный способ пополнения в разделе баланса.",
        "support:order": "<b>📦 Заказ</b>\nЕсли возникла проблема с заказом — обратитесь в поддержку.",
        "support:tech": "<b>⚙️ Тех. вопрос</b>\nТехнический раздел скоро будет расширен.",
    }

    await send_or_update_screen(
        callback,
        texts.get(callback.data, "<b>🎫 Поддержка</b>\nРаздел в разработке."),
        reply_markup=nav_back_main_kb(),
    )