"""États FSM (conversations guidées)."""
from aiogram.fsm.state import State, StatesGroup


class Calc(StatesGroup):
    bankroll = State()
    risk = State()


class Journal(StatesGroup):
    game = State()
    start_stake = State()
    end_stake = State()
    rounds = State()
    played_at = State()
    confirm = State()


class Budget(StatesGroup):
    amount = State()


class Settings(StatesGroup):
    bankroll = State()
    risk = State()


class Admin(StatesGroup):
    grant_user = State()
    revoke_user = State()
    edit_text = State()
    broadcast = State()
