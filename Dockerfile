FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# Garante que o venv do uv seja usado automaticamente
ENV PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# 1. Instala dependências do sistema de uma vez só
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    postgresql-client \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 2. Instala o UV
RUN pip install uv

# 3. Prepara o script de entrada
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# 4. Instala dependências (antes de copiar o código para aproveitar o cache)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

# 5. Copia o resto do código
COPY . .

# 6. Finaliza a instalação do projeto
RUN uv sync --frozen

EXPOSE 8080

ENTRYPOINT ["/entrypoint.sh"]

# 7. Comando para rodar a app (ajuste para o seu arquivo principal)
CMD ["uv", "run", "python", "backend/main.py"]
