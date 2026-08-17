# Pose Recreation Backend

FastAPI backend for a mobile pose recreation app. Users upload a reference photo, the GPU worker extracts a clean normalized body outline, and Android can fetch or receive the outline for live camera overlay.

## Stack

- FastAPI + Uvicorn API server
- PostgreSQL + SQLAlchemy ORM + Alembic migrations
- Celery + Redis GPU queue with one task per worker process
- YOLOv8 person detection, MODNet segmentation wrapper, OpenCV contour extraction
- Catmull-Rom spline smoothing and 0-1 normalized output points
- S3 storage for raw photos and outline JSON
- Redis hot outline cache with TTL
- Prometheus metrics at `/metrics`
- Sentry FastAPI/SQLAlchemy integration

## Run

1. Copy `.env.example` to `.env` when deploying and set real S3/AWS/Sentry values.
2. Start services:

```bash
docker compose up --build
```

3. Run migrations:

```bash
docker compose exec api alembic upgrade head
```

API: `http://localhost:8000`  
Flower: `http://localhost:5555`  
Metrics: `http://localhost:8000/metrics`

## Endpoints

- `POST /api/v1/photos/upload`
- `GET /api/v1/photos/{id}/status`
- `GET /api/v1/outlines/{id}`
- `POST /api/v1/sessions/match`
- `WebSocket /ws/{session_id}`

## Notes

- The worker is the only container that imports and executes the ML pipeline during normal API operation.
- `MODNetSegmentor` loads a TorchScript checkpoint from `MODNET_MODEL_PATH` when present. If no checkpoint is mounted, it uses a GrabCut fallback so the pipeline remains runnable in local development.
- `YOLO_MODEL_PATH` defaults to `yolov8n.pt`; mount a model file or allow Ultralytics to resolve/download it in the worker environment.
- Docker Compose uses `.env.example` so the stack can boot from a fresh checkout. For production, switch `env_file` to `.env` or provide environment variables through your deployment platform.
