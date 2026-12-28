"""种子数据：首次启动写入 3 条出差申请（幂等）。"""
from .db import get_conn, init_db

SEEDS = [
    ("张伟", "上海", "北京", "客户拜访", 1200.0, "pending"),
    ("李娜", "北京", "成都", "产线验收", 1850.0, "approved"),
    ("王强", "深圳", "杭州", "技术交流", 980.0, "pending"),
]


def ensure_seed():
    init_db()
    conn = get_conn()
    try:
        n = conn.execute("SELECT COUNT(*) AS c FROM requests").fetchone()["c"]
        if n == 0:
            for a in SEEDS:
                conn.execute(
                    "INSERT INTO requests(applicant, from_city, to_city, purpose, amount, status, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, datetime('now'))", a)
            conn.commit()
    finally:
        conn.close()
