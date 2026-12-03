from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from authorization.policy_engine import authorize
from authorization.policies import PROJECT_VIEW, TASK_CREATE, TASK_UPDATE, TASK_DELETE
from projects.models import Project
from .models import Task
from .serializers import TaskSerializer

class ProjectTaskListCreateView(APIView):
    def get_project(self, pk): return get_object_or_404(Project, pk=pk)
    def get(self, request, pk):
        project = self.get_project(pk); authorize(request.user, PROJECT_VIEW, project)
        qs = Task.objects.filter(project=project).select_related("created_by", "assignee", "project")
        if request.query_params.get("status"): qs = qs.filter(status=request.query_params["status"])
        if request.query_params.get("priority"): qs = qs.filter(priority=request.query_params["priority"])
        if request.query_params.get("search"):
            from django.db.models import Q
            term = request.query_params["search"]
            qs = qs.filter(Q(title__icontains=term) | Q(description__icontains=term))
        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination(); paginator.page_size_query_param = "page_size"; paginator.max_page_size = 100
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(TaskSerializer(page, many=True).data)
    def post(self, request, pk):
        project = self.get_project(pk); authorize(request.user, TASK_CREATE, project)
        serializer = TaskSerializer(data=request.data, context={"project": project, "request": request}); serializer.is_valid(raise_exception=True)
        task = serializer.save(project=project, created_by=request.user)
        return Response(TaskSerializer(task).data, status=status.HTTP_201_CREATED)

class TaskDetailView(APIView):
    def get_task(self, pk): return get_object_or_404(Task.objects.select_related("project", "created_by", "assignee"), pk=pk)
    def get(self, request, pk):
        task = self.get_task(pk); authorize(request.user, PROJECT_VIEW, task.project)
        return Response(TaskSerializer(task).data)
    def patch(self, request, pk):
        task = self.get_task(pk); authorize(request.user, TASK_UPDATE, task)
        serializer = TaskSerializer(task, data=request.data, partial=True, context={"request": request}); serializer.is_valid(raise_exception=True); serializer.save()
        return Response(TaskSerializer(task).data)
    def delete(self, request, pk):
        task = self.get_task(pk); authorize(request.user, TASK_DELETE, task); task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
