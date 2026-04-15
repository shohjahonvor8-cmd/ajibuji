import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from geopy.geocoders import Nominatim
from state import Register, AddProduct, AddCategory, OrderState, SendAd
from keyboards import phone_kb, location_kb, admin_menu, users, get_categories_keyboard, get_products_keyboard, get_quantity_buttons,user_karzinka, get_ad_type_keyboard, get_payment_confirmation_keyboard
from data import cursor, conn


PAYMENT_TOKEN = "398062629:TEST:999999999_F91D8F69C042267444B74CC0B3C747757EB0E065"
ADMIN_ID = 584823950
bot = Bot(token="8528553730:AAHDDpKAr6-zCTJ6B-i8Xc0PVickWo0u4Y0")
dp = Dispatcher()
geolocator = Nominatim(user_agent="telegram_bot")

user_quantity = {}

@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    user_id = message.from_user.id
    cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    user = cursor.fetchone()

    if user:
        if user_id == ADMIN_ID:
            await message.answer("Admin panel", reply_markup=admin_menu)
        else:
            await message.answer("Oqtepa lavashga hush kelibsiz", reply_markup=users)
    else:
        await message.answer("Telefon raqamingizni yuboring", reply_markup=phone_kb)
        await state.set_state(Register.phone)

@dp.message(Register.phone, F.contact)
async def get_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.contact.phone_number)
    await message.answer("Ism familiyangizni kiriting")
    await state.set_state(Register.name)

@dp.message(Register.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Lokatsiya yuboring", reply_markup=location_kb)
    await state.set_state(Register.location)

@dp.message(Register.location, F.location)
async def get_location(message: Message, state: FSMContext):
    data = await state.get_data()
    lat = message.location.latitude
    lon = message.location.longitude
    location = geolocator.reverse(f"{lat}, {lon}")
    address = location.address if location else "Noma'lum"

    cursor.execute(
        "INSERT INTO users (phone_number, user_id, full_name, location, lat, long) VALUES (?, ?, ?, ?, ?, ?)",
        (data["phone"], message.from_user.id, data["name"], address, lat, lon)
    )
    conn.commit()
    await message.answer("Siz ro'yxatdan o'tdingiz. Boshidan /start bosing")
    await state.clear()

@dp.message(F.text == "Kategoriya qo'shish")
async def add_category(message: Message, state: FSMContext):
    if message.from_user.id == ADMIN_ID:
        await message.answer("Kategoriya nomini kiriting:")
        await state.set_state(AddCategory.name)

@dp.message(AddCategory.name)
async def save_category(message: Message, state: FSMContext):
    name = message.text
    cursor.execute("INSERT INTO categories (name) VALUES (?)", (name,))
    conn.commit()
    await message.answer("Kategoriya qo'shildi", reply_markup=admin_menu)
    await state.clear()

@dp.message(F.text == "Maxsulot qo'shish")
async def add_product_start(message: Message, state: FSMContext):
    if message.from_user.id == ADMIN_ID:
        await message.answer("Maxsulot nomini kiriting:")
        await state.set_state(AddProduct.name)

@dp.message(AddProduct.name)
async def product_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Kategoriya tanlang:", reply_markup=get_categories_keyboard())
    await state.set_state(AddProduct.category)

@dp.callback_query(AddProduct.category, lambda c: c.data.startswith("user_category_"))
async def category_callback(callback: CallbackQuery, state: FSMContext):
    category_name = callback.data.replace("user_category_", "")
    await state.update_data(category=category_name)
    await callback.message.answer("Maxsulot rasmini yuboring:")
    await state.set_state(AddProduct.photo)
     

@dp.message(AddProduct.photo, F.photo)
async def product_photo(message: Message, state: FSMContext):
    photo = message.photo[-1].file_id
    await state.update_data(photo=photo)
    await message.answer("Narxini kiriting:")
    await state.set_state(AddProduct.price)

@dp.message(AddProduct.price)
async def product_price(message: Message, state: FSMContext):
    await state.update_data(price=message.text)
    await message.answer("Maxsulot haqida ma'lumot kiriting:")
    await state.set_state(AddProduct.info)

@dp.message(AddProduct.info)
async def product_info(message: Message, state: FSMContext):
    data = await state.get_data()
    cursor.execute(
        "INSERT INTO products (name, category, image, price, description) VALUES (?, ?, ?, ?, ?)",
        (data["name"], data["category"], data["photo"], data["price"], message.text)
    )
    conn.commit()
    await message.answer("Maxsulot bazaga qo'shildi", reply_markup=admin_menu)
    await state.clear()

@dp.message(F.text == "Reklama yuborish")
async def send_ad_start(message: Message, state: FSMContext):
    if message.from_user.id == ADMIN_ID:
        await message.answer("Reklama uchun rasm yuboring:")
        await state.set_state(SendAd.image)

@dp.message(SendAd.image, F.photo)
async def ad_image(message: Message, state: FSMContext):
    photo = message.photo[-1].file_id
    await state.update_data(photo=photo)
    await message.answer("rasm uchun matnini kiriting:")
    await state.set_state(SendAd.text)

@dp.message(SendAd.text)
async def ad_text(message: Message, state: FSMContext):
    data = await state.get_data()
    photo = data["photo"]
    text = message.text

    cursor.execute("SELECT user_id FROM users")
    users_list = cursor.fetchall()
    for user in users_list:
        user_id = int(user[0])
        try:
            await bot.send_photo(chat_id=user_id, photo=photo, caption=text)
        except Exception as e:
            print(f"Failed to send to {user_id}: {e}")

    await message.answer("Reklama barcha foydalanuvchilarga yuborildi!", reply_markup=admin_menu)
    await state.clear()

@dp.message(F.text == "🍕menu")
async def show_categories(message: Message):
    kb = get_categories_keyboard()
    if not kb:
        await message.answer("Hozircha kategoriya mavjud emas")
        return
    await message.answer("Kategoriya tanlang:", reply_markup=kb)

@dp.callback_query(lambda c: c.data.startswith("user_category_"))
async def user_category_callback(callback: CallbackQuery):
    category_name = callback.data.replace("user_category_", "")
    kb = get_products_keyboard(category_name)
    if not kb:
        await callback.message.answer("Bu kategoriya uchun maxsulotlar mavjud emas")
        return
    await callback.message.answer(f"{category_name} maxsulotlari:", reply_markup=kb)
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("user_product_"))
async def user_product_callback(callback: CallbackQuery):
    product_id = int(callback.data.replace("user_product_", ""))
    cursor.execute("SELECT name, image, price, description FROM products WHERE id=?", (product_id,))
    product = cursor.fetchone()
    
    if not product:
        await callback.message.answer("Maxsulot topilmadi")
        return
    
    name, photo, price, description = product
    
    key = f"{callback.from_user.id}_{product_id}"
    user_quantity[key] = 1
    
    kb = get_quantity_buttons(product_id, user_quantity[key])
    
    await callback.message.answer_photo(
        photo=photo,
        caption=f"{name}\nNarxi: {price}\n{description}",
        reply_markup=kb
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("increase_"))
async def increase_quantity(callback: CallbackQuery):
    product_id = int(callback.data.replace("increase_", ""))
    key = f"{callback.from_user.id}_{product_id}"
    user_quantity[key] = user_quantity.get(key, 1) + 1
    kb = get_quantity_buttons(product_id, user_quantity[key])
    await callback.message.edit_reply_markup(reply_markup=kb)
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("decrease_"))
async def decrease_quantity(callback: CallbackQuery):
    product_id = int(callback.data.replace("decrease_", ""))
    key = f"{callback.from_user.id}_{product_id}"
    user_quantity[key] = max(user_quantity.get(key, 1) - 1, 1)
    kb = get_quantity_buttons(product_id, user_quantity[key])
    await callback.message.edit_reply_markup(reply_markup=kb)
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("add_to_cart_"))
async def add_to_cart(callback: CallbackQuery):
    data = callback.data.replace("add_to_cart_", "")
    product_id, quantity = map(int, data.split("_"))

    cursor.execute("SELECT id FROM users WHERE user_id=?", (callback.from_user.id,))
    user_row = cursor.fetchone()
    if not user_row:
        await callback.message.answer("Siz ro'yxatdan o'tmagansiz!")
        return
    user_db_id = user_row[0]

    cursor.execute("SELECT count FROM cart WHERE user=? AND product=?", (user_db_id, product_id))
    existing = cursor.fetchone()
    if existing:
        new_count = existing[0] + quantity
        cursor.execute("UPDATE cart SET count=? WHERE user=? AND product=?", (new_count, user_db_id, product_id))
    else:
        cursor.execute("INSERT INTO cart (user, product, count) VALUES (?, ?, ?)", (user_db_id, product_id, quantity))

    conn.commit()
    await callback.message.answer(f"Maxsulot savatga qo'shildi: {quantity} ta")
    await callback.answer()

@dp.callback_query(lambda c: c.data == "back_to_categories")
async def back_to_categories(callback: CallbackQuery):
    await show_categories(callback.message)
    await callback.answer()


@dp.message(F.text == "🛒savat")
async def show_cart(message: Message):
    user_id = message.from_user.id

    cursor.execute("SELECT id FROM users WHERE user_id=?", (user_id,))
    user_row = cursor.fetchone()
    if not user_row:
        await message.answer("Siz ro'yxatdan o'tmagansiz!")
        return

    user_db_id = user_row[0]

    cursor.execute("""
        SELECT products.name, products.price, cart.count 
        FROM cart 
        JOIN products ON cart.product = products.id 
        WHERE cart.user=?
    """, (user_db_id,))
    items = cursor.fetchall()

    if not items:
        await message.answer("Savat bo'sh")
        return

    text = "🛒 Savatchada:\n\n"
    total_price = 0

    for name, price, count in items:
        text += f"{count} × {name}\n"
        total_price += int(price) * int(count)

    text += f"\nMahsulotlar: {total_price:,} so'm"

    await message.answer(text, reply_markup=user_karzinka)



@dp.callback_query(lambda c: c.data == "karzink")
async def order_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Telefon raqamingizni yuboring", reply_markup=phone_kb)
    await state.set_state(OrderState.phone)
    await callback.answer()

@dp.message(OrderState.phone, F.contact)
async def get_phone_order(message: Message, state: FSMContext):
    phone = message.contact.phone_number
    await state.update_data(phone=phone)
    await message.answer("Lokatsiya yuboring", reply_markup=location_kb)
    await state.set_state(OrderState.location)

@dp.message(OrderState.location, F.location)
async def get_location_order(message: Message, state: FSMContext):
    data = await state.get_data()
    lat = message.location.latitude
    lon = message.location.longitude
    location = geolocator.reverse(f"{lat}, {lon}")
    address = location.address if location else "Noma'lum"
    
    await state.update_data(address=address)
    await message.answer("💳 Karta raqamini kiriting (16 raqam):")
    await state.set_state(OrderState.card_number)

@dp.message(OrderState.card_number)
async def get_card_number_order(message: Message, state: FSMContext):
    card_number = message.text.replace(" ", "")
    if not card_number.isdigit() or len(card_number) != 16:
        await message.answer("❌ Noto'g'ri karta raqami. Iltimos, 16 raqamli karta raqamini kiriting:")
        return
    
    await state.update_data(card_number=card_number)
    await message.answer("Karta egisining F.I.O-sini kiriting:")
    await state.set_state(OrderState.card_holder)

@dp.message(OrderState.card_holder)
async def get_card_holder_order(message: Message, state: FSMContext):
    card_holder = message.text
    if len(card_holder) < 3 or not any(c.isalpha() for c in card_holder):
        await message.answer("❌ Noto'g'ri ism. Iltimos, haqiqiy ism familiyangizni kiriting:")
        return
    
    await state.update_data(card_holder=card_holder)
    
    data = await state.get_data()
    phone = data.get("phone", "")
    address = data.get("address", "")
    card_number = data.get("card_number", "")
    
    user_id = message.from_user.id
    cursor.execute("SELECT id FROM users WHERE user_id=?", (user_id,))
    user_db_id = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT products.name, products.price, cart.count 
        FROM cart 
        JOIN products ON cart.product = products.id 
        WHERE cart.user=?
    """, (user_db_id,))
    items = cursor.fetchall()
    
    text = "🛒 Buyurtma ma'lumotlari:\n\n"
    total_price = 0
    
    for name_prod, price, count in items:
        text += f"{count} × {name_prod} - {price} so'm\n"
        total_price += int(price) * int(count)
    
    text += f"\nUmumiy narxi: {total_price:,} so'm\n"
    text += f"Telefon: {phone}\n"
    text += f"Manzil: {address}\n"
    text += f"Karta egisi: {card_holder}\n"
    text += f"To'lov usuli: Karta"
    
    kb = get_payment_confirmation_keyboard()
    await message.answer(text, reply_markup=kb)

@dp.callback_query(lambda c: c.data == "confirm_payment")
async def confirm_payment(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    phone = data.get("phone", "")
    address = data.get("address", "")
    card_number = data.get("card_number", "")
    card_holder = data.get("card_holder", "")

    user_id = callback.from_user.id
    cursor.execute("SELECT id, full_name FROM users WHERE user_id=?", (user_id,))
    user = cursor.fetchone()

    if not user:
        await callback.message.answer("❌ Xatolik yuz berdi. Qayta urinib ko'ring.")
        await state.clear()
        return

    user_db_id = user[0]
    full_name = user[1]

    cursor.execute("""
        SELECT products.name, products.price, cart.count
        FROM cart
        JOIN products ON cart.product = products.id
        WHERE cart.user=?
    """, (user_db_id,))
    items = cursor.fetchall()

    text_products = ""
    total = 0

    for n, p, c in items:
        text_products += f"{n} x{c}, "
        total += int(p) * int(c)

    cursor.execute("""
        INSERT INTO orders (user, full_name, phone, address, products, total_price, karta, kart_name, payment_method)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_db_id, full_name, phone, address, text_products, total, card_number, card_holder, "karta"))

    cursor.execute("DELETE FROM cart WHERE user=?", (user_db_id,))
    conn.commit()

    completion_text = f"""✅ Buyurtma qabul qilindi!"""
    
    await callback.message.answer(completion_text,reply_markup=users)
    await state.clear()
    await callback.answer()

@dp.callback_query(lambda c: c.data == "cancel_payment")
async def cancel_payment(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Buyurtma bekor qilindi. Asosiy menyuga qaytdingiz.", reply_markup=users)
    await state.clear()
    await callback.answer()



async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())