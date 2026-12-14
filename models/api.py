from sqlalchemy import Text, Float, String, Integer, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from enum import Enum

from enum import Enum


class BatchStatus(str, Enum):
    """API docs'dan olingan umumiy tekshiruv jarayoni statusi."""

    PENDING = "pending"          # Navbatga qo'yilgan, hali boshlanmagan
    PROCESSING = "processing"    # Endpointlar tekshirilmoqda
    COMPLETED = "completed"      # Barcha endpointlar muvaffaqiyatli tekshirildi
    PARTIAL = "partial"          # Ba'zi endpointlar yiqildi yoki vaqtinchalik muammo bo'ldi
    FAILED = "failed"            # Jarayon xato bilan yakunlandi (masalan, docs o'qilmadi)


class EndpointStatus(str, Enum):
    """Har bir alohida endpoint tekshiruvi natijasi."""

    PENDING = "pending"          # Hali tekshirilmagan
    HEALTHY = "healthy"          # Kutilgan status kod qaytdi va xato yo'q
    UNHEALTHY = "unhealthy"      # Noto'g'ri status kod qaytdi (masalan 500, 404)
    TIMEOUT = "timeout"          # Javob kutish vaqti tugab qoldi
    UNREACHABLE = "unreachable"  # DNS / connection / SSL xatosi (ulanib bo'lmadi)


class APIMethods(str, Enum):
    GET = "get"

from core.database import Base



class API(Base):
    __tablename__ = "api"

    id: Mapped[int] = mapped_column(primary_key=True)
    endpoint: Mapped[str] = mapped_column(String(200), nullable=False)
    method: Mapped[APIMethods] = mapped_column(
        SAEnum(APIMethods, name="api_methods_enum"),
        default=APIMethods.GET,
        nullable=False,
    )
    response_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    process_status: Mapped[BatchStatus] = mapped_column(
        SAEnum(BatchStatus, name="batch_status_enum"),
        default=BatchStatus.PENDING,
        nullable=False,
    )
    status: Mapped[EndpointStatus] = mapped_column(
        SAEnum(EndpointStatus, name="endpoint_status_enum"),
        default=EndpointStatus.PENDING,
        nullable=False,
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)