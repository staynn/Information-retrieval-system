from sqlalchemy import Column, Integer,BigInteger, String, Text, CheckConstraint,DateTime, func
from sqlalchemy.orm import DeclarativeBase
class Base(DeclarativeBase):
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
class Document(Base):
    __tablename__="Documents"
    doc_id=Column(Integer,primary_key=True,autoincrement=True)
    name=Column(String,unique=True,nullable=False)
    hash_content=Column(String(64),unique=True)
    error_message=Column(Text)
    status=Column(String,default="processing",nullable=False)
    type=Column(String,nullable=False)
    file_size=Column(BigInteger)
    __table_args__=(
        CheckConstraint(
            "status IN ('ready','failed','processing')",
            name="check_status_values"
        ),
    )