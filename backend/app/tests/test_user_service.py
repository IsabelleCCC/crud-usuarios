import uuid
import pytest
from backend.app.service.user import UserService
from backend.app.schema import UserCreate, UserUpdate, UserFilters
from backend.app.utils.exceptions.exceptions import NotFoundException, BadRequestException


# Fake Redis para testes
class FakeRedis:
    def __init__(self):
        self.store = {}

    def get(self, key):
        return self.store.get(key)

    def setex(self, key, ttl, value):
        self.store[key] = value

    def delete(self, key):
        if key in self.store:
            del self.store[key]

    def scan_iter(self, pattern):
        # retorna todas as chaves que começam com o prefixo
        return [k for k in self.store.keys() if k.startswith(pattern.split("*")[0])]


@pytest.fixture
def fake_redis():
    return FakeRedis()


def test_create_user(db_session, fake_redis):
    service = UserService(db_session, fake_redis)
    user_in = UserCreate(name="Alice", email="alice@example.com", age=30, password="secret123")

    user = service.create_user(user_in)
    assert user.email == "alice@example.com"
    assert user.name == "Alice"

    # tentar criar com mesmo email deve falhar
    with pytest.raises(BadRequestException):
        service.create_user(user_in)


def test_get_user_by_id(db_session, user_factory, fake_redis):
    user = user_factory(email="bob@example.com")
    service = UserService(db_session, fake_redis)

    # primeira vez busca no banco
    found = service.get_user_by_id(user.id)
    assert found.email == "bob@example.com"

    # segunda vez deve vir do cache
    cached = service.get_user_by_id(user.id)
    assert cached.email == "bob@example.com"


def test_list_users(db_session, user_factory, fake_redis):
    user_factory(name="User1", email="u1@example.com", age=20)
    user_factory(name="User2", email="u2@example.com", age=25)
    user_factory(name="User3", email="u3@example.com", age=30)

    service = UserService(db_session, fake_redis)

    filters = UserFilters(age=25)
    users = service.list_users(filters=filters)
    assert len(users) == 1
    assert users[0].email == "u2@example.com"

    # segunda chamada deve vir do cache
    users_cached = service.list_users(filters=filters)
    assert len(users_cached) == 1


def test_update_user(db_session, user_factory, fake_redis):
    user = user_factory(email="carol@example.com", name="Carol")
    service = UserService(db_session, fake_redis)

    update_in = UserUpdate(name="Caroline", email="carol@example.com", age=35)
    updated = service.update_user(user.id, update_in)

    assert updated.name == "Caroline"
    assert updated.age == 35

    # usuário inexistente
    with pytest.raises(NotFoundException):
        service.update_user(uuid.uuid4(), update_in)


def test_delete_user(db_session, user_factory, fake_redis):
    user = user_factory(email="dave@example.com")
    service = UserService(db_session, fake_redis)

    service.delete_user(user.id)

    with pytest.raises(NotFoundException):
        service.get_user_by_id(user.id)
