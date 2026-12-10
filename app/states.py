from aiogram.fsm.state import State, StatesGroup

class UserFlow(StatesGroup):
    waiting_for_qr_text=State()
    waiting_for_image=State()
    waiting_for_format=State()
    waiting_for_app_query=State()
