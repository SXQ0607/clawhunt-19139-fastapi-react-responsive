"""出差申请接口（跨端：桌面与手机共用同一套 API）。"""
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..db import get_conn

router = APIRouter(prefix="/api")

STATUSES = ("pending", "approved", "rejected")


class RequestCreate(BaseModel):
    applicant: str = Field(min_length=1, max_length=40)
    from_city: str = Field(min_length=1, max_length=40)
    to_city: str = Field(min_length=1, max_length=40)
    purpose: str = Field(min_length=1, max_length=120)
    amount: float = Field(default=0, ge=0)


class StatusUpdate(BaseModel):
    status: str = Field(pattern="^(pending|approved|rejected)$")


@router.get("/requests")
def list_requests(status: str | None = None):
    conn = get_conn()
    try:
        if status:
            rows = conn.execute(
                "SELECT id, applicant, from_city, to_city, purpose, amount, status, created_at "
                "FROM requests WHERE status = ? ORDER BY id DESC", (status,)).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, applicant, from_city, to_city, purpose, amount, status, created_at "
                "FROM requests ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


@router.get("/requests/{rid}")
def get_request(rid: int):
    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM requests WHERE id = ?", (rid,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="request not found")
        return dict(row)
    finally:
        conn.close()


@router.post("/requests", status_code=201)
def create_request(p: RequestCreate):
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO requests(applicant, from_city, to_city, purpose, amount, status, created_at) "
            "VALUES (?, ?, ?, ?, ?, 'pending', ?)",
            (p.applicant, p.from_city, p.to_city, p.purpose, p.amount,
             datetime.now(timezone.utc).isoformat()))
        conn.commit()
        row = conn.execute("SELECT * FROM requests WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)
    finally:
        conn.close()


@router.patch("/requests/{rid}")
def update_status(rid: int, body: StatusUpdate):
    conn = get_conn()
    try:
        conn.execute("UPDATE requests SET status = ? WHERE id = ?", (body.status, rid))
        conn.commit()
        row = conn.execute("SELECT * FROM requests WHERE id = ?", (rid,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="request not found")
        return dict(row)
    finally:
        conn.close()
