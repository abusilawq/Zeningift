from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_main_menu(is_admin=False):
    """Asosiy menyu klaviaturasi"""
    keyboard = [
        [KeyboardButton(text="📦 Mening deallarim")],
        [KeyboardButton(text="➕ Yangi deal yaratish")],
        [KeyboardButton(text="ℹ️ Yordam")]
    ]

    if is_admin:
        keyboard.append([KeyboardButton(text="👨‍💼 Admin panel")])

    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_admin_menu():
    """Admin panel klaviaturasi"""
    keyboard = [
        [KeyboardButton(text="📊 Statistika")],
        [KeyboardButton(text="📋 Barcha deallar")],
        [KeyboardButton(text="👥 Foydalanuvchilar")],
        [KeyboardButton(text="🔙 Orqaga")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_deal_actions_keyboard(deal_id: str):
    """Deal uchun amallar klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="💳 To'lov qilish", callback_data=f"pay_{deal_id}"),
            InlineKeyboardButton(text="📋 Batafsil", callback_data=f"detail_{deal_id}")
        ],
        [
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"cancel_{deal_id}")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_admin_deal_actions_keyboard(deal_id: str):
    """Admin uchun deal amallar klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"approve_{deal_id}"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data=f"reject_{deal_id}")
        ],
        [
            InlineKeyboardButton(text="📋 Batafsil", callback_data=f"detail_{deal_id}")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_cancel_keyboard():
    """Bekor qilish klaviaturasi"""
    keyboard = [[KeyboardButton(text="❌ Bekor qilish")]]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
