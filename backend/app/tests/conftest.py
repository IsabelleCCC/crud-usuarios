import pytest
import uuid
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

from backend.app.model import Base, User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(TEST_DATABASE_URL, echo=False)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function", autouse=True)
def setup_database():
	Base.metadata.create_all(bind=engine)
	yield
	Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
	session = TestingSessionLocal()
	try:
		yield session
	finally:
		session.close()


@pytest.fixture
def user_factory(db_session):
	def factory(
		name: str = "Test User",
		email: str = "test@example.com",
		age: int = 25,
		password: str = "password123",
	) -> User:
		user = User(
			id=uuid.uuid4(),
			name=name,
			email=email,
			age=age,
			password_hash=pwd_context.hash(password),
		)
		db_session.add(user)
		db_session.commit()
		db_session.refresh(user)
		return user

	return factory
