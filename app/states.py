from aiogram.fsm.state import State,StatesGroup
class UserFlow(StatesGroup):
    waiting_for_qr_text=State()
    waiting_for_image=State()
    waiting_for_format=State()
    waiting_for_app_query=State()
    waiting_for_weather_city=State()
    waiting_for_admin_value=State()
    waiting_for_admin_text=State()
