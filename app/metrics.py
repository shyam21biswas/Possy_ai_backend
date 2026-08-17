from prometheus_fastapi_instrumentator import Instrumentator


def install_metrics(app) -> None:
    Instrumentator().instrument(app).expose(app, include_in_schema=False, endpoint="/metrics")
