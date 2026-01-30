import pytest
from httpx import AsyncClient

PATIENT_DATA = {
    "external_id": "PAT-100",
    "date_of_birth": "1990-06-20",
    "sex": "F",
    "diagnosis": "Major Depressive Disorder",
    "enrollment_date": "2025-01-15",
    "treatment_group": "Drug-A 10mg",
}

BIOMARKER_DATA = {
    "code": "CRP",
    "name": "C-Reactive Protein",
    "unit": "mg/L",
    "lower_bound": 0.0,
    "upper_bound": 10.0,
    "category": "inflammatory",
}


async def _setup(client: AsyncClient, headers: dict) -> tuple[int, int]:
    """Create a patient and a biomarker, return their IDs."""
    p = await client.post("/api/v1/patients", json=PATIENT_DATA, headers=headers)
    b = await client.post("/api/v1/biomarkers", json=BIOMARKER_DATA, headers=headers)
    return p.json()["id"], b.json()["id"]


@pytest.mark.asyncio
async def test_create_analysis(client: AsyncClient, auth_headers: dict):
    patient_id, biomarker_id = await _setup(client, auth_headers)
    resp = await client.post(
        "/api/v1/analyses",
        json={
            "patient_id": patient_id,
            "sample_date": "2025-02-01",
            "visit_label": "Baseline",
            "results": [{"biomarker_id": biomarker_id, "value": 5.0}],
        },
        headers=auth_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["visit_label"] == "Baseline"
    assert len(data["results"]) == 1
    assert data["results"][0]["is_abnormal"] is False


@pytest.mark.asyncio
async def test_create_analysis_abnormal_value(client: AsyncClient, auth_headers: dict):
    patient_id, biomarker_id = await _setup(client, auth_headers)
    resp = await client.post(
        "/api/v1/analyses",
        json={
            "patient_id": patient_id,
            "sample_date": "2025-02-01",
            "visit_label": "Week-4",
            "results": [{"biomarker_id": biomarker_id, "value": 25.0}],
        },
        headers=auth_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["results"][0]["is_abnormal"] is True


@pytest.mark.asyncio
async def test_create_analysis_invalid_visit_label(client: AsyncClient, auth_headers: dict):
    patient_id, biomarker_id = await _setup(client, auth_headers)
    resp = await client.post(
        "/api/v1/analyses",
        json={
            "patient_id": patient_id,
            "sample_date": "2025-02-01",
            "visit_label": "InvalidLabel",
            "results": [{"biomarker_id": biomarker_id, "value": 5.0}],
        },
        headers=auth_headers,
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_create_analysis_duplicate_biomarker(client: AsyncClient, auth_headers: dict):
    patient_id, biomarker_id = await _setup(client, auth_headers)
    resp = await client.post(
        "/api/v1/analyses",
        json={
            "patient_id": patient_id,
            "sample_date": "2025-02-01",
            "visit_label": "Baseline",
            "results": [
                {"biomarker_id": biomarker_id, "value": 5.0},
                {"biomarker_id": biomarker_id, "value": 6.0},
            ],
        },
        headers=auth_headers,
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_create_analysis_patient_not_found(client: AsyncClient, auth_headers: dict):
    _, biomarker_id = await _setup(client, auth_headers)
    resp = await client.post(
        "/api/v1/analyses",
        json={
            "patient_id": 9999,
            "sample_date": "2025-02-01",
            "visit_label": "Baseline",
            "results": [{"biomarker_id": biomarker_id, "value": 5.0}],
        },
        headers=auth_headers,
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_get_analysis(client: AsyncClient, auth_headers: dict):
    patient_id, biomarker_id = await _setup(client, auth_headers)
    create_resp = await client.post(
        "/api/v1/analyses",
        json={
            "patient_id": patient_id,
            "sample_date": "2025-02-01",
            "visit_label": "Baseline",
            "results": [{"biomarker_id": biomarker_id, "value": 5.0}],
        },
        headers=auth_headers,
    )
    analysis_id = create_resp.json()["id"]
    resp = await client.get(f"/api/v1/analyses/{analysis_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["results"][0]["biomarker_code"] == "CRP"


@pytest.mark.asyncio
async def test_delete_analysis(client: AsyncClient, auth_headers: dict):
    patient_id, biomarker_id = await _setup(client, auth_headers)
    create_resp = await client.post(
        "/api/v1/analyses",
        json={
            "patient_id": patient_id,
            "sample_date": "2025-02-01",
            "visit_label": "Baseline",
            "results": [{"biomarker_id": biomarker_id, "value": 5.0}],
        },
        headers=auth_headers,
    )
    analysis_id = create_resp.json()["id"]
    resp = await client.delete(f"/api/v1/analyses/{analysis_id}", headers=auth_headers)
    assert resp.status_code == 200
    # Verify deleted
    resp = await client.get(f"/api/v1/analyses/{analysis_id}", headers=auth_headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_list_analyses(client: AsyncClient, auth_headers: dict):
    patient_id, biomarker_id = await _setup(client, auth_headers)
    for label in ["Baseline", "Week-4", "Week-8"]:
        await client.post(
            "/api/v1/analyses",
            json={
                "patient_id": patient_id,
                "sample_date": "2025-02-01",
                "visit_label": label,
                "results": [{"biomarker_id": biomarker_id, "value": 5.0}],
            },
            headers=auth_headers,
        )
    resp = await client.get("/api/v1/analyses", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 3


@pytest.mark.asyncio
async def test_biomarker_stats(client: AsyncClient, auth_headers: dict):
    patient_id, biomarker_id = await _setup(client, auth_headers)
    for val in [3.0, 7.0, 12.0]:
        await client.post(
            "/api/v1/analyses",
            json={
                "patient_id": patient_id,
                "sample_date": "2025-02-01",
                "visit_label": "Baseline",
                "results": [{"biomarker_id": biomarker_id, "value": val}],
            },
            headers=auth_headers,
        )
    resp = await client.get("/api/v1/analyses/stats/summary", headers=auth_headers)
    assert resp.status_code == 200
    stats = resp.json()
    assert len(stats) >= 1
    stat = stats[0]
    assert stat["biomarker_code"] == "CRP"
    assert stat["sample_count"] == 3
    assert stat["min_value"] == 3.0
    assert stat["max_value"] == 12.0
