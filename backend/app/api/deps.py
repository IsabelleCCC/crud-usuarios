from typing import Generator
from fastapi import Depends
from sqlalchemy.orm import Session

from ..service.auth import AuthService
from ..db.session import SessionLocal
from fastapi.security import OAuth2PasswordBearer
import redis
import os

oauth2_scheme = OAuth2PasswordBearer(
	tokenUrl="/api/v1/login"
)

def get_db() -> Generator[Session, None, None]:
	db = SessionLocal()
	try:
		yield db
	finally:
		db.close()

def get_redis():
	return redis.Redis(
		host=os.getenv("REDIS_HOST", "cache"),
		port=6379,
		decode_responses=True,
	)

def get_current_user(
	token: str = Depends(oauth2_scheme),
	db: Session = Depends(get_db)
): 
	auth_service = AuthService(db) 
	return auth_service.get_current_user(token)