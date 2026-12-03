from rest_framework.test import APITestCase
from rest_framework import status
from accounts.models import User
from .models import Project, ProjectMember

class ProjectPolicyTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner@example.com", "StrongPass123!", name="Owner")
        self.member = User.objects.create_user("member@example.com", "StrongPass123!", name="Member")
        self.outsider = User.objects.create_user("outsider@example.com", "StrongPass123!", name="Outsider")
        self.project = Project.objects.create(name="Alpha", owner=self.owner)
        ProjectMember.objects.create(project=self.project, user=self.owner)
        ProjectMember.objects.create(project=self.project, user=self.member)
    def auth(self, user): self.client.force_authenticate(user=user)
    def test_only_members_see_projects(self):
        self.auth(self.member); self.assertEqual(self.client.get(f"/api/projects/{self.project.id}/").status_code, 200)
        self.auth(self.outsider); self.assertEqual(self.client.get(f"/api/projects/{self.project.id}/").status_code, 403)
    def test_only_owner_updates_or_deletes_project(self):
        self.auth(self.member); self.assertEqual(self.client.patch(f"/api/projects/{self.project.id}/", {"name":"No"}).status_code, 403)
        self.auth(self.owner); self.assertEqual(self.client.patch(f"/api/projects/{self.project.id}/", {"name":"Updated"}).status_code, 200)

    def test_only_owner_deletes_project(self):
        self.auth(self.member); self.assertEqual(self.client.delete(f"/api/projects/{self.project.id}/").status_code, 403)
        self.auth(self.owner); self.assertEqual(self.client.delete(f"/api/projects/{self.project.id}/").status_code, 204)
