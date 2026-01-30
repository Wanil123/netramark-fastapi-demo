import pytest
from httpx import AsyncClient

PATIENT_DATA = {
    "external_id": "PAT-001",
    "date_of_birth": "1985-03-15",
    "sex": "M",
    "diagnosis": "Major Depressive Disorder",
    "enrollment_date": "2025-01-10",
    "treatment_group": "Drug-A 10mg",
}


async def _create_patient(client: AsyncClient, headers: dict, **overrides) -> dict:
    data = {**PATIENT_DATA, **overrides}
    resp = await client.post("/api/v1/patients", json=data, headers=headers)
    return resp.json()


@pytest.mark.asyncio
async def test_create_patient(client: AsyncClient, auth_headers: dict):
    resp = await client.post("/api/v1/patients", json=PATIENT_DATA, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["external_id"] == "PAT-001"
    assert data["diagnosis"] == "Major Depressive Disorder"
    assert data["is_active"] is True


@pytest.mark.asyncio
async def test_create_patient_duplicate(client: AsyncClient, auth_headers: dict):
    await client.post("/api/v1/patients", json=PATIENT_DATA, headers=auth_headers)
    resp = await client.post("/api/v1/patients", json=PATIENT_DATA, headers=auth_headers)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_get_patient(client: AsyncClient, auth_headers: dict):
    created = await _create_patient(client, auth_headers)
    resp = await client.get(f"/api/v1/patients/{created['id']}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["external_id"] == "PAT-001"


@pytest.mark.asyncio
async def test_get_patient_not_found(client: AsyncClient, auth_headers: dict):
    resp = await client.get("/api/v1/patients/9999", headers=auth_headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_patient(client: AsyncClient, auth_headers: dict):
    created = await _create_patient(client, auth_headers)
    resp = await client.patch(
        f"/api/v1/patients/{created['id']}",
        json={"treatment_group": "Placebo"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["treatment_group"] == "Placebo"


@pytest.mark.asyncio
async def test_delete_patient_soft(client: AsyncClient, auth_headers: dict):
    created = await _create_patient(client, auth_headers)
    resp = await client.delete(f"/api/v1/patients/{created['id']}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False


@pytest.mark.asyncio
async def test_list_patients_paginated(client: AsyncClient, auth_headers: dict):
    for i in range(15):
        await _create_patient(client, auth_headers, external_id=f"PAT-{i:03d}")
    resp = await client.get("/api/v1/patients?page=2&size=10", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["page"] == 2
    assert data["size"] == 10
    assert len(data["items"]) == 5
    assert data["total"] == 15
    assert data["pages"] == 2


@pytest.mark.asyncio
async def test_list_patients_filter_diagnosis(client: AsyncClient, auth_headers: dict):
    await _create_patient(client, auth_headers, external_id="PAT-A", diagnosis="MDD")
    await _create_patient(client, auth_headers, external_id="PAT-B", diagnosis="Anxiety")
    resp = await client.get("/api/v1/patients?diagnosis=MDD", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["diagnosis"] == "MDD"


@pytest.mark.asyncio
async def test_list_patients_filter_treatment_group(client: AsyncClient, auth_headers: dict):
    await _create_patient(client, auth_headers, external_id="PAT-C", treatment_group="Placebo")
    await _create_patient(client, auth_headers, external_id="PAT-D", treatment_group="Drug-A 10mg")
    resp = await client.get("/api/v1/patients?treatment_group=Placebo", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 1


@pytest.mark.asyncio
async def test_create_patient_unauthenticated(client: AsyncClient):
    resp = await client.post("/api/v1/patients", json=PATIENT_DATA)
    assert resp.status_code == 401
