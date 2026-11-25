import hashlib
import hmac
import os
import secrets
import smtplib
from datetime import datetime, timedelta
from email.message import EmailMessage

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

load_dotenv()

CODE_TTL_MINUTES = 10
MAX_ATTEMPTS = 5
RESEND_SECONDS = 60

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
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")

    # No SMTP configured: print the code in the terminal (handy for testing)
    if not smtp_user or not smtp_password:
        print(f"[DEV] Password reset code for {to}: {code}")
        return

    msg = EmailMessage()
    msg["Subject"] = "KapeCheck password reset code"
    msg["From"] = smtp_user
    msg["To"] = to
    msg.set_content(
        f"Your KapeCheck reset code is:\n\n    {code}\n\n"
        f"It expires in {CODE_TTL_MINUTES} minutes. "
        "If you didn't request this, you can ignore this email."
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(smtp_user, smtp_password)
        server.send_message(msg)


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
        return ok  # same response so emails can't be probed

    result = await session.execute(
        select(PasswordResetCode)
        .where(PasswordResetCode.email == email)
        .order_by(PasswordResetCode.created_at.desc())
    )
    latest = result.scalars().first()
    if latest and latest.created_at > datetime.utcnow() - timedelta(seconds=RESEND_SECONDS):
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