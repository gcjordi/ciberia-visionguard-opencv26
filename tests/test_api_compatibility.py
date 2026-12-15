"""Local API compatibility tests; no cloud requests or real credentials."""
import asyncio

import httpx
from app import main


def test_http_api_compatibility(monkeypatch):
    monkeypatch.setattr(main, "settings", __import__("dataclasses").replace(main.settings, api_key="local-ci-only"))

    async def exercise():
        transport = httpx.ASGITransport(app=main.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            response = await client.get("/api/health")
            assert response.status_code == 200
            assert response.json()["status"] == "ok"
            assert (await client.get("/")).status_code == 200
            assert (await client.get("/openapi.json")).status_code == 200
            response = await client.get("/api/trace/not-present")
            assert response.status_code == 401
            response = await client.post("/api/analyze", headers={"X-API-Key": "local-ci-only"}, files={"file": ("sample.txt", b"synthetic", "text/plain")})
            assert response.status_code == 415
            response = await client.get("/api/trace/not-present", headers={"X-API-Key": "local-ci-only"})
            assert response.status_code == 404

    asyncio.run(exercise())
