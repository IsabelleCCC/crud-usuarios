from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import select
from uuid import UUID

from ..model import User
from ..schema import UserCreate


class UserRepository:
	def __init__(self, db: Session):
		self.db = db

	def create(self, user_in: UserCreate, password_hash: str) -> User:
		user = User(
			name=user_in.name,
			email=user_in.email,
			age=user_in.age,
			password_hash=password_hash,
		)

		self.db.add(user)
		self.db.commit()
		self.db.refresh(user)

		return user

	def get_by_email(self, email: str) -> User | None:
		query = select(User).where(User.email == email)
		return self.db.execute(query).scalar_one_or_none()

	def get_by_id(self, user_id: UUID) -> User | None:
		query = select(User).where(User.id == user_id)
		return self.db.execute(query).scalar_one_or_none()
	
	def update(self, user: User, **fields) -> User:
		for key, value in fields.items():
			setattr(user, key, value)

		self.db.commit()
		self.db.refresh(user)
		return user

	def delete(self, user: User) -> None:
		self.db.delete(user)
		self.db.commit()

	def list_users(self, skip: int = 0, limit: int = 100, **filters) -> List[User]:
		query = select(User)

		for field, value in filters.items():
			if value is not None and hasattr(User, field):
				query = query.where(getattr(User, field) == value)

		query = query.offset(skip).limit(limit)
		return self.db.scalars(query).all()