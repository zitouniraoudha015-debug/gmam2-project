"""Deliver planning workflow events while its synchronous worker runs."""
import asyncio
import json
import logging
from threading import Event
from typing import Callable

from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse

logger = logging.getLogger(__name__)


def stream_planning(job: Callable[[Callable[[dict], None]], dict]) -> StreamingResponse:
    async def events():
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[tuple[str, str]] = asyncio.Queue()
        disconnected = Event()

        def emit(event: dict) -> None:
            if not disconnected.is_set() and not loop.is_closed():
                line = json.dumps(jsonable_encoder(event), ensure_ascii=False, allow_nan=False) + "\n"
                loop.call_soon_threadsafe(queue.put_nowait, (event["type"], line))

        def worker() -> None:
            try:
                emit({"type": "done", "request": job(emit)})
            except HTTPException as exc:
                emit({"type": "error", "message": str(exc.detail)})
            except Exception:
                logger.exception("Planning workflow stream failed")
                emit({"type": "error", "message": "The planning agent could not complete this request."})

        task = asyncio.create_task(asyncio.to_thread(worker))
        try:
            while True:
                kind, line = await queue.get()
                yield line
                if kind in {"done", "error"}:
                    return
        finally:
            disconnected.set()
            # The existing workflow is allowed to persist its result after a browser disconnects.
            task.cancel()

    return StreamingResponse(events(), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})
