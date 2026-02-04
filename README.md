# CRUD Usuários API

API REST desenvolvida com FastAPI, SQLAlchemy e PostgreSQL, com autenticação via JWT, cache utilizando Redis e infraestrutura em Docker.

O projeto implementa um CRUD de usuários com autenticação e autorização.

---

## Tecnologias Utilizadas

- **FastAPI** — framework para construção da API
- **SQLAlchemy** — ORM para manipulação do banco de dados  
- **PostgreSQL** — banco de dados relacional  
- **Redis** — cache para otimizar consultas  
- **Docker Compose** — orquestração dos serviços  
- **Pytest** — testes automatizados  

---

## ⚙️ Configuração

### 1. Clonar o repositório

```bash
git clone https://github.com/IsabelleCCC/crud-usuarios.git
cd crud_usuarios
```

### 2. Variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto com os valores necessários (Gere as secret keys em: https://jwtsecrets.com/):

```env
DB_USER=<usuário do banco>
DB_PASSWORD=<senha do banco>
DB_HOST=<host do banco>
DB_PORT=<porta do banco>
DB_NAME=<nome do banco>
DATABASE_URL=postgresql+psycopg2://${DB_USER}:${DB_PASSWORD}@${DB_HOST}:${DB_PORT}/${DB_NAME}

ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=360

JWT_SECRET_KEY=<key para access token>
JWT_REFRESH_SECRET_KEY=<key para refresh token>
ALGORITHM=HS256

REDIS_PORT=<porta redis>
APP_PORT=<porta app>

```

### 3. Subir os containers

```bash
docker compose up -d --build
```

### 4. Acessar a documentação interativa

- **Swagger UI:** http://localhost:8080/docs  
- **Redoc:** http://localhost:8080/redoc  

---

## Autenticação

A autenticação é feita via **JWT**.  

1. Utilize o endpoint `/login` para obter:
   - `access_token`
   - `refresh_token`

2. Para acessar rotas protegidas, inclua o token no header:

```http
Authorization: Bearer <access_token>
```

---

## Endpoints

### Auth

- **POST** `/login`  
  Login com email e senha, retorna tokens JWT  

- **GET** `/current_user`  
  Retorna o usuário autenticado  

### User

- **POST** `/user`  
  Cria um novo usuário  

- **GET** `/user`  
  Lista usuários (com filtros, paginação e cache Redis)  

- **GET** `/user/{user_id}`  
  Busca usuário por ID  

- **PUT** `/user/{user_id}`  
  Atualiza usuário existente  

- **DELETE** `/user/{user_id}`  
  Remove usuário  

---

## Testes

Os testes unitários utilizam **SQLite em memória** para execução rápida.

Para rodar os testes, execute na root do projeto:

```bash
pytest -v
```

---

## Estrutura base do projeto

```text
backend/app/
├── api/
│   └── v1/
│       ├── endpoints/
│       │   ├── auth.py
│       │   └── user.py
│       └── deps.py
├── db/
│   └── session.py
├── model/
│   └── user.py
├── repository/
│   └── user.py
├── service/
│   ├── auth.py
│   └── user.py
└── schema/
    └── user.py

utils/
├── exceptions/
│   └── exceptions.py
│   └── handlers.py
└── auth/
    └── auth.py

tests/
├── test_user_repository.py
└── test_user_service.py
```

---

## Licença

Este projeto está sob a licença **MIT**. Sinta-se livre para usar.
