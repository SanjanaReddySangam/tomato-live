from uuid import UUID

from fastapi import FastAPI, HTTPException, Response, status

from services.order_service.app.application.orders import (
    OrderApplicationService,
    OrderNotFoundError,
    OrderStatusConflictError,
    build_order_service,
)
from services.order_service.app.schemas.orders import (
    OrderCreate,
    OrderResponse,
    OrderStatusUpdate,
)

app = FastAPI(
    title="Tomato Live - Order Service",
    version="0.1.0",
    description="Manages order operations and lifecycle.",
)

order_service: OrderApplicationService = build_order_service()


@app.get("/health", tags=["operations"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "order-service"}


@app.get("/ready", tags=["operations"])
async def readiness_check() -> dict[str, str]:
    return {"status": "ready", "service": "order-service"}


@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["orders"],
)
async def create_order(
    request: OrderCreate,
    response: Response,
) -> OrderResponse:
    order = order_service.create_order(request)
    response.headers["Location"] = f"/orders/{order.id}"
    return OrderResponse.model_validate(order)


@app.get(
    "/orders/{order_id}",
    response_model=OrderResponse,
    tags=["orders"],
)
async def get_order(order_id: UUID) -> OrderResponse:
    try:
        order = order_service.get_order(order_id)
    except OrderNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return OrderResponse.model_validate(order)


@app.patch(
    "/orders/{order_id}/status",
    response_model=OrderResponse,
    tags=["orders"],
)
async def change_order_status(
    order_id: UUID,
    request: OrderStatusUpdate,
) -> OrderResponse:
    try:
        order = order_service.update_status(order_id, request.status)
    except OrderNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except OrderStatusConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return OrderResponse.model_validate(order)