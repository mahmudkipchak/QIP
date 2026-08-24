from sqlalchemy import Column, Integer, String, Text

from backend.app.memory.database import Base


class MemoryRecord(Base):
    __tablename__ = "memory"

    id = Column(Integer, primary_key=True, index=True)

    key = Column(String(255), unique=True, nullable=False)

    value = Column(Text, nullable=False)

    source = Column(String(255), default="manual")

    version = Column(String(50), default="1.0")