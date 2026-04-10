from aiogram.fsm.state import State, StatesGroup


class StartStates(StatesGroup):
    choosing_language = State()


class DepositStates(StatesGroup):
    waiting_for_screenshot = State()


class CryptoBotStates(StatesGroup):
    waiting_for_amount = State()