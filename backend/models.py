import uuid
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from fastapi_users_db_sqlalchemy import SQLAlchemyBaseUserTableUUID
from database import Base


class User(SQLAlchemyBaseUserTableUUID, Base):
    username = Column(String, nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class BeanType(Base):
    __tablename__ = "bean_types"

    bean_type_id = Column(Integer, primary_key=True, index=True)
    bean_type_name = Column(String, nullable=False, unique=True)


class DefectCategory(Base):
    __tablename__ = "defect_categories"

    defect_id = Column(Integer, primary_key=True, index=True)
    defect_name = Column(String, nullable=False, unique=True)

class ClassificationHistory(Base):
    __tablename__ = "classification_history"

    classification_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    image_path = Column(String, nullable=False)
    bean_type_id = Column(Integer, ForeignKey("bean_types.bean_type_id"), nullable=False)
    defect_id = Column(Integer, ForeignKey("defect_categories.defect_id"), nullable=False)
    confidence_percentage = Column(Float, nullable=False)
    date_time = Column(DateTime, default=datetime.utcnow, nullable=False)

    bean_type = relationship("BeanType")
    defect_category = relationship("DefectCategory")
    
class PasswordResetCode(Base):
    __tablename__ = "password_reset_codes"
 
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, nullable=False, index=True)
    code_hash = Column(String, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    attempts = Column(Integer, default=0, nullable=False)
