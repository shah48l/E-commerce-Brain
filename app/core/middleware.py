import uuid
import time
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id

        start_time = time.time()

        logger.info(
            f"[{request_id}] {request.method} {request.url.path} started"
        )

        response = await call_next(request)

        duration = round((time.time() - start_time) * 1000, 2)

        logger.info(
            f"[{request_id}] {request.method} {request.url.path} "
            f"completed {response.status_code} in {duration}ms"
        )

        response.headers["X-Request-ID"] = request_id
        return response


class GlobalErrorHandler(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except Exception as e:
            request_id = getattr(
                request.state, "request_id", "unknown"
            )
            logger.error(
                f"[{request_id}] Unhandled error: {e}",
                exc_info=True
            )
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal server error",
                    "request_id": request_id,
                    "detail": str(e)
                }
            )