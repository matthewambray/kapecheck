import os
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_async_session
from models import User, BeanType, DefectCategory, ClassificationHistory
from users import current_active_user
from image_utils import decode_image_bytes
from bean_prep import prepare_crop, to_tensor
from bean_gate import looks_like_bean
from ml_models import bean_type_model, bean_type_classes, defect_enhanced_model, defect_enhanced_classes, predict

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/jpg"}

NO_BEAN_MESSAGE = "No coffee bean detected. Place one bean on a plain light background and retake the photo."
MIN_BEAN_TYPE_CONFIDENCE = 70.0   # below this the bean-type answer is too unsure to show
MIN_DEFECT_CONFIDENCE = 45.0      # four classes: 25% is random guessing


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

    # Confirm it's a genuinely valid image before doing anything else (decoded once, reused below).
    try:
        image = decode_image_bytes(image_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Same preprocessing the models were trained on: paper normalization + bean crop.
    crop = prepare_crop(image)
    if crop is None:
        raise HTTPException(status_code=422, detail=NO_BEAN_MESSAGE)

    # "Is this a coffee bean at all?" (skipped with a startup warning if bean_gate.pt is missing)
    is_bean, _gate_p, _gate_threshold = looks_like_bean(to_tensor(crop, equalize=False))
    if not is_bean:
        raise HTTPException(status_code=422, detail=NO_BEAN_MESSAGE)

    # The bean-type model was trained on brightness-equalized crops; the defect model was not.
    bean_type_name, bean_type_confidence = predict(
        bean_type_model, bean_type_classes, to_tensor(crop, equalize=True))
    if bean_type_confidence < MIN_BEAN_TYPE_CONFIDENCE:
        raise HTTPException(
            status_code=422,
            detail=(
                f"The bean type is uncertain ({bean_type_confidence}% for {bean_type_name}). "
                f"Retake the photo: one bean, centered, plain light background, even lighting."
            ),
        )

    defect_name, defect_confidence = predict(
        defect_enhanced_model, defect_enhanced_classes, to_tensor(crop, equalize=False))
    if defect_confidence < MIN_DEFECT_CONFIDENCE:
        raise HTTPException(
            status_code=422,
            detail=(
                f"The defect result is uncertain ({defect_confidence}% for {defect_name}). "
                f"Retake the photo: one bean, centered, plain light background, even lighting."
            ),
        )

    bean_type_result = await session.execute(
        select(BeanType).where(BeanType.bean_type_name == bean_type_name)
    )
    chosen_bean_type = bean_type_result.scalar_one_or_none()

    defect_result = await session.execute(
        select(DefectCategory).where(DefectCategory.defect_name == defect_name)
    )
    chosen_defect = defect_result.scalar_one_or_none()

    if chosen_bean_type is None or chosen_defect is None:
        raise HTTPException(
            status_code=500,
            detail=(
                f"Predicted class not found in database "
                f"(bean_type='{bean_type_name}', defect='{defect_name}'). "
                f"Check that bean_types/defect_categories are seeded correctly."
            ),
        )

    # Only photos that passed every check are stored.
    file_extension = os.path.splitext(file.filename)[1] or ".jpg"
    file_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}{file_extension}")
    with open(file_path, "wb") as f:
        f.write(image_bytes)

    new_record = ClassificationHistory(
        user_id=user.id,
        image_path=file_path,
        bean_type_id=chosen_bean_type.bean_type_id,
        defect_id=chosen_defect.defect_id,
        confidence_percentage=defect_confidence,
        date_time=datetime.utcnow(),
    )
    session.add(new_record)
    await session.commit()
    await session.refresh(new_record)

    return {
        "classification_id": new_record.classification_id,
        "bean_type": bean_type_name,
        "bean_type_confidence": bean_type_confidence,
        "defect_category": defect_name,
        "defect_confidence": defect_confidence,
        "image_path": file_path,
        "date_time": new_record.date_time.isoformat(),
    }