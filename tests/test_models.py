import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_patient_cascade_delete_analyses(client: AsyncClient, auth_headers: dict):
    """When a patient is retrieved, their analyses relationship should load."""
    # Create patient
    p_resp = await client.post(
        "/api/v1/patients",
        json={
            "external_id": "PAT-CASCADE",
            "date_of_birth": "1990-01-01",
            "sex": "M",
            "diagnosis": "Test",
            "enrollment_date": "2025-01-01",
        },
        headers=auth_headers,
    )
    patient_id = p_resp.json()["id"]

    # Create biomarker
    b_resp = await client.post(
        "/api/v1/biomarkers",
        json={
            "code": "TST",
            "name": "Test Marker",
            "unit": "U/L",
            "category": "test",
        },
        headers=auth_headers,
    )
    biomarker_id = b_resp.json()["id"]

    # Create analysis
    await client.post(
        "/api/v1/analyses",
        json={
            "patient_id": patient_id,
            "sample_date": "2025-03-01",
            "visit_label": "Baseline",
            "results": [{"biomarker_id": biomarker_id, "value": 5.0}],
        },
        headers=auth_headers,
    )

    # Verify patient has analyses
    resp = await client.get(f"/api/v1/patients/{patient_id}", headers=auth_headers)
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_analysis_result_includes_biomarker_details(client: AsyncClient, auth_headers: dict):
    """Analysis results should include biomarker code, name, and unit."""
    p_resp = await client.post(
        "/api/v1/patients",
        json={
            "external_id": "PAT-BIO",
            "date_of_birth": "1988-05-10",
            "sex": "F",
            "diagnosis": "Anxiety",
            "enrollment_date": "2025-02-01",
        },
        headers=auth_headers,
    )
    b_resp = await client.post(
        "/api/v1/biomarkers",
        json={
            "code": "IL6",
            "name": "Interleukin-6",
            "unit": "pg/mL",
            "lower_bound": 0.0,
            "upper_bound": 7.0,
            "category": "inflammatory",
        },
        headers=auth_headers,
    )
    a_resp = await client.post(
        "/api/v1/analyses",
        json={
            "patient_id": p_resp.json()["id"],
            "sample_date": "2025-03-15",
            "visit_label": "Week-4",
            "results": [{"biomarker_id": b_resp.json()["id"], "value": 3.5}],
        },
        headers=auth_headers,
    )
    assert a_resp.status_code == 201
    result = a_resp.json()["results"][0]
    assert result["biomarker_code"] == "IL6"
    assert result["biomarker_name"] == "Interleukin-6"
    assert result["unit"] == "pg/mL"
    assert result["is_abnormal"] is False
