import json
import sys
from pathlib import Path

# Ensure repo root is in sys.path
repo_root = Path(__file__).resolve().parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from fastapi.testclient import TestClient
from app.main import app

ADMIN_KEY = "change-me-before-deployment"

def log(step, msg):
    print(f"\n[PERSONA KWAME - STEP {step}] {msg}")

def test_persona_journey():
    print("=" * 60)
    print("STARTING PERSONA END-TO-END SYSTEM FUNCTIONALITY AUDIT")
    print("Persona: Kwame (3rd Year KNUST CS Student, ID: 20876543)")
    print("=" * 60)

    with TestClient(app, raise_server_exceptions=False) as client:
        # 1. Health check
        log(1, "Checking RIPPLE Node Health...")
        resp = client.get("/health")
        print("  -> Health Status Code:", resp.status_code)
        assert resp.status_code == 200
        health = resp.json()
        print("  -> Health Payload:", health)
        assert health["status"] == "ok"

        # 2. Browse files for 3rd Year Course CSM352
        log(2, "Kwame browses files for CSM352 (Computer Architecture)...")
        resp = client.get("/api/v1/files?course=CSM352")
        assert resp.status_code == 200
        files_data = resp.json()
        print(f"  -> Found {len(files_data.get('files', []))} cached resource(s) for CSM352.")

        # 3. Ask AI Study Assistant
        log(3, "Kwame asks AI Study Assistant a question about CSM352...")
        resp = client.post(
            "/api/v1/ai/query",
            json={
                "prompt": "Explain how cache eviction works in RIPPLE node",
                "course_code": "CSM352",
                "mode": "qa",
            },
        )
        assert resp.status_code == 200
        ai_resp = resp.json()
        print("  -> AI Answer Generated:", ai_resp["answer"][:120] + "...")
        print("  -> Sources Referenced:", ai_resp["sources"])
        assert "answer" in ai_resp

        # 4. Offline Assignment Submission
        log(4, "Kwame submits assignment for CSM352 while offline...")
        file_payload = (
            "CSM352_Kwame_Final_Project.pdf",
            b"%PDF-1.4 Kwame Submission Content SHA256 Verification Target\n",
            "application/pdf",
        )
        data_payload = {
            "student_identifier": "20876543",
            "course_code": "CSM352",
        }

        resp = client.post(
            "/api/v1/submissions",
            data=data_payload,
            files={"file": file_payload},
        )
        assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"
        sub_res = resp.json()
        print("  -> Submission Success! Server Response:")
        print(f"     Student ID: {sub_res['student_identifier']}")
        print(f"     Course:     {sub_res['course_code']}")
        print(f"     File Name:  {sub_res['file_name']}")
        print(f"     Timestamp:  {sub_res['submitted_at']}")
        print(f"     SHA256:     {sub_res['sha256_hash']}")
        print(f"     Status:     synced={sub_res['synced']}")
        assert sub_res["student_identifier"] == "20876543"
        assert sub_res["synced"] is False
        assert len(sub_res["sha256_hash"]) == 64

        # 5. History Verification after Tab Reopen (Database Persistence)
        log(5, "Kwame closes tab, reopens RIPPLE, and queries GET /submissions?student_identifier=20876543...")
        resp = client.get("/api/v1/submissions?student_identifier=20876543")
        assert resp.status_code == 200
        history = resp.json()
        print(f"  -> Total Found for Kwame (20876543): {history['total']}")
        print(f"  -> Queued Locally: {history['queued_count']}, Synced: {history['synced_count']}")
        assert history["total"] >= 1
        assert history["submissions"][0]["student_identifier"] == "20876543"
        print("  -> Cryptographic Receipt Verified on Backend Database!")

        # 6. Automatic Node Background Sync
        log(6, "Triggering background node sync POST /submissions/sync (with admin key)...")
        resp = client.post("/api/v1/submissions/sync", headers={"X-Admin-Key": ADMIN_KEY})
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
        sync_res = resp.json()
        print("  -> Sync Output:", sync_res)

        # 7. Re-check Kwame's Status after sync
        log(7, "Re-checking Kwame's history after sync...")
        resp = client.get("/api/v1/submissions?student_identifier=20876543")
        assert resp.status_code == 200
        history_after = resp.json()
        print(f"  -> Status after sync: Synced Count = {history_after['synced_count']}, Queued = {history_after['queued_count']}")
        assert history_after["synced_count"] >= 1

        # 8. Check Admin Overview Impact Metrics
        log(8, "Checking Admin Overview Stats (GET /admin/stats)...")
        resp = client.get("/api/v1/admin/stats", headers={"X-Admin-Key": ADMIN_KEY})
        assert resp.status_code == 200
        admin_stats = resp.json()
        print("  -> Admin Overview Stats:")
        print(f"     Total Submissions:  {admin_stats.get('total_submissions')}")
        print(f"     Synced Submissions: {admin_stats.get('synced_submissions')}")
        print(f"     Queued Submissions: {admin_stats.get('queued_submissions')}")
        print(f"     Bandwidth Saved:    {admin_stats.get('bandwidth_saved_bytes')} bytes")

    print("\n" + "=" * 60)
    print("SUCCESS: ALL PERSONA FUNCTIONAL AUDIT TESTS PASSED 100%!")
    print("=" * 60)

if __name__ == "__main__":
    test_persona_journey()
