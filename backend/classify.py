import os
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_async_session
from models import User, BeanType, DefectCategory, ClassificationHistory
from users import current_active_user
from image_utils import decode_image_bytes, preprocess_for_model
from ml_models import bean_type_model, bean_type_classes, defect_robusta_model, defect_robusta_classes, defect_enhanced_model, defect_enhanced_classes, predict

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

    # Confirm it's a genuinely valid image before doing anything else.
    try:
        decode_image_bytes(image_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    file_extension = os.path.splitext(file.filename)[1] or ".jpg"
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as f:
        f.write(image_bytes)

    # Real model inference, replacing the earlier random.choice placeholder.
    image_tensor = preprocess_for_model(image_bytes)
    bean_type_name, bean_type_confidence = predict(bean_type_model, bean_type_classes, image_tensor)

    # 1. "Not a bean" check based on confidence threshold.
    if bean_type_confidence < 70.0:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Image does not appear to be a coffee bean or quality is too low "
                f"(confidence: {bean_type_confidence}%). Please upload a clear photo of a coffee bean."
            ),
        )

    # Select appropriate defect model based on bean type
    if bean_type_name == "Robusta":
        # Use dedicated Robusta model (trained only on phone photos)
        defect_model_to_use = defect_robusta_model
        defect_classes_to_use = defect_robusta_classes
    else:
        # Use enhanced model for Arabica and Liberica (covers all defect types)
        defect_model_to_use = defect_enhanced_model
        defect_classes_to_use = defect_enhanced_classes

    defect_name, defect_confidence = predict(defect_model_to_use, defect_classes_to_use, image_tensor)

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