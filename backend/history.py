import os
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_async_session
from models import User, BeanType, DefectCategory, ClassificationHistory
from users import current_active_user

router = APIRouter()


def _row_to_dict(record, bean_type_name, defect_name):
    return {
        "classification_id": record.classification_id,
        "bean_type": bean_type_name,
        "defect_category": defect_name,
        "confidence": record.confidence_percentage,
        "date_time": record.date_time.isoformat(),
    }


def _history_query(user_id):
    return (
        select(ClassificationHistory, BeanType.bean_type_name, DefectCategory.defect_name)
        .join(BeanType, ClassificationHistory.bean_type_id == BeanType.bean_type_id)
        .join(DefectCategory, ClassificationHistory.defect_id == DefectCategory.defect_id)
        .where(ClassificationHistory.user_id == user_id)
        .order_by(ClassificationHistory.date_time.desc())
    )


@router.get("/history")
async def list_history(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    bean_type: str | None = Query(None, description="Filter: Arabica or Robusta"),
    defect: str | None = Query(None, description="Filter: Normal, Broken, Discolored or Insect-Damaged"),
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
):
    """The current user's past classifications, newest first. Optional filters."""
    query = _history_query(user.id)
    if bean_type:
        query = query.where(BeanType.bean_type_name == bean_type)
    if defect:
        query = query.where(DefectCategory.defect_name == defect)
    result = await session.execute(query.limit(limit).offset(offset))
    return [_row_to_dict(r, b, d) for r, b, d in result.all()]


@router.get("/dashboard")
async def dashboard(
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
):
    """Everything the dashboard screen needs in one call."""
    # Count per defect category (only categories this user has actually used).
    counts_result = await session.execute(
        select(DefectCategory.defect_name, func.count(ClassificationHistory.classification_id))
        .join(ClassificationHistory, ClassificationHistory.defect_id == DefectCategory.defect_id)
        .where(ClassificationHistory.user_id == user.id)
        .group_by(DefectCategory.defect_name)
    )
    distribution = [{"name": name, "count": count} for name, count in counts_result.all()]

    total = sum(item["count"] for item in distribution)
    normal = sum(item["count"] for item in distribution if item["name"] == "Normal")

    month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_result = await session.execute(
        select(func.count(ClassificationHistory.classification_id)).where(
            ClassificationHistory.user_id == user.id,
            ClassificationHistory.date_time >= month_start,
        )
    )
    this_month = month_result.scalar_one()

    recent_result = await session.execute(_history_query(user.id).limit(5))
    recent = [_row_to_dict(r, b, d) for r, b, d in recent_result.all()]

    return {
        "username": user.username,
        "total": total,
        "normal": normal,
        "defective": total - normal,
        "this_month": this_month,
        "distribution": distribution,
        "recent": recent,
    }


@router.get("/images/{classification_id}")
async def get_classification_image(
    classification_id: int,
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
):
    """Returns the uploaded photo for one of the current user's records.
    Only the owner can fetch it, so uploads are never public."""
    result = await session.execute(
        select(ClassificationHistory).where(
            ClassificationHistory.classification_id == classification_id,
            ClassificationHistory.user_id == user.id,
        )
    )
    record = result.scalar_one_or_none()
    if record is None or not os.path.isfile(record.image_path):
        raise HTTPException(status_code=404, detail="Image not found.")
    return FileResponse(record.image_path)


async def _get_own_record(session: AsyncSession, classification_id: int, user_id):
    result = await session.execute(
        select(ClassificationHistory).where(
            ClassificationHistory.classification_id == classification_id,
            ClassificationHistory.user_id == user_id,
        )
    )
    record = result.scalar_one_or_none()
    if record is None:
        # Same answer for "does not exist" and "belongs to someone else".
        raise HTTPException(status_code=404, detail="Record not found.")
    return record


@router.delete("/history/{classification_id}", status_code=204)
async def delete_classification(
    classification_id: int,
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
):
    """Delete one of the current user's records and its saved photo."""
    record = await _get_own_record(session, classification_id, user.id)
    image_path = record.image_path
    await session.delete(record)
    await session.commit()
    try:
        if image_path and os.path.isfile(image_path):
            os.remove(image_path)
    except OSError:
        pass  # the record is gone; a leftover file is not worth failing the request
    return Response(status_code=204)


class CorrectionIn(BaseModel):
    defect_category: str


@router.patch("/history/{classification_id}")
async def correct_classification(
    classification_id: int,
    body: CorrectionIn,
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
):
    """Update: the user corrects the defect category the model predicted."""
    defect_result = await session.execute(
        select(DefectCategory).where(DefectCategory.defect_name == body.defect_category)
    )
    defect = defect_result.scalar_one_or_none()
    if defect is None:
        raise HTTPException(status_code=400, detail="Unknown defect category.")
    record = await _get_own_record(session, classification_id, user.id)
    record.defect_id = defect.defect_id
    await session.commit()
    return {"classification_id": record.classification_id, "defect_category": defect.defect_name}
