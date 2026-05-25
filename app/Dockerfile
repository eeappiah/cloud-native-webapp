FROM python:3.12.12-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12.12-slim AS runtime

RUN groupadd --gid 1001 appgroup \
 && useradd --uid 1001 --gid appgroup --create-home appuser

WORKDIR /app

COPY --from=builder /install /usr/local

COPY --chown=appuser:appgroup ./ .

USER appuser

EXPOSE 8080

CMD ["gunicorn", \
     "--bind",           "0.0.0.0:8080", \
     "--workers",        "2", \
     "--timeout",        "30", \
     "--keep-alive",     "2", \
     "--access-logfile", "-", \
     "--error-logfile",  "-", \
     "main:app"]