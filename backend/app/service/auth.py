from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from typing import Union, Any
from datetime import datetime
from jose import jwt
from pydantic import ValidationError
import os
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from .token_manager import TokenManagerService
from ..utils.exceptions.exceptions import NotFoundException, UnauthorizedException
from ..schema import UserToken, TokenPayload, UserSystem
from ..repository import UserRepository


class AuthService:
	reuseable_oauth = OAuth2PasswordBearer(
		tokenUrl='/auth/login'
	)

	def __init__(self, db: Session):
		self.token_manager = TokenManagerService()
		self.userRepository = UserRepository(db)

	@staticmethod
	def get_hashed_password(password: str) -> str:
		return CryptContext(schemes=["bcrypt"], deprecated="auto").hash(password)

	@staticmethod
	def verify_password(password: str, hashed_pass: str) -> bool:
		return CryptContext(schemes=["bcrypt"], deprecated="auto").verify(password, hashed_pass)

	def login(self, login_body: OAuth2PasswordRequestForm = Depends()) -> UserToken:
		user = self.userRepository.get_by_email(email=login_body.username)

		if not user:
			raise NotFoundException("User email not found.")

		if not self.verify_password(login_body.password, user.password_hash):
			raise UnauthorizedException("Invalid credentials.")

		user_token = UserToken(
			access_token=self.token_manager.create_access_token(user.email, user.name, user.id),
			refresh_token=self.token_manager.create_refresh_token()
		)

		return user_token

	def get_current_user(self, token: str = Depends(reuseable_oauth)) -> UserSystem:
		try:
			payload = jwt.decode(
				token, os.getenv('JWT_SECRET_KEY'), algorithms=[os.getenv('ALGORITHM')]
			)
			token_data = TokenPayload(**payload)

			if datetime.fromtimestamp(token_data.exp) < datetime.now():
				raise UnauthorizedException("Token expired.")
		
		except(jwt.JWTError, ValidationError):
			raise UnauthorizedException("Could not validate credentials.")
	
		if token_data.email is None:
			raise NotFoundException("User not found.")
		
		return token_data
