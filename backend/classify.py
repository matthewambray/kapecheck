import os
import uuid
import random
from datetime import datetime

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_async_session
from models import User, BeanType, DefectCategory, ClassificationHistory
from users import current_active_user
from image_utils import preprocess_image_bytes

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/jpg"}


@router.post("/classify")
async def classify_bean(
    file: UploadFile = File(...),
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG and PNG images are supported.",
        )

    image_bytes = await file.read()

    try:
        preprocess_image_bytes(image_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    file_extension = os.path.splitext(file.filename)[1] or ".jpg"
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as f:
        f.write(image_bytes)

    # PLACEHOLDER RESULT: picks a random bean type and defect category
    # with a random confidence percentage, standing in for the real CNN
    # model until it's trained and wired in here. Everything else in
    # this endpoint (auth, validation, OpenCV preprocessing, saving to
    # PostgreSQL) is the real, permanent pipeline.
    bean_types_result = await session.execute(select(BeanType))
    bean_types = bean_types_result.scalars().all()

    defect_categories_result = await session.execute(select(DefectCategory))
    defect_categories = defect_categories_result.scalars().all()

    if not bean_types or not defect_categories:
        raise HTTPException(
            status_code=500,
            detail="No bean types or defect categories found. Seed the database first.",
        )

    chosen_bean_type = random.choice(bean_types)
    chosen_defect = random.choice(defect_categories)
    confidence = round(random.uniform(70.0, 99.0), 2)

    new_record = ClassificationHistory(
        user_id=user.id,
        image_path=file_path,
        bean_type_id=chosen_bean_type.bean_type_id,
        defect_id=chosen_defect.defect_id,
        confidence_percentage=confidence,
        date_time=datetime.utcnow(),
    )
    session.add(new_record)
    await session.commit()
    await session.refresh(new_record)

    return {
        "classification_id": new_record.classification_id,
        "bean_type": chosen_bean_type.bean_type_name,
        "defect_category": chosen_defect.defect_name,
        "confidence_percentage": confidence,
        "image_path": file_path,
        "date_time": new_record.date_time.isoformat(),
    }