from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import hash_password
from models.users import Users
from schemas.user import UserRegisterRequest


class DuplicateUserError(Exception):
    def __init__(self, detail: str = "Username or email already registered"):
        self.detail = detail
        super().__init__(detail)


async def register_user(db: AsyncSession, payload: UserRegisterRequest) -> Users:
    normalized_email = payload.email.strip().lower()
    normalized_username = payload.username.strip()

    stmt = select(Users).where(
        or_(
            Users.email == normalized_email,
            Users.username == normalized_username,
        )
    )
    existing = await db.scalar(stmt)
    if existing:
        if existing.email == normalized_email:
            raise DuplicateUserError("Email already registered")
        raise DuplicateUserError("Username already taken")

    user = Users(
        username=normalized_username,
        email=normalized_email,
        password_hash=hash_password(payload.password),
        is_active=True,
    )
    db.add(user)

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise DuplicateUserError("Username or email already registered") from exc

    await db.refresh(user)
    return user