from django.db.models import Count, Q
from rest_framework.views import APIView
from rest_framework.response import Response
from projects.models import Project
from tasks.models import Task

class DashboardStatsView(APIView):
    def get(self, request):
        projects = Project.objects.filter(memberships__user=request.user).distinct()
        tasks = Task.objects.filter(project__in=projects)
        return Response({
            "total_projects": projects.count(),
            "active_projects": projects.count(),
            "total_tasks": tasks.count(),
            "completed_tasks": tasks.filter(status=Task.Status.COMPLETED).count(),
            "pending_tasks": tasks.exclude(status=Task.Status.COMPLETED).count(),
            "my_assigned_tasks": tasks.filter(assignee=request.user).count(),
        })
