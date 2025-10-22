# 🎁 Zeningift Bot

Telegram bot deal va to'lovlarni boshqarish uchun maxsus admin panel bilan.

## ✨ Xususiyatlar

- 📦 **Deal boshqaruvi** - Har bir deal uchun unique ID
- 💳 **To'lov tizimi** - Deal ID orqali to'lovlarni ajratish
- 👨‍💼 **Admin panel** - To'liq boshqaruv paneli
- 📊 **Statistika** - Real-time hisobotlar
- 🔔 **Xabarnomalar** - Yangi deallar va to'lovlar haqida avtomatik xabarlar
- 💬 **Izohlar** - Har bir deal uchun maxsus izoh qo'shish

## 🚀 O'rnatish

### 1. Repository ni klonlash

```bash
git clone <repository-url>
cd Zeningift
```

### 2. Virtual environment yaratish

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# yoki
venv\Scripts\activate  # Windows
```

### 3. Kerakli kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 4. .env faylini sozlash

`.env.example` faylidan nusxa oling:

```bash
cp .env.example .env
```

`.env` faylini tahrirlang:

```env
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=123456789,987654321
PAYMENT_PROVIDER_TOKEN=your_payment_token_here
```

#### Bot token olish:

1. Telegram'da [@BotFather](https://t.me/botfather) ga yozing
2. `/newbot` komandasini yuboring
3. Bot nomini va username'ini kiriting
4. BotFather sizga token beradi

#### Admin ID olish:

1. [@userinfobot](https://t.me/userinfobot) ga yozing
2. Bot sizning ID'ingizni ko'rsatadi
3. Bir nechta admin bo'lsa, vergul bilan ajrating: `123456789,987654321`

### 5. Botni ishga tushirish

```bash
python bot.py
```

## 📖 Foydalanish

### Oddiy foydalanuvchilar uchun:

1. **Bot bilan boshlash**: `/start` komandasi
2. **Yangi deal yaratish**:
   - "➕ Yangi deal yaratish" tugmasini bosing
   - Deal nomi, tavsif, summa va izohni kiriting
   - Unique Deal ID oling
3. **Deallarni ko'rish**: "📦 Mening deallarim"
4. **To'lov qilish**: Deal tanlang va "💳 To'lov qilish" tugmasini bosing

### Admin uchun:

1. **Admin panel**: "👨‍💼 Admin panel" tugmasi
2. **Statistika**: Jami deallar, to'lovlar, foydalanuvchilar
3. **Barcha deallar**: Barcha foydalanuvchilarning deallari
4. **Deal tasdiqlash/Rad etish**: Yangi deallarni boshqarish

## 🗂️ Loyiha strukturi

```
Zeningift/
├── bot.py              # Asosiy bot fayli
├── config.py           # Konfiguratsiya sozlamalari
├── database.py         # Database funksiyalari
├── keyboards.py        # Telegram klaviatualari
├── requirements.txt    # Python kutubxonalari
├── .env               # Muhit o'zgaruvchilari (yaratiladi)
├── .env.example       # .env namunasi
├── .gitignore         # Git ignore sozlamalari
└── README.md          # Ushbu fayl
```

## 💾 Database strukturi

### `users` jadvali
- `user_id` - Telegram user ID
- `username` - Foydalanuvchi username
- `full_name` - To'liq ismi
- `is_admin` - Admin huquqi
- `created_at` - Qo'shilgan vaqt

### `deals` jadvali
- `id` - Auto-increment ID
- `deal_id` - Unique deal ID (DEAL-XXXXXXXX)
- `user_id` - Foydalanuvchi ID
- `title` - Deal nomi
- `description` - Tavsif
- `amount` - Summa
- `status` - Status (pending, approved, rejected, completed, cancelled)
- `comment` - Maxsus izoh
- `created_at` - Yaratilgan vaqt
- `updated_at` - Yangilangan vaqt

### `payments` jadvali
- `id` - Auto-increment ID
- `payment_id` - Unique payment ID (PAY-XXXXXXXX)
- `deal_id` - Deal ID
- `user_id` - Foydalanuvchi ID
- `amount` - To'lov summasi
- `status` - Status (pending, completed, failed)
- `provider_payment_charge_id` - Payment provider ID
- `telegram_payment_charge_id` - Telegram payment ID
- `created_at` - Yaratilgan vaqt

## 🔐 Xavfsizlik

- `.env` fayli `.gitignore` da
- Faqat adminlar admin paneliga kirish huquqiga ega
- Har bir deal va to'lov unique ID bilan
- Database SQLite (production uchun PostgreSQL tavsiya etiladi)

## 🛠️ Texnologiyalar

- **Python 3.8+**
- **aiogram 3.3.0** - Telegram Bot API
- **aiosqlite** - Async SQLite
- **python-dotenv** - Environment variables

## 📝 To'lov qilish jarayoni

1. Foydalanuvchi deal yaratadi → Unique Deal ID olinadi
2. Foydalanuvchi "To'lov qilish" tugmasini bosadi
3. Sistema yangi Payment ID yaratadi (Deal ID bilan bog'langan)
4. To'lov amalga oshiriladi (Payment ID orqali aniqlanadi)
5. Admin to'lovni tasdiqlaydi
6. Deal statusi "completed" ga o'zgaradi

## 🤝 Qo'llab-quvvatlash

Savollar yoki muammolar bo'lsa, Issue oching yoki admin bilan bog'laning.

## 📜 Litsenziya

MIT License

---

**Zeningift Bot** - To'lovlarni oson boshqaring! 🎁
