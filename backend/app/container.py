"""Serve the built WATTan frontend from the same origin as the API."""
from pathlib import Path

from starlette.datastructures import Headers
from starlette.exceptions import HTTPException
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from backend.app.main import app

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "dist"


class SPAFiles(StaticFiles):
    async def get_response(self, path: str, scope: Scope):
        if path.partition("/")[0] == "api":
            raise HTTPException(404)
        try:
            return await super().get_response(path, scope)
        except HTTPException as exc:
            if exc.status_code != 404 or scope["method"] not in {"GET", "HEAD"}:
                raise
            if Path(path).suffix or "text/html" not in Headers(scope=scope).get("accept", ""):
                raise
            return await super().get_response("index.html", scope)


@app.get("/healthz", include_in_schema=False)
def healthz():
    return {"status": "ok"}


app.mount("/", SPAFiles(directory=FRONTEND, html=True), name="frontend")
