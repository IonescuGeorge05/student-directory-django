from django.test import TestCase


class StudentsApiTests(TestCase):
    def test_list_returns_json(self):
        response = self.client.get("/api/students/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("items", response.json())

    def test_health_returns_ok(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    # Teste suplimentare pentru restul endpoint-urilor din E3.
    def test_student_detail_found(self):
        response = self.client.get("/api/students/2/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "Radu Ionescu")

    def test_student_detail_not_found(self):
        response = self.client.get("/api/students/999/")
        self.assertEqual(response.status_code, 404)

    def test_list_rejects_post(self):
        response = self.client.post("/api/students/")
        self.assertEqual(response.status_code, 405)
