from uuid import UUID
from typing import List

from pydantic import TypeAdapter
from sqlalchemy.orm import Session

from ..repository import UserRepository
from ..schema import (
	UserCreate,
	UserUpdate,
	UserDB,
	UserFilters
)
from ..utils.exceptions.exceptions import (
	NotFoundException,
	BadRequestException
)
from .auth import AuthService


class UserService:
	def __init__(self, db: Session, redis):
		self.user_repository = UserRepository(db)
		self.auth_service = AuthService(db)
		self.redis = redis

	def create_user(self, user_in: UserCreate) -> UserDB:
		if self.user_repository.get_by_email(user_in.email):
			raise BadRequestException("Email already exists.")

		password_hash = self.auth_service.get_hashed_password(
			user_in.password
		)

		user = self.user_repository.create(
			user_in=user_in,
			password_hash=password_hash,
		)

		self.invalidate_user_cache()
		return UserDB.model_validate(user)
	
	def get_user_by_id(self, user_id: UUID) -> UserDB:
		cache_key = f"user:{user_id}"
		cached = self.redis.get(cache_key)
		if cached:
			return UserDB.model_validate_json(cached)
		
		user = self.user_repository.get_by_id(user_id)
		if not user:
			raise NotFoundException("User not found.")

		user_db = UserDB.model_validate(user)
		self.redis.setex(
			cache_key,
			300,
			user_db.model_dump_json()
		)
		return user_db
	
	def _filters_cache_key(self, filters: UserFilters, skip: int, limit: int) -> str:
		parts = [
			f"{k}={v}"
			for k, v in filters.model_dump(exclude_none=True).items()
		]
		filters_str = "&".join(sorted(parts))
		return f"users:list:{filters_str}:{skip}:{limit}"
 
	def list_users(
		self,
		skip: int = 0,
		limit: int = 100,
		filters: UserFilters | None = None,
	) -> List[UserDB]:
		cache_key = self._filters_cache_key(filters, skip, limit)

		cached = self.redis.get(cache_key)
		if cached:
			return TypeAdapter(list[UserDB]).validate_json(cached)
		
		users = self.user_repository.list_users(
			skip=skip,
			limit=limit,
			**filters.model_dump()
		)
		users_db = TypeAdapter(list[UserDB]).validate_python(users)

		self.redis.setex(
			cache_key,
			300,
			TypeAdapter(list[UserDB]).dump_json(users_db),
		)

		return users_db
	
	def update_user(self, user_id: UUID, user_in: UserUpdate) -> UserDB:
		user = self.user_repository.get_by_id(user_id)

		if not user:
			raise NotFoundException("User not found.")

		updated_user = self.user_repository.update(
			user,
			name=user_in.name,
			email=user_in.email,
			age=user_in.age,
		)

		self.invalidate_user_cache(user_id)
		return UserDB.model_validate(updated_user)
	
	def delete_user(self, user_id: UUID) -> None:
		user = self.user_repository.get_by_id(user_id)

		if not user:
			raise NotFoundException("User not found.")

		self.user_repository.delete(user)
		self.invalidate_user_cache(user_id)

	def invalidate_user_cache(self, user_id: UUID | None = None):
		if user_id:
			self.redis.delete(f"user:{user_id}")

		for key in self.redis.scan_iter("users:list:*"):
			self.redis.delete(key)

