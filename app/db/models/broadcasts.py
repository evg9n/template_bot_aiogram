from sqlalchemy.orm import relationship
from sqlalchemy import Column, BigInteger, String, DateTime, Boolean, Integer, Text, ForeignKey
from datetime import datetime
from app.db.database import Base

class BroadcastPhoto(Base):
    __tablename__ = "broadcast_photos"

    id = Column(Integer, primary_key=True)
    broadcast_id = Column(Integer, ForeignKey("scheduled_broadcasts.id", ondelete="CASCADE"), nullable=False)
    file_id = Column(String(255), nullable=False)  # file_id фото из Telegram
    caption = Column(String(1024), nullable=True)  # подпись к фото (необязательно)

    broadcast = relationship("ScheduledBroadcast", back_populates="photos")


class BroadcastButton(Base):
    __tablename__ = "broadcast_buttons"

    id = Column(Integer, primary_key=True)
    broadcast_id = Column(Integer, ForeignKey("scheduled_broadcasts.id", ondelete="CASCADE"), nullable=False)
    text = Column(String(255), nullable=False)  # Текст кнопки
    url = Column(String(2048), nullable=True)   # Ссылка, куда ведет кнопка

    broadcast = relationship("ScheduledBroadcast", back_populates="buttons")


class ScheduledBroadcast(Base):
    __tablename__ = "scheduled_broadcasts"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)  # Название рассылки
    text = Column(Text, nullable=False)  # Текст сообщения
    scheduled_date = Column(DateTime(timezone=True), nullable=False, index=True)   # Дата и время рассылки
    is_sent = Column(Boolean, default=False)  # Отправлена ли рассылка
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(BigInteger, nullable=False)  # ID администратора

    photos = relationship("BroadcastPhoto", back_populates="broadcast", cascade="all, delete-orphan")
    buttons = relationship("BroadcastButton", back_populates="broadcast", cascade="all, delete-orphan")