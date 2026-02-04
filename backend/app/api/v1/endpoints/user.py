from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from ....schema import (
    UserCreate,
    UserUpdate,
    UserDB,
    UserFilters,
)
from ....service import UserService, AuthService
from ...deps import get_db, get_redis, get_current_user, oauth2_scheme

router = APIRouter()

@router.post("", response_model=UserDB, status_code=status.HTTP_201_CREATED)
def create_user(
	user_in: UserCreate,
	db: Session = Depends(get_db),
	redis = Depends(get_redis)
):
	user_service = UserService(db, redis)
	user = user_service.create_user(user_in)
	db.commit()
	return user

@router.get("", response_model=List[UserDB])
def list_users(
	skip: int = 0,
	limit: int = 100,
	filters: UserFilters = Depends(),
	current_user = Depends(get_current_user),
	db: Session = Depends(get_db),
	redis = Depends(get_redis)
):
	user_service = UserService(db, redis)
	return user_service.list_users(
		skip=skip,
		limit=limit,
		filters=filters,
	)

@router.get("/{user_id}", response_model=UserDB)
def get_user_by_id(
	user_id: UUID,
	current_user = Depends(get_current_user),
	db: Session = Depends(get_db),
	redis = Depends(get_redis)
):
	user_service = UserService(db, redis)
	return user_service.get_user_by_id(user_id)


@router.put("/{user_id}", response_model=UserDB)
def update_user(
	user_id: UUID,
	user_in: UserUpdate,
	current_user = Depends(get_current_user),
	db: Session = Depends(get_db),
	redis = Depends(get_redis)
):
	user_service = UserService(db, redis)
	user = user_service.update_user(user_id, user_in)
	db.commit()
	return user

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
	user_id: UUID,
	current_user = Depends(get_current_user),
	db: Session = Depends(get_db),
	redis = Depends(get_redis)
):
	user_service = UserService(db, redis)
	user_service.delete_user(user_id)
	db.commit()
