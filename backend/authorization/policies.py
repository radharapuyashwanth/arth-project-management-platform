"""Pure PBAC policy predicates. Keep authorization rules here, not in API views."""
from projects.models import ProjectMember
from tasks.models import Task

PROJECT_VIEW = "project.view"
PROJECT_UPDATE = "project.update"
PROJECT_DELETE = "project.delete"
TASK_CREATE = "task.create"
TASK_UPDATE = "task.update"
TASK_DELETE = "task.delete"
TASK_COMPLETE = "task.complete"

def is_project_member(user, project):
    return ProjectMember.objects.filter(project=project, user=user).exists()

def project_visibility(user, project):
    return is_project_member(user, project)

def project_update(user, project):
    return project.owner_id == user.id

def project_delete(user, project):
    return project.owner_id == user.id

def task_creation(user, project):
    return is_project_member(user, project)

def task_update(user, task):
    return task.created_by_id == user.id or task.assignee_id == user.id

def task_delete(user, task):
    return task.status == Task.Status.TODO and task.project.owner_id == user.id

def task_completion(user, task):
    return bool(task.assignee_id and task.title.strip() and task.description.strip())
