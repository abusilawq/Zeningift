import aiosqlite
import uuid
from datetime import datetime
from config import DATABASE_PATH


async def init_db():
    """Database yaratish va jadvallarni sozlash"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # Users jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                is_admin BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Deals jadvali - har bir deal uchun unique ID
        await db.execute("""
            CREATE TABLE IF NOT EXISTS deals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                deal_id TEXT UNIQUE NOT NULL,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                amount REAL NOT NULL,
                status TEXT DEFAULT 'pending',
                comment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        # Payments jadvali - to'lovlarni kuzatish
        await db.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payment_id TEXT UNIQUE NOT NULL,
                deal_id TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                status TEXT DEFAULT 'pending',
                provider_payment_charge_id TEXT,
                telegram_payment_charge_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (deal_id) REFERENCES deals(deal_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        await db.commit()


def generate_deal_id():
    """Unique deal ID yaratish"""
    return f"DEAL-{uuid.uuid4().hex[:8].upper()}"


def generate_payment_id():
    """Unique payment ID yaratish"""
    return f"PAY-{uuid.uuid4().hex[:8].upper()}"


async def add_user(user_id: int, username: str = None, full_name: str = None, is_admin: bool = False):
    """Yangi foydalanuvchi qo'shish"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO users (user_id, username, full_name, is_admin) VALUES (?, ?, ?, ?)",
            (user_id, username, full_name, is_admin)
        )
        await db.commit()


async def get_user(user_id: int):
    """Foydalanuvchi ma'lumotlarini olish"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
            return await cursor.fetchone()


async def is_admin(user_id: int) -> bool:
    """Foydalanuvchi admin ekanligini tekshirish"""
    user = await get_user(user_id)
    return user and user['is_admin']


async def create_deal(user_id: int, title: str, description: str, amount: float, comment: str = None):
    """Yangi deal yaratish"""
    deal_id = generate_deal_id()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """INSERT INTO deals (deal_id, user_id, title, description, amount, comment)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (deal_id, user_id, title, description, amount, comment)
        )
        await db.commit()
    return deal_id


async def get_deal(deal_id: str):
    """Deal ma'lumotlarini olish"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM deals WHERE deal_id = ?", (deal_id,)) as cursor:
            return await cursor.fetchone()


async def get_user_deals(user_id: int):
    """Foydalanuvchi deallarini olish"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM deals WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        ) as cursor:
            return await cursor.fetchall()


async def get_all_deals():
    """Barcha deallarni olish (admin uchun)"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM deals ORDER BY created_at DESC") as cursor:
            return await cursor.fetchall()


async def update_deal_status(deal_id: str, status: str):
    """Deal statusini yangilash"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "UPDATE deals SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE deal_id = ?",
            (status, deal_id)
        )
        await db.commit()


async def create_payment(deal_id: str, user_id: int, amount: float):
    """To'lov yaratish"""
    payment_id = generate_payment_id()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """INSERT INTO payments (payment_id, deal_id, user_id, amount)
               VALUES (?, ?, ?, ?)""",
            (payment_id, deal_id, user_id, amount)
        )
        await db.commit()
    return payment_id


async def get_payment(payment_id: str):
    """To'lov ma'lumotlarini olish"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM payments WHERE payment_id = ?", (payment_id,)) as cursor:
            return await cursor.fetchone()


async def update_payment_status(payment_id: str, status: str, provider_charge_id: str = None,
                                 telegram_charge_id: str = None):
    """To'lov statusini yangilash"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """UPDATE payments SET status = ?, provider_payment_charge_id = ?,
               telegram_payment_charge_id = ? WHERE payment_id = ?""",
            (status, provider_charge_id, telegram_charge_id, payment_id)
        )
        await db.commit()


async def get_deal_payments(deal_id: str):
    """Deal bo'yicha to'lovlarni olish"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM payments WHERE deal_id = ? ORDER BY created_at DESC",
            (deal_id,)
        ) as cursor:
            return await cursor.fetchall()


async def get_statistics():
    """Statistika ma'lumotlarini olish (admin uchun)"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row

        # Umumiy deallar soni
        async with db.execute("SELECT COUNT(*) as total FROM deals") as cursor:
            total_deals = (await cursor.fetchone())['total']

        # Pending deallar
        async with db.execute("SELECT COUNT(*) as total FROM deals WHERE status = 'pending'") as cursor:
            pending_deals = (await cursor.fetchone())['total']

        # Completed deallar
        async with db.execute("SELECT COUNT(*) as total FROM deals WHERE status = 'completed'") as cursor:
            completed_deals = (await cursor.fetchone())['total']

        # Umumiy to'lovlar summasi
        async with db.execute("SELECT SUM(amount) as total FROM payments WHERE status = 'completed'") as cursor:
            total_revenue = (await cursor.fetchone())['total'] or 0

        # Foydalanuvchilar soni
        async with db.execute("SELECT COUNT(*) as total FROM users") as cursor:
            total_users = (await cursor.fetchone())['total']

        return {
            'total_deals': total_deals,
            'pending_deals': pending_deals,
            'completed_deals': completed_deals,
            'total_revenue': total_revenue,
            'total_users': total_users
        }
