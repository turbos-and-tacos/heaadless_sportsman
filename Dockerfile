FROM python:3.9-slim

# Install system deps for FFmpeg and hardware accel
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libva-dev \
    vainfo \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml .
COPY src/ ./src/
COPY config.yml .
COPY templates/ ./templates/
COPY static/ ./static/

RUN pip install -e .

EXPOSE 8000

CMD ["uvicorn", "src.headless_sportsman.ui:app", "--host", "0.0.0.0", "--port", "8000"]