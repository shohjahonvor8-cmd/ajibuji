from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from data import cursor

phone_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Telefon raqam yuborish", request_contact=True)]],
    resize_keyboard=True
)

location_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Lokatsiya yuborish", request_location=True)]],
    resize_keyboard=True
)

admin_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Kategoriya qo'shish"), KeyboardButton(text="Maxsulot qo'shish")],
        [KeyboardButton(text="Reklama yuborish")]
    ],
    resize_keyboard=True
)

def get_categories_keyboard():
    cursor.execute("SELECT name FROM categories")
    categories = cursor.fetchall()  

    
    buttons = [InlineKeyboardButton(text=cat[0], callback_data=f"category_{cat[0]}") for cat in categories]

    inline_kb = InlineKeyboardMarkup(
        inline_keyboard=[buttons[i:i+2] for i in range(0, len(buttons), 2)]
    )
    return inline_kb


users = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🍕menu"),KeyboardButton(text="🛒savat")],
        [KeyboardButton(text="🛍buyurtmalarim")]
        
    ],
    resize_keyboard=True
)

def get_categories_keyboard():
    cursor.execute("SELECT name FROM categories")
    categories = cursor.fetchall()
    if not categories:
        return None
    buttons = [InlineKeyboardButton(text=cat[0], callback_data=f"user_category_{cat[0]}") for cat in categories]
    inline_kb = InlineKeyboardMarkup(inline_keyboard=[buttons[i:i+2] for i in range(0, len(buttons), 2)])
    return inline_kb

def get_products_keyboard(category_name):
    cursor.execute("SELECT id, name FROM products WHERE category=?", (category_name,))
    products = cursor.fetchall()
    if not products:
        return None
    buttons = [InlineKeyboardButton(text=p[1], callback_data=f"user_product_{p[0]}") for p in products]
    inline_kb = InlineKeyboardMarkup(inline_keyboard=[buttons[i:i+1] for i in range(0, len(buttons), 1)])
    return inline_kb

def get_product_buttons(product_id):
    buttons = [
        [InlineKeyboardButton(text="🛒 Savatga qo'shish", callback_data=f"add_to_cart_{product_id}")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_categories")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_quantity_buttons(product_id, quantity=1):
    """
    Mahsulotni savatga qo'shishda +/- tugmalar bilan miqdorni boshqarish.
    """
    buttons = [
        [
            InlineKeyboardButton(text="➖", callback_data=f"decrease_{product_id}"),
            InlineKeyboardButton(text=str(quantity), callback_data="quantity_display"),
            InlineKeyboardButton(text="➕", callback_data=f"increase_{product_id}")
        ],
        [
            InlineKeyboardButton(text="🛒 Savatga qo'shish", callback_data=f"add_to_cart_{product_id}_{quantity}")
          
        ],
        [  InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_categories")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


user_karzinka = InlineKeyboardMarkup(
inline_keyboard=[
        [
           InlineKeyboardButton(text="🛍buyurtma berish", callback_data="karzink") 
        ]
]
)

def get_ad_type_keyboard():
    buttons = [
        [InlineKeyboardButton(text="Video", callback_data="ad_video")],
        [InlineKeyboardButton(text="Rasm", callback_data="ad_image")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_payment_confirmation_keyboard():
    buttons = [
        [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="confirm_payment")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_payment")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

