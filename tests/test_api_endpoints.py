from datetime import datetime

import pytest


class TestPatientAPI:
    """Tests for Patient API endpoints."""

    def test_get_empty_patients(self, client):
        """Test retrieving empty patients list."""
        response = client.get("/patients")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_patient(self, client):
        """Test creating a patient."""
        patient_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "5551234567",
        }
        response = client.post("/patients", json=patient_data)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "John Doe"
        assert data["email"] == "john@example.com"
        assert data["phone"] == "5551234567"
        assert "id" in data

    def test_create_patient_duplicate_email(self, client):
        """Test that duplicate email is rejected."""
        patient_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "5551234567",
        }
        response1 = client.post("/patients", json=patient_data)
        assert response1.status_code == 201

        response2 = client.post("/patients", json=patient_data)
        assert response2.status_code == 409
        assert "already exists" in response2.json()["detail"]

    def test_get_all_patients(self, client):
        """Test retrieving all patients."""
        patient1 = {
            "name": "Alice",
            "email": "alice@example.com",
            "phone": "5551111111",
        }
        patient2 = {
            "name": "Bob",
            "email": "bob@example.com",
            "phone": "5552222222",
        }
        client.post("/patients", json=patient1)
        client.post("/patients", json=patient2)

        response = client.get("/patients")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_patient_by_id(self, client):
        """Test retrieving a specific patient by ID."""
        patient_data = {
            "name": "Charlie",
            "email": "charlie@example.com",
            "phone": "5553333333",
        }
        create_response = client.post("/patients", json=patient_data)
        patient_id = create_response.json()["id"]

        response = client.get(f"/patients/{patient_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Charlie"

    def test_get_nonexistent_patient(self, client):
        """Test retrieving a patient that doesn't exist."""
        response = client.get("/patients/99999")
        assert response.status_code == 404


class TestDoctorAPI:
    """Tests for Doctor API endpoints."""

    def test_get_empty_doctors(self, client):
        """Test retrieving empty doctors list."""
        response = client.get("/doctors")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_doctor(self, client):
        """Test creating a doctor."""
        doctor_data = {
            "name": "Dr. Smith",
            "specialization": "Cardiology",
        }
        response = client.post("/doctors", json=doctor_data)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Dr. Smith"
        assert data["specialization"] == "Cardiology"
        assert "id" in data

    def test_get_all_doctors(self, client):
        """Test retrieving all doctors."""
        doctor1 = {"name": "Dr. Smith", "specialization": "Cardiology"}
        doctor2 = {"name": "Dr. Jones", "specialization": "Neurology"}
        client.post("/doctors", json=doctor1)
        client.post("/doctors", json=doctor2)

        response = client.get("/doctors")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_doctor_by_id(self, client):
        """Test retrieving a specific doctor by ID."""
        doctor_data = {"name": "Dr. Brown", "specialization": "Orthopedics"}
        create_response = client.post("/doctors", json=doctor_data)
        doctor_id = create_response.json()["id"]

        response = client.get(f"/doctors/{doctor_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Dr. Brown"

    def test_get_nonexistent_doctor(self, client):
        """Test retrieving a doctor that doesn't exist."""
        response = client.get("/doctors/99999")
        assert response.status_code == 404


class TestAppointmentAPI:
    """Tests for Appointment API endpoints."""

    @pytest.fixture
    def patient_and_doctor(self, client):
        """Helper to create a patient and doctor."""
        patient_response = client.post(
            "/patients",
            json={
                "name": "Patient",
                "email": "patient@example.com",
                "phone": "5551234567",
            },
        )
        doctor_response = client.post(
            "/doctors",
            json={
                "name": "Dr. Test",
                "specialization": "Testing",
            },
        )
        return (
            patient_response.json()["id"],
            doctor_response.json()["id"],
        )

    def test_get_empty_appointments(self, client):
        """Test retrieving empty appointments list."""
        response = client.get("/appointments")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_appointment(self, client, patient_and_doctor):
        """Test creating an appointment."""
        patient_id, doctor_id = patient_and_doctor
        start = datetime(2026, 8, 15, 10, 0)
        end = datetime(2026, 8, 15, 11, 0)

        appointment_data = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": start.isoformat(),
            "appointment_end": end.isoformat(),
        }
        response = client.post("/appointments", json=appointment_data)
        assert response.status_code == 201
        data = response.json()
        assert data["patient_id"] == patient_id
        assert data["doctor_id"] == doctor_id
        assert "id" in data

    def test_create_appointment_invalid_time(self, client, patient_and_doctor):
        """Test that appointment with start >= end is rejected."""
        patient_id, doctor_id = patient_and_doctor
        start = datetime(2026, 8, 15, 11, 0)
        end = datetime(2026, 8, 15, 10, 0)

        appointment_data = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": start.isoformat(),
            "appointment_end": end.isoformat(),
        }
        response = client.post("/appointments", json=appointment_data)
        assert response.status_code == 400

    def test_create_appointment_nonexistent_patient(self, client):
        """Test creating appointment with non-existent patient."""
        doctor_response = client.post(
            "/doctors",
            json={"name": "Dr. Test", "specialization": "Testing"},
        )
        doctor_id = doctor_response.json()["id"]
        start = datetime(2026, 8, 15, 10, 0)
        end = datetime(2026, 8, 15, 11, 0)

        appointment_data = {
            "patient_id": 99999,
            "doctor_id": doctor_id,
            "appointment_start": start.isoformat(),
            "appointment_end": end.isoformat(),
        }
        response = client.post("/appointments", json=appointment_data)
        assert response.status_code == 404

    def test_create_appointment_nonexistent_doctor(self, client):
        """Test creating appointment with non-existent doctor."""
        patient_response = client.post(
            "/patients",
            json={
                "name": "Patient",
                "email": "patient@example.com",
                "phone": "5551234567",
            },
        )
        patient_id = patient_response.json()["id"]
        start = datetime(2026, 8, 15, 10, 0)
        end = datetime(2026, 8, 15, 11, 0)

        appointment_data = {
            "patient_id": patient_id,
            "doctor_id": 99999,
            "appointment_start": start.isoformat(),
            "appointment_end": end.isoformat(),
        }
        response = client.post("/appointments", json=appointment_data)
        assert response.status_code == 404

    def test_get_appointment_by_id(self, client, patient_and_doctor):
        """Test retrieving a specific appointment by ID."""
        patient_id, doctor_id = patient_and_doctor
        start = datetime(2026, 8, 15, 10, 0)
        end = datetime(2026, 8, 15, 11, 0)

        appointment_data = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": start.isoformat(),
            "appointment_end": end.isoformat(),
        }
        create_response = client.post("/appointments", json=appointment_data)
        appointment_id = create_response.json()["id"]

        response = client.get(f"/appointments/{appointment_id}")
        assert response.status_code == 200

    def test_get_nonexistent_appointment(self, client):
        """Test retrieving an appointment that doesn't exist."""
        response = client.get("/appointments/99999")
        assert response.status_code == 404


class TestOverlappingAppointments:
    """Tests for overlapping appointment prevention (business rule)."""

    @pytest.fixture
    def patient_and_doctor(self, client):
        """Helper to create a patient and doctor."""
        patient_response = client.post(
            "/patients",
            json={
                "name": "Patient",
                "email": "patient@example.com",
                "phone": "5551234567",
            },
        )
        doctor_response = client.post(
            "/doctors",
            json={
                "name": "Dr. Test",
                "specialization": "Testing",
            },
        )
        return (
            patient_response.json()["id"],
            doctor_response.json()["id"],
        )

    def test_reject_overlapping_appointment_contained(self, client, patient_and_doctor):
        """Test that appointment fully contained within existing appointment is rejected."""
        patient_id, doctor_id = patient_and_doctor

        # Create first appointment: 10:00 - 11:00
        first_appointment = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": datetime(2026, 8, 15, 10, 0).isoformat(),
            "appointment_end": datetime(2026, 8, 15, 11, 0).isoformat(),
        }
        response1 = client.post("/appointments", json=first_appointment)
        assert response1.status_code == 201

        # Try to create overlapping appointment: 10:30 - 11:30
        second_appointment = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": datetime(2026, 8, 15, 10, 30).isoformat(),
            "appointment_end": datetime(2026, 8, 15, 11, 30).isoformat(),
        }
        response2 = client.post("/appointments", json=second_appointment)
        assert response2.status_code == 409

    def test_reject_overlapping_appointment_partial(self, client, patient_and_doctor):
        """Test partial overlap rejection."""
        patient_id, doctor_id = patient_and_doctor

        # Create first appointment: 10:00 - 11:00
        first_appointment = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": datetime(2026, 8, 15, 10, 0).isoformat(),
            "appointment_end": datetime(2026, 8, 15, 11, 0).isoformat(),
        }
        response1 = client.post("/appointments", json=first_appointment)
        assert response1.status_code == 201

        # Try to create overlapping appointment: 09:30 - 10:30
        second_appointment = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": datetime(2026, 8, 15, 9, 30).isoformat(),
            "appointment_end": datetime(2026, 8, 15, 10, 30).isoformat(),
        }
        response2 = client.post("/appointments", json=second_appointment)
        assert response2.status_code == 409

    def test_allow_adjacent_appointment(self, client, patient_and_doctor):
        """Test that adjacent (non-overlapping) appointment is allowed."""
        patient_id, doctor_id = patient_and_doctor

        # Create first appointment: 10:00 - 11:00
        first_appointment = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": datetime(2026, 8, 15, 10, 0).isoformat(),
            "appointment_end": datetime(2026, 8, 15, 11, 0).isoformat(),
        }
        response1 = client.post("/appointments", json=first_appointment)
        assert response1.status_code == 201

        # Create adjacent appointment: 11:00 - 12:00 (starts when previous ends)
        second_appointment = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": datetime(2026, 8, 15, 11, 0).isoformat(),
            "appointment_end": datetime(2026, 8, 15, 12, 0).isoformat(),
        }
        response2 = client.post("/appointments", json=second_appointment)
        assert response2.status_code == 201

    def test_allow_different_doctor_overlap(self, client):
        """Test that same time slot for different doctors is allowed."""
        # Create two doctors and two patients
        doctor1_response = client.post(
            "/doctors",
            json={"name": "Dr. Smith", "specialization": "Cardiology"},
        )
        doctor2_response = client.post(
            "/doctors",
            json={"name": "Dr. Jones", "specialization": "Neurology"},
        )
        doctor1_id = doctor1_response.json()["id"]
        doctor2_id = doctor2_response.json()["id"]

        patient1_response = client.post(
            "/patients",
            json={
                "name": "Patient1",
                "email": "patient1@example.com",
                "phone": "5551111111",
            },
        )
        patient2_response = client.post(
            "/patients",
            json={
                "name": "Patient2",
                "email": "patient2@example.com",
                "phone": "5552222222",
            },
        )
        patient1_id = patient1_response.json()["id"]
        patient2_id = patient2_response.json()["id"]

        # Create appointment for doctor1: 10:00 - 11:00
        appointment1 = {
            "patient_id": patient1_id,
            "doctor_id": doctor1_id,
            "appointment_start": datetime(2026, 8, 15, 10, 0).isoformat(),
            "appointment_end": datetime(2026, 8, 15, 11, 0).isoformat(),
        }
        response1 = client.post("/appointments", json=appointment1)
        assert response1.status_code == 201

        # Create appointment for doctor2 at same time: 10:00 - 11:00 (should be allowed)
        appointment2 = {
            "patient_id": patient2_id,
            "doctor_id": doctor2_id,
            "appointment_start": datetime(2026, 8, 15, 10, 0).isoformat(),
            "appointment_end": datetime(2026, 8, 15, 11, 0).isoformat(),
        }
        response2 = client.post("/appointments", json=appointment2)
        assert response2.status_code == 201


class TestHealthAndRoot:
    """Tests for health check and root endpoints."""

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200

    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
