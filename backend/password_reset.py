"""
Password reset with a 6-digit code sent by Gmail.

.env (in backend/ or in the folder above it):
    SMTP_USER=your.address@gmail.com
    SMTP_PASSWORD=your16characterapppassword

Test the email alone (from the backend folder):
    python password_reset.py your.real@email.com
"""
import hashlib
import hmac
import os
import secrets
import smtplib
import sys
from datetime import datetime, timedelta
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

from dotenv import load_dotenv
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi_users.exceptions import InvalidPasswordException, UserNotExists
from pydantic import BaseModel, EmailStr
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_async_session
from models import PasswordResetCode
from schemas import UserUpdate
from users import SECRET, get_user_manager

# Load .env from the backend folder first, then from the folder above it,
# no matter where the server was started from.
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / ".env")

CODE_TTL_MINUTES = 10
MAX_ATTEMPTS = 5
RESEND_SECONDS = 60

# Shown once when the backend starts, so you know right away.
if os.getenv("SMTP_USER") and os.getenv("SMTP_PASSWORD"):
    print(f"[MAIL] Email sending is ON (sender: {os.getenv('SMTP_USER')})")
else:
    print(
        "[MAIL] Email sending is OFF: SMTP_USER / SMTP_PASSWORD not found in .env. "
        "Reset codes will only print in this terminal."
    )

router = APIRouter()


class ForgotBody(BaseModel):
    email: EmailStr


class ResetBody(BaseModel):
    email: EmailStr
    code: str
    password: str


def _hash(email: str, code: str) -> str:
    return hashlib.sha256(f"{email}:{code}:{SECRET}".encode()).hexdigest()


def _send_email(to: str, code: str) -> None:
    smtp_user = (os.getenv("SMTP_USER") or "").strip()
    # Google shows app passwords with spaces; they must be removed.
    smtp_password = (os.getenv("SMTP_PASSWORD") or "").replace(" ", "").strip()

    if not smtp_user or not smtp_password:
        print("[MAIL] SMTP_USER / SMTP_PASSWORD not found. Restart the backend after editing .env.")
        print(f"[DEV] Reset code for {to}: {code}")
        return

    msg = EmailMessage()
    msg["Subject"] = "KapeCheck password reset code"
    msg["From"] = formataddr(("KapeCheck", smtp_user))
    msg["To"] = to
    msg.set_content(
        f"Your KapeCheck reset code is:\n\n    {code}\n\n"
        f"It expires in {CODE_TTL_MINUTES} minutes. "
        "If you didn't request this, you can ignore this email."
    )

    last_error = None
    for mode in ("SSL port 465", "STARTTLS port 587"):
        try:
            if mode.startswith("SSL"):
                server = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20)
            else:
                server = smtplib.SMTP("smtp.gmail.com", 587, timeout=20)
                server.starttls()
            with server:
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
            print(f"[MAIL] Reset code sent to {to} (via {mode})")
            return
        except Exception as e:
            last_error = e
            print(f"[MAIL] {mode} failed: {e}")

    print(f"[MAIL] FAILED to send to {to}: {last_error}")
    print(f"[DEV] Reset code for {to}: {code}")


@router.post("/forgot-password", status_code=202)
async def forgot_password(
    body: ForgotBody,
    background: BackgroundTasks,
    session: AsyncSession = Depends(get_async_session),
    user_manager=Depends(get_user_manager),
):
    email = body.email.lower()
    ok = {"detail": "If that email is registered, a code was sent."}

    try:
        user = await user_manager.get_by_email(email)
    except UserNotExists:
        print(f"[MAIL] {email} is not registered, so no code was sent")
        return ok  # same reply so emails can't be probed

    result = await session.execute(
        select(PasswordResetCode)
        .where(PasswordResetCode.email == email)
        .order_by(PasswordResetCode.created_at.desc())
    )
    latest = result.scalars().first()
    if latest and latest.created_at > datetime.utcnow() - timedelta(seconds=RESEND_SECONDS):
        print(f"[MAIL] A code for {email} was requested less than {RESEND_SECONDS} seconds ago, skipped")
        return ok  # too soon, skip

    code = f"{secrets.randbelow(10**6):06d}"

    await session.execute(
        delete(PasswordResetCode).where(PasswordResetCode.email == email)
    )
    session.add(
        PasswordResetCode(
            email=email,
            code_hash=_hash(email, code),
            expires_at=datetime.utcnow() + timedelta(minutes=CODE_TTL_MINUTES),
        )
    )
    await session.commit()

    print(f"[MAIL] Sending a reset code to {user.email} ...")
    background.add_task(_send_email, user.email, code)
    return ok


@router.post("/reset-password")
async def reset_password(
    body: ResetBody,
    session: AsyncSession = Depends(get_async_session),
    user_manager=Depends(get_user_manager),
):
    email = body.email.lower()
    invalid = HTTPException(status_code=400, detail="Invalid or expired code.")

    result = await session.execute(
        select(PasswordResetCode).where(PasswordResetCode.email == email)
    )
    row = result.scalars().first()

    if row is None or row.expires_at < datetime.utcnow() or row.attempts >= MAX_ATTEMPTS:
        raise invalid

    if not hmac.compare_digest(row.code_hash, _hash(email, body.code.strip())):
        row.attempts += 1
        await session.commit()
        raise invalid

    try:
        user = await user_manager.get_by_email(email)
        await user_manager.update(UserUpdate(password=body.password), user, safe=False)
    except UserNotExists:
        raise invalid
    except InvalidPasswordException as e:
        raise HTTPException(status_code=400, detail=str(e.reason))

    await session.execute(
        delete(PasswordResetCode).where(PasswordResetCode.email == email)
    )
    await session.commit()
    return {"detail": "Password updated."}


if __name__ == "__main__":
    # Quick test:  python password_reset.py your.real@email.com
    if len(sys.argv) != 2:
        print("Usage: python password_reset.py recipient@email.com")
    else:
        _send_email(sys.argv[1], "123456")