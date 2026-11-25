from datetime import datetime

from fastapi import APIRouter, Depends, Query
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
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
):
    """The current user's past classifications, newest first."""
    result = await session.execute(_history_query(user.id).limit(limit).offset(offset))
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