import pytest
from httpx import AsyncClient

BIOMARKER_DATA = {
    "code": "CRP",
    "name": "C-Reactive Protein",
    "unit": "mg/L",
    "lower_bound": 0.0,
    "upper_bound": 10.0,
    "category": "inflammatory",
}


async def _create_biomarker(client: AsyncClient, headers: dict, **overrides) -> dict:
    data = {**BIOMARKER_DATA, **overrides}
    resp = await client.post("/api/v1/biomarkers", json=data, headers=headers)
    return resp.json()


@pytest.mark.asyncio
async def test_create_biomarker(client: AsyncClient, auth_headers: dict):
    resp = await client.post("/api/v1/biomarkers", json=BIOMARKER_DATA, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["code"] == "CRP"
    assert data["upper_bound"] == 10.0


@pytest.mark.asyncio
async def test_create_biomarker_duplicate_code(client: AsyncClient, auth_headers: dict):
    await client.post("/api/v1/biomarkers", json=BIOMARKER_DATA, headers=auth_headers)
    resp = await client.post("/api/v1/biomarkers", json=BIOMARKER_DATA, headers=auth_headers)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_get_biomarker(client: AsyncClient, auth_headers: dict):
    created = await _create_biomarker(client, auth_headers)
    resp = await client.get(f"/api/v1/biomarkers/{created['id']}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["code"] == "CRP"


@pytest.mark.asyncio
async def test_update_biomarker(client: AsyncClient, auth_headers: dict):
    created = await _create_biomarker(client, auth_headers)
    resp = await client.put(
        f"/api/v1/biomarkers/{created['id']}",
        json={"upper_bound": 15.0},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["upper_bound"] == 15.0


@pytest.mark.asyncio
async def test_delete_biomarker(client: AsyncClient, auth_headers: dict):
    created = await _create_biomarker(client, auth_headers)
    resp = await client.delete(f"/api/v1/biomarkers/{created['id']}", headers=auth_headers)
    assert resp.status_code == 200
    # Verify it's gone
    resp = await client.get(f"/api/v1/biomarkers/{created['id']}", headers=auth_headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_list_biomarkers_filter_category(client: AsyncClient, auth_headers: dict):
    await _create_biomarker(client, auth_headers, code="CRP", category="inflammatory")
    await _create_biomarker(client, auth_headers, code="BDNF", name="Brain-Derived Neurotrophic Factor", category="neurotrophic")
    resp = await client.get("/api/v1/biomarkers?category=inflammatory", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["code"] == "CRP"
