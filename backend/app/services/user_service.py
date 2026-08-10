"""User business logic layer."""

from app.models.user_model import User
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserUpdate


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def create(self, payload: UserCreate) -> User:
        if self.repo.get_by_email(payload.email):
            raise ValueError("Email already exists")
        return self.repo.create(payload.model_dump())

    def list(self, filters: dict | None, limit: int, skip: int, sort_by: str | None) -> list[User]:
        return self.repo.list(filters, limit, skip, sort_by)

    def get_by_id(self, item_id: str) -> User | None:
        return self.repo.get_by_id(item_id)

    def update(self, item_id: str, payload: UserUpdate) -> User | None:
        item = self.repo.get_by_id(item_id)
        if not item:
            return None

        data = payload.model_dump(exclude_unset=True)
        if "email" in data and data["email"] != item.email:
            existing = self.repo.get_by_email(data["email"])
            if existing and existing.id != item_id:
                raise ValueError("Email already exists")

        return self.repo.update(item, data)

    def delete(self, item_id: str) -> bool:
        item = self.repo.get_by_id(item_id)
        if not item:
            return False
        self.repo.soft_delete(item)
        return True
