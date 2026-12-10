FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    POETRY_NO_INTERACTION=1 POETRY_VIRTUALENVS_IN_PROJECT=true

WORKDIR /app
COPY pyproject.toml poetry.lock ./
RUN pip install --no-cache-dir poetry==2.5.3 \
    && poetry install --only main --no-root \
    && useradd --system --user-group bookstore \
    && chown bookstore:bookstore /app

ENV PATH="/app/.venv/bin:$PATH"
COPY manage.py ./
COPY bookstore/ bookstore/
COPY catalog/ catalog/
COPY product/ product/
COPY order/ order/
COPY scripts/start-render.sh /app/start-render.sh

USER bookstore
EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate --noinput && exec python manage.py runserver 0.0.0.0:8000 --noreload"]
