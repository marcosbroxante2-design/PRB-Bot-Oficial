import aiosqlite
from config import DATABASE_PATH

async def init_db():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                user_id INTEGER PRIMARY KEY,
                discord_name TEXT NOT NULL,
                full_name TEXT NOT NULL,
                city TEXT NOT NULL,
                state TEXT NOT NULL,
                contact TEXT,
                status TEXT NOT NULL DEFAULT 'Pendente',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                reviewed_by INTEGER,
                reviewed_at TEXT
            )
        """)
        await db.commit()

async def create_application(user_id, discord_name, full_name, city, state, contact):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            INSERT INTO applications
            (user_id, discord_name, full_name, city, state, contact, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Pendente')
            ON CONFLICT(user_id) DO UPDATE SET
                discord_name=excluded.discord_name,
                full_name=excluded.full_name,
                city=excluded.city,
                state=excluded.state,
                contact=excluded.contact,
                status='Pendente',
                created_at=CURRENT_TIMESTAMP,
                reviewed_by=NULL,
                reviewed_at=NULL
        """, (user_id, discord_name, full_name, city, state, contact))
        await db.commit()

async def get_application(user_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM applications WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return dict(row) if row else None

async def list_applications(status=None, limit=25):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        if status:
            cur = await db.execute(
                "SELECT * FROM applications WHERE status=? ORDER BY created_at DESC LIMIT ?",
                (status, limit)
            )
        else:
            cur = await db.execute(
                "SELECT * FROM applications ORDER BY created_at DESC LIMIT ?", (limit,)
            )
        return [dict(r) for r in await cur.fetchall()]

async def review_application(user_id, status, reviewer_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cur = await db.execute("""
            UPDATE applications SET status=?, reviewed_by=?, reviewed_at=CURRENT_TIMESTAMP
            WHERE user_id=?
        """, (status, reviewer_id, user_id))
        await db.commit()
        return cur.rowcount > 0

async def delete_application(user_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM applications WHERE user_id=?", (user_id,))
        await db.commit()
