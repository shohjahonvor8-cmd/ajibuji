from aiogram.fsm.state import State, StatesGroup

class Register(StatesGroup):
    phone = State()
    name = State()
    location = State()


class AddProduct(StatesGroup):
    name = State()
    category = State()
    photo = State()
    price = State()
    info = State()    


class AddCategory(StatesGroup):
    name = State()    



class OrderState(StatesGroup):
    phone = State()
    location = State()
    card_number = State()
    card_holder = State()

class SendAd(StatesGroup):
    image = State()
    text = State()    