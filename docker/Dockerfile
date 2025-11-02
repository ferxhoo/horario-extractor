FROM python:3.12.10-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app/


COPY docker/requirements/ ./requirements/

RUN if [ "$ENV" = "prod" ] ; then \
        pip install --no-cache-dir -r requirements/prod.txt ; \
    else \
        pip install --no-cache-dir -r requirements/dev.txt ; \
    fi

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0","--port", "8000", "--reload"]


