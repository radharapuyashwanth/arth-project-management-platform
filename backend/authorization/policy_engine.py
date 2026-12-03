"""Central PBAC entry point: authorize(user, action, resource)."""
from rest_framework.exceptions import PermissionDenied
from . import policies

POLICIES = {
    policies.PROJECT_VIEW: policies.project_visibility,
    policies.PROJECT_UPDATE: policies.project_update,
    policies.PROJECT_DELETE: policies.project_delete,
    policies.TASK_CREATE: policies.task_creation,
    policies.TASK_UPDATE: policies.task_update,
    policies.TASK_DELETE: policies.task_delete,
    policies.TASK_COMPLETE: policies.task_completion,
}

def authorize(user, action, resource):
    """Raise 403 when the policy denies the action; otherwise return True."""
    policy = POLICIES.get(action)
    if policy is None:
        raise PermissionDenied("No authorization policy is defined for this action.")
    if not user or not user.is_authenticated or not policy(user, resource):
        raise PermissionDenied("You are not allowed to perform this action.")
    return True
