import sqlite3

# =========================
# データベースを作る
# =========================
def init_db():

    conn = sqlite3.connect("baseball.db")

    # 測定記録
    conn.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player TEXT,
            speed50 REAL,
            pitching_speed REAL,
            throw_distance REAL,
            measurement_date TEXT
        )
    """)

    # 選手プロフィール
    conn.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player TEXT UNIQUE,
            grade INTEGER,
            number INTEGER,
            position TEXT
        )
    """)

    # 古いDBにpitching_speedがない場合
    try:
        conn.execute(
            "ALTER TABLE records ADD COLUMN pitching_speed REAL"
        )
    except sqlite3.OperationalError:
        pass

    # 古いDBにthrow_distanceがない場合
    try:
        conn.execute(
            "ALTER TABLE records ADD COLUMN throw_distance REAL"
        )
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()