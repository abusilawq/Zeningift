import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

import config
import database
from keyboards import (
    get_main_menu, get_admin_menu, get_deal_actions_keyboard,
    get_admin_deal_actions_keyboard, get_cancel_keyboard
)

# Logging sozlash
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot va Dispatcher yaratish
bot = Bot(token=config.BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


# FSM states - Deal yaratish uchun
class DealCreation(StatesGroup):
    title = State()
    description = State()
    amount = State()
    comment = State()


# /start komandasi
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user = message.from_user

    # Foydalanuvchini bazaga qo'shish
    is_admin = user.id in config.ADMIN_IDS
    await database.add_user(
        user_id=user.id,
        username=user.username,
        full_name=user.full_name,
        is_admin=is_admin
    )

    welcome_text = f"""
👋 Assalomu alaykum, {user.full_name}!

🎁 Zeningift botiga xush kelibsiz!

Bu bot orqali siz:
• Deallar yaratishingiz
• To'lovlarni boshqarishingiz
• Buyurtmalarni kuzatishingiz mumkin

Boshlash uchun quyidagi tugmalardan birini tanlang 👇
"""

    await message.answer(
        welcome_text,
        reply_markup=get_main_menu(is_admin=is_admin)
    )


# Yordam komandasi
@dp.message(F.text == "ℹ️ Yordam")
async def help_handler(message: types.Message):
    help_text = """
📖 Bot ishlatish bo'yicha qo'llanma:

1️⃣ <b>Yangi deal yaratish</b>
   • "➕ Yangi deal yaratish" tugmasini bosing
   • Deal haqida ma'lumotlarni kiriting
   • Har bir deal maxsus ID oladi

2️⃣ <b>Deallarni ko'rish</b>
   • "📦 Mening deallarim" tugmasini bosing
   • Barcha deallaringiz ro'yxatini ko'rasiz

3️⃣ <b>To'lov qilish</b>
   • Deal tanlang
   • "💳 To'lov qilish" tugmasini bosing
   • To'lov har bir deal ID si bilan ajratiladi

❓ Savollar bo'lsa admin bilan bog'laning!
"""
    await message.answer(help_text, parse_mode="HTML")


# Yangi deal yaratish
@dp.message(F.text == "➕ Yangi deal yaratish")
async def create_deal_start(message: types.Message, state: FSMContext):
    await message.answer(
        "📝 Yangi deal yaratamiz!\n\nDeal nomini kiriting:",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(DealCreation.title)


# Deal nomi
@dp.message(DealCreation.title)
async def process_deal_title(message: types.Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        is_admin = message.from_user.id in config.ADMIN_IDS
        await message.answer(
            "❌ Bekor qilindi!",
            reply_markup=get_main_menu(is_admin=is_admin)
        )
        return

    await state.update_data(title=message.text)
    await message.answer("📄 Deal tavsifini kiriting:")
    await state.set_state(DealCreation.description)


# Deal tavsifi
@dp.message(DealCreation.description)
async def process_deal_description(message: types.Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        is_admin = message.from_user.id in config.ADMIN_IDS
        await message.answer(
            "❌ Bekor qilindi!",
            reply_markup=get_main_menu(is_admin=is_admin)
        )
        return

    await state.update_data(description=message.text)
    await message.answer("💰 Deal summasini kiriting (faqat raqam):")
    await state.set_state(DealCreation.amount)


# Deal summasi
@dp.message(DealCreation.amount)
async def process_deal_amount(message: types.Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        is_admin = message.from_user.id in config.ADMIN_IDS
        await message.answer(
            "❌ Bekor qilindi!",
            reply_markup=get_main_menu(is_admin=is_admin)
        )
        return

    try:
        amount = float(message.text)
        await state.update_data(amount=amount)
        await message.answer("💬 Deal uchun izoh kiriting (yoki '0' bosing):")
        await state.set_state(DealCreation.comment)
    except ValueError:
        await message.answer("❌ Iltimos, to'g'ri summa kiriting (masalan: 100000)")


# Deal izohi
@dp.message(DealCreation.comment)
async def process_deal_comment(message: types.Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        is_admin = message.from_user.id in config.ADMIN_IDS
        await message.answer(
            "❌ Bekor qilindi!",
            reply_markup=get_main_menu(is_admin=is_admin)
        )
        return

    comment = message.text if message.text != "0" else None
    data = await state.get_data()

    # Deal yaratish
    deal_id = await database.create_deal(
        user_id=message.from_user.id,
        title=data['title'],
        description=data['description'],
        amount=data['amount'],
        comment=comment
    )

    await state.clear()

    is_admin = message.from_user.id in config.ADMIN_IDS

    deal_text = f"""
✅ <b>Deal muvaffaqiyatli yaratildi!</b>

🆔 <b>Deal ID:</b> <code>{deal_id}</code>
📦 <b>Nomi:</b> {data['title']}
📄 <b>Tavsif:</b> {data['description']}
💰 <b>Summa:</b> {data['amount']:,.0f} so'm
💬 <b>Izoh:</b> {comment or "Yo'q"}

Deal ID'sini eslab qoling! To'lov qilishda kerak bo'ladi.
"""

    await message.answer(
        deal_text,
        parse_mode="HTML",
        reply_markup=get_main_menu(is_admin=is_admin)
    )

    # Adminlarga xabar yuborish
    for admin_id in config.ADMIN_IDS:
        if admin_id != message.from_user.id:
            try:
                await bot.send_message(
                    admin_id,
                    f"🔔 <b>Yangi deal yaratildi!</b>\n\n{deal_text}",
                    parse_mode="HTML",
                    reply_markup=get_admin_deal_actions_keyboard(deal_id)
                )
            except Exception as e:
                logger.error(f"Admin {admin_id} ga xabar yuborishda xato: {e}")


# Mening deallarim
@dp.message(F.text == "📦 Mening deallarim")
async def my_deals(message: types.Message):
    deals = await database.get_user_deals(message.from_user.id)

    if not deals:
        await message.answer("❌ Sizda hali deallar yo'q.\n\nYangi deal yaratish uchun '➕ Yangi deal yaratish' tugmasini bosing.")
        return

    text = "📦 <b>Sizning deallaringiz:</b>\n\n"

    for deal in deals:
        status_emoji = {
            'pending': '⏳',
            'approved': '✅',
            'rejected': '❌',
            'completed': '✅',
            'cancelled': '❌'
        }.get(deal['status'], '❓')

        text += f"{status_emoji} <b>{deal['title']}</b>\n"
        text += f"   🆔 ID: <code>{deal['deal_id']}</code>\n"
        text += f"   💰 Summa: {deal['amount']:,.0f} so'm\n"
        text += f"   📊 Status: {deal['status']}\n\n"

    await message.answer(text, parse_mode="HTML")

    # Har bir deal uchun tugmalar
    for deal in deals[:5]:  # Faqat 5 ta deal ko'rsatamiz
        keyboard = get_deal_actions_keyboard(deal['deal_id'])
        await message.answer(
            f"🆔 <code>{deal['deal_id']}</code> - {deal['title']}",
            parse_mode="HTML",
            reply_markup=keyboard
        )


# Admin panel
@dp.message(F.text == "👨‍💼 Admin panel")
async def admin_panel(message: types.Message):
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return

    await message.answer(
        "👨‍💼 <b>Admin Panel</b>\n\nKerakli bo'limni tanlang:",
        parse_mode="HTML",
        reply_markup=get_admin_menu()
    )


# Statistika
@dp.message(F.text == "📊 Statistika")
async def statistics(message: types.Message):
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return

    stats = await database.get_statistics()

    text = f"""
📊 <b>Statistika</b>

👥 <b>Foydalanuvchilar:</b> {stats['total_users']}
📦 <b>Jami deallar:</b> {stats['total_deals']}
⏳ <b>Kutilayotgan:</b> {stats['pending_deals']}
✅ <b>Tugallangan:</b> {stats['completed_deals']}
💰 <b>Jami tushum:</b> {stats['total_revenue']:,.0f} so'm
"""

    await message.answer(text, parse_mode="HTML")


# Barcha deallar
@dp.message(F.text == "📋 Barcha deallar")
async def all_deals(message: types.Message):
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return

    deals = await database.get_all_deals()

    if not deals:
        await message.answer("❌ Hali deallar yo'q.")
        return

    text = "📋 <b>Barcha deallar:</b>\n\n"

    for deal in deals[:20]:  # Faqat 20 ta ko'rsatamiz
        user = await database.get_user(deal['user_id'])
        username = user['username'] if user and user['username'] else "Noma'lum"

        status_emoji = {
            'pending': '⏳',
            'approved': '✅',
            'rejected': '❌',
            'completed': '✅',
            'cancelled': '❌'
        }.get(deal['status'], '❓')

        text += f"{status_emoji} <b>{deal['title']}</b>\n"
        text += f"   🆔 ID: <code>{deal['deal_id']}</code>\n"
        text += f"   👤 Foydalanuvchi: @{username}\n"
        text += f"   💰 Summa: {deal['amount']:,.0f} so'm\n"
        text += f"   📊 Status: {deal['status']}\n"
        if deal['comment']:
            text += f"   💬 Izoh: {deal['comment']}\n"
        text += "\n"

    await message.answer(text, parse_mode="HTML")


# Orqaga (admin paneldan)
@dp.message(F.text == "🔙 Orqaga")
async def back_to_main(message: types.Message):
    is_admin = message.from_user.id in config.ADMIN_IDS
    await message.answer(
        "🏠 Asosiy menyu",
        reply_markup=get_main_menu(is_admin=is_admin)
    )


# Callback query handlers
@dp.callback_query(F.data.startswith("detail_"))
async def deal_detail(callback: types.CallbackQuery):
    deal_id = callback.data.split("_")[1]
    deal = await database.get_deal(deal_id)

    if not deal:
        await callback.answer("❌ Deal topilmadi!", show_alert=True)
        return

    user = await database.get_user(deal['user_id'])
    username = user['username'] if user and user['username'] else "Noma'lum"

    text = f"""
📋 <b>Deal ma'lumotlari</b>

🆔 <b>ID:</b> <code>{deal['deal_id']}</code>
👤 <b>Foydalanuvchi:</b> @{username}
📦 <b>Nomi:</b> {deal['title']}
📄 <b>Tavsif:</b> {deal['description']}
💰 <b>Summa:</b> {deal['amount']:,.0f} so'm
📊 <b>Status:</b> {deal['status']}
💬 <b>Izoh:</b> {deal['comment'] or "Yo'q"}
📅 <b>Yaratilgan:</b> {deal['created_at']}
"""

    # To'lovlar ma'lumotini qo'shamiz
    payments = await database.get_deal_payments(deal_id)
    if payments:
        text += f"\n💳 <b>To'lovlar ({len(payments)}):</b>\n"
        for payment in payments:
            text += f"   • {payment['payment_id']}: {payment['amount']:,.0f} so'm ({payment['status']})\n"

    await callback.message.answer(text, parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("pay_"))
async def process_payment(callback: types.CallbackQuery):
    deal_id = callback.data.split("_")[1]
    deal = await database.get_deal(deal_id)

    if not deal:
        await callback.answer("❌ Deal topilmadi!", show_alert=True)
        return

    if deal['status'] == 'completed':
        await callback.answer("✅ Bu deal allaqachon to'langan!", show_alert=True)
        return

    # To'lov yaratish
    payment_id = await database.create_payment(
        deal_id=deal_id,
        user_id=callback.from_user.id,
        amount=deal['amount']
    )

    text = f"""
💳 <b>To'lov ma'lumotlari</b>

🆔 <b>Deal ID:</b> <code>{deal_id}</code>
🧾 <b>To'lov ID:</b> <code>{payment_id}</code>
💰 <b>Summa:</b> {deal['amount']:,.0f} so'm

📝 <b>To'lov qilish uchun quyidagi ma'lumotlarni ishlatiling:</b>
Deal ID va To'lov ID ni eslab qoling!

To'lovni amalga oshirgandan so'ng admin tasdiqlaydi.
"""

    await callback.message.answer(text, parse_mode="HTML")
    await callback.answer("💳 To'lov yaratildi!")

    # Adminlarga xabar
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                f"💳 <b>Yangi to'lov!</b>\n\n{text}",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Admin {admin_id} ga xabar yuborishda xato: {e}")


@dp.callback_query(F.data.startswith("approve_"))
async def approve_deal(callback: types.CallbackQuery):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Sizda admin huquqlari yo'q!", show_alert=True)
        return

    deal_id = callback.data.split("_")[1]
    await database.update_deal_status(deal_id, 'approved')

    deal = await database.get_deal(deal_id)

    await callback.answer("✅ Deal tasdiqlandi!")
    await callback.message.edit_text(
        f"{callback.message.text}\n\n✅ <b>TASDIQLANDI</b>",
        parse_mode="HTML"
    )

    # Foydalanuvchiga xabar
    try:
        await bot.send_message(
            deal['user_id'],
            f"✅ <b>Sizning dealingiz tasdiqlandi!</b>\n\n🆔 Deal ID: <code>{deal_id}</code>",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Foydalanuvchiga xabar yuborishda xato: {e}")


@dp.callback_query(F.data.startswith("reject_"))
async def reject_deal(callback: types.CallbackQuery):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Sizda admin huquqlari yo'q!", show_alert=True)
        return

    deal_id = callback.data.split("_")[1]
    await database.update_deal_status(deal_id, 'rejected')

    deal = await database.get_deal(deal_id)

    await callback.answer("❌ Deal rad etildi!")
    await callback.message.edit_text(
        f"{callback.message.text}\n\n❌ <b>RAD ETILDI</b>",
        parse_mode="HTML"
    )

    # Foydalanuvchiga xabar
    try:
        await bot.send_message(
            deal['user_id'],
            f"❌ <b>Sizning dealingiz rad etildi!</b>\n\n🆔 Deal ID: <code>{deal_id}</code>",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Foydalanuvchiga xabar yuborishda xato: {e}")


@dp.callback_query(F.data.startswith("cancel_"))
async def cancel_deal(callback: types.CallbackQuery):
    deal_id = callback.data.split("_")[1]
    deal = await database.get_deal(deal_id)

    if not deal:
        await callback.answer("❌ Deal topilmadi!", show_alert=True)
        return

    if deal['user_id'] != callback.from_user.id and callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Bu deal sizniki emas!", show_alert=True)
        return

    await database.update_deal_status(deal_id, 'cancelled')

    await callback.answer("✅ Deal bekor qilindi!")
    await callback.message.edit_text(
        f"{callback.message.text}\n\n🚫 <b>BEKOR QILINDI</b>",
        parse_mode="HTML"
    )


# Bot ishga tushirish
async def main():
    logger.info("Bot ishga tushmoqda...")

    # Database yaratish
    await database.init_db()
    logger.info("Database tayyor!")

    # Adminlarni bazaga qo'shamiz
    for admin_id in config.ADMIN_IDS:
        await database.add_user(admin_id, is_admin=True)

    logger.info(f"Adminlar qo'shildi: {config.ADMIN_IDS}")

    # Bot ishga tushishi
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi!")
