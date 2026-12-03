FROM python:3.12-slim

# Public showcase defaults: bind all interfaces, listen on the platform port,
# run on deterministic mock fixtures so NO API key is required to be public.
# To run live, set COINGECKO_API_KEY (as a platform secret) and LONGTAIL_USE_MOCK=0.
WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/backend \
    DESK_HOST=0.0.0.0 \
    PORT=7860 \
    LONGTAIL_USE_MOCK=1

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY frontend ./frontend

EXPOSE 7860
CMD ["python", "-m", "longtail_desk.app"]
