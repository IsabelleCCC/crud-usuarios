from uuid import UUID
from pydantic import EmailStr, Field
from .base import AppBaseModel


class UserBase(AppBaseModel):
    name: str
    email: EmailStr
    age: int


class UserCreate(UserBase):
    password: str = Field(min_length=8)


class UserDB(UserBase):
    id: UUID
    

class UserUpdate(UserBase):
    pass


class UserLogin(AppBaseModel):
    email: str
    password: str
    

class UserSystem(AppBaseModel):
    email: str
    name: str
    

class UserFilters(AppBaseModel):
	name: str | None = None
	email: EmailStr | None = None
	age: int | None = None