"""
POST /auth/google  (FastAPI + fastapi-users), matched to your project:
  - get_user_manager / get_jwt_strategy come from users.py
  - UserCreate comes from schemas.py

Needs:  pip install httpx google-auth requests
"""
import secrets

import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi_users import exceptions
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from pydantic import BaseModel

from schemas import UserCreate
from users import get_jwt_strategy, get_user_manager

router = APIRouter()

# Your *Web application* client ID (found in your Google sign-in log).
# Double-check it matches Google Cloud Console > Google Auth Platform > Clients.
GOOGLE_CLIENT_ID = (
    "1040010842700-i5p2qbp02hgei2jqmib803dc600fdnek.apps.googleusercontent.com"
)


class GoogleLoginIn(BaseModel):
    id_token: str | None = None      # sent by mobile
    access_token: str | None = None  # sent by web


async def _email_from_google(payload: GoogleLoginIn) -> str:
    """Verify the token with Google and return the user's verified email."""
    if payload.id_token:
        try:
            info = google_id_token.verify_oauth2_token(
                payload.id_token, google_requests.Request(), GOOGLE_CLIENT_ID
            )
        except ValueError:
            raise HTTPException(401, "Invalid Google token")
        if not info.get("email_verified"):
            raise HTTPException(401, "Google email not verified")
        return info["email"]

    if payload.access_token:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                "https://oauth2.googleapis.com/tokeninfo",
                params={"access_token": payload.access_token},
            )
        if r.status_code != 200:
            raise HTTPException(401, "Invalid Google token")
        info = r.json()
        # The token must have been issued to YOUR client, not another app.
        if info.get("aud") != GOOGLE_CLIENT_ID:
            raise HTTPException(401, "Token was not issued for this app")
        if str(info.get("email_verified")).lower() != "true":
            raise HTTPException(401, "Google email not verified")
        return info["email"]

    raise HTTPException(400, "No Google token provided")


@router.post("/auth/google")
async def google_login(
    payload: GoogleLoginIn,
    user_manager=Depends(get_user_manager),
    strategy=Depends(get_jwt_strategy),
):
    email = await _email_from_google(payload)

    # Find the user by email, or create one on first Google login.
    try:
        user = await user_manager.get_by_email(email)
    except exceptions.UserNotExists:
        base_username = email.split("@")[0]
        user = None
        for username in (base_username, f"{base_username}_{secrets.token_hex(2)}"):
            try:
                user = await user_manager.create(
                    UserCreate(
                        email=email,
                        username=username,
                        password=secrets.token_urlsafe(32) + "Aa1",  # random, passes the password rule, never used
                    ),
                    safe=True,
                )
                break
            except Exception as e:  # e.g. username already taken
                print(f"Google signup: could not create '{username}': {e}")
        if user is None:
            raise HTTPException(500, "Could not create the account")

    if not user.is_active:
        raise HTTPException(400, "This account is inactive")

    token = await strategy.write_token(user)
    return {"access_token": token, "token_type": "bearer"}