
import uuid
import pytest
from backend.app.repository.user import UserRepository
from backend.app.schema import UserCreate
from backend.app.model import User


def test_create_user(db_session):
	repo = UserRepository(db_session)
	user_in = UserCreate(name="Alice", email="alice@example.com", age=30, password="secret123")
	user = repo.create(user_in, password_hash="hashed_secret")

	assert user.id is not None
	assert user.name == "Alice"
	assert user.email == "alice@example.com"
	assert user.age == 30
	assert user.password_hash == "hashed_secret"


def test_get_by_email(user_factory, db_session):
	user = user_factory(email="bob@example.com")
	repo = UserRepository(db_session)

	found = repo.get_by_email("bob@example.com")
	assert found is not None
	assert found.id == user.id
	assert found.email == "bob@example.com"


def test_get_by_id(user_factory, db_session):
	user = user_factory(email="carol@example.com")
	repo = UserRepository(db_session)

	found = repo.get_by_id(user.id)
	assert found is not None
	assert found.email == "carol@example.com"


def test_update_user(user_factory, db_session):
	user = user_factory(name="Dave", email="dave@example.com")
	repo = UserRepository(db_session)

	updated = repo.update(user, name="David", age=40)
	assert updated.name == "David"
	assert updated.age == 40


def test_delete_user(user_factory, db_session):
	user = user_factory(email="eve@example.com")
	repo = UserRepository(db_session)

	repo.delete(user)
	found = repo.get_by_email("eve@example.com")
	assert found is None


def test_list_users(user_factory, db_session):
	user_factory(name="User1", email="u1@example.com", age=20)
	user_factory(name="User2", email="u2@example.com", age=25)
	user_factory(name="User3", email="u3@example.com", age=30)

	repo = UserRepository(db_session)

	users = repo.list_users()
	assert len(users) == 3

	users_age_25 = repo.list_users(age=25)
	assert len(users_age_25) == 1
	assert users_age_25[0].email == "u2@example.com"

	users_limit = repo.list_users(limit=2)
	assert len(users_limit) == 2
