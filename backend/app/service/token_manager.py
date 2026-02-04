from sqlalchemy.orm import Session
from passlib.context import CryptContext
import os
from datetime import datetime, timedelta
from typing import Union, Any
from jose import jwt


class TokenManagerService:
    def create_access_token(self, email: Union[str, Any], name: Union[str, Any], id: Union[int, Any], expires_delta: int = None) -> str:
        if expires_delta:
            expires_delta = datetime.now() + expires_delta
        else:
            expire_minutes = os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES')
            expires_delta = datetime.now() + timedelta(minutes=int(expire_minutes))

        to_encode = {"exp": expires_delta, "email": str(email), "name":str(name), "id":int(id)}

        encoded_jwt = jwt.encode(to_encode, os.getenv('JWT_SECRET_KEY'), os.getenv('ALGORITHM'))
        return encoded_jwt

    def create_refresh_token(self, expires_delta: int = None) -> str:
        if expires_delta:
            expires_delta = datetime.now() + expires_delta
        else:
            expire_minutes = os.getenv('REFRESH_TOKEN_EXPIRE_MINUTES')
            expires_delta = datetime.now() + timedelta(minutes=int(expire_minutes))

        to_encode = {"exp": expires_delta}
        encoded_jwt = jwt.encode(to_encode, os.getenv('JWT_REFRESH_SECRET_KEY'), os.getenv('ALGORITHM'))
        return encoded_jwt
