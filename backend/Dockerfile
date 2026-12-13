FROM python:3.12-slim

WORKDIR /app

COPY ./pyproject.toml ./pyproject.toml
COPY ./src ./src
RUN pip install --no-cache-dir .

# Данные (БД и загрузки) лежат в томе /data, а не в образе.
# Каталог создаётся заранее с правами пользователя app: новый том унаследует их.
RUN useradd --system --uid 1000 --no-create-home app \
    && mkdir /data \
    && chown app:app /data

ENV DATA_DIRECTORY=/data \
    HOST=0.0.0.0 \
    PORT=5000 \
    PYTHONUNBUFFERED=1

USER app
VOLUME /data
EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/health', timeout=4)"]

CMD ["olympiad"]
