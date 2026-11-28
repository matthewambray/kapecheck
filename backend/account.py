from fastapi import APIRouter, Depends, HTTPException
from fastapi_users.exceptions import InvalidPasswordException
from pydantic import BaseModel

from models import User
from schemas import UserUpdate
from users import current_active_user, get_user_manager

router = APIRouter()


class ChangePasswordIn(BaseModel):
    current_password: str
    new_password: str


@router.post("/change-password")
async def change_password(
    body: ChangePasswordIn,
    user: User = Depends(current_active_user),
    user_manager=Depends(get_user_manager),
):
    """Update: a logged-in user changes their own password.
    The current password must be correct, and the new one follows the same
    rules as sign-up (8+ characters, one uppercase letter, one number)."""
    verified, _ = user_manager.password_helper.verify_and_update(
        body.current_password, user.hashed_password
    )
    if not verified:
        raise HTTPException(status_code=400, detail="Current password is incorrect.")
    if body.current_password == body.new_password:
        raise HTTPException(status_code=400, detail="The new password must be different from the current one.")
    try:
        await user_manager.update(UserUpdate(password=body.new_password), user, safe=False)
    except InvalidPasswordException as e:
        raise HTTPException(status_code=400, detail=str(e.reason))
    return {"detail": "Password updated."}
