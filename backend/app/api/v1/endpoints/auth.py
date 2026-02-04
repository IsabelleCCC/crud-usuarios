from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from ....schema import UserToken, UserSystem
from ....service import AuthService
from ...deps import get_db, oauth2_scheme

router = APIRouter()

@router.post("/login", response_model=UserToken)
def login(
    login_body: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
	auth_service = AuthService(db)
	response = auth_service.login(login_body)
	return response


@router.get("/current_user", response_model=UserSystem)
def current_user(
	token: OAuth2PasswordBearer = Depends(oauth2_scheme),
	db: Session = Depends(get_db),
):
	auth_service = AuthService(db)
	return auth_service.get_current_user(token)