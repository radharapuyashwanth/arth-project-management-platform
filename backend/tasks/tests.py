from rest_framework.test import APITestCase
from accounts.models import User
from projects.models import Project, ProjectMember
from .models import Task

class TaskPolicyTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner@example.com", "StrongPass123!", name="Owner")
        self.member = User.objects.create_user("member@example.com", "StrongPass123!", name="Member")
        self.other = User.objects.create_user("other@example.com", "StrongPass123!", name="Other")
        self.project = Project.objects.create(name="Alpha", owner=self.owner)
        for user in (self.owner, self.member): ProjectMember.objects.create(project=self.project, user=user)
        self.task = Task.objects.create(project=self.project, title="Task", description="Details", created_by=self.member)
    def test_member_can_create_task_and_outsider_cannot(self):
        self.client.force_authenticate(self.member)
        self.assertEqual(self.client.post(f"/api/projects/{self.project.id}/tasks/", {"title":"New"}, format="json").status_code, 201)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.post(f"/api/projects/{self.project.id}/tasks/", {"title":"No"}, format="json").status_code, 403)
    def test_creator_or_assignee_can_update(self):
        self.client.force_authenticate(self.member)
        self.assertEqual(self.client.patch(f"/api/tasks/{self.task.id}/", {"title":"Changed"}, format="json").status_code, 200)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.patch(f"/api/tasks/{self.task.id}/", {"title":"Denied"}, format="json").status_code, 403)
    def test_assignee_can_update_task(self):
        self.task.assignee = self.member; self.task.save()
        self.client.force_authenticate(self.member)
        self.assertEqual(self.client.patch(f"/api/tasks/{self.task.id}/", {"title":"Assignee update"}, format="json").status_code, 200)

    def test_only_owner_can_delete_todo_task(self):
        self.client.force_authenticate(self.member)
        self.assertEqual(self.client.delete(f"/api/tasks/{self.task.id}/").status_code, 403)
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.delete(f"/api/tasks/{self.task.id}/").status_code, 204)
    def test_completion_requires_assignee_and_description(self):
        self.client.force_authenticate(self.member)
        response = self.client.patch(f"/api/tasks/{self.task.id}/", {"status":"Completed"}, format="json")
        self.assertEqual(response.status_code, 403)
        self.task.assignee = self.member; self.task.description = ""; self.task.save()
        response = self.client.patch(f"/api/tasks/{self.task.id}/", {"status":"Completed"}, format="json")
        self.assertEqual(response.status_code, 403)
        response = self.client.patch(f"/api/tasks/{self.task.id}/", {"description":"Now complete", "status":"Completed"}, format="json")
        self.assertEqual(response.status_code, 200)
