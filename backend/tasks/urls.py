from django.urls import path
from .views import ProjectTaskListCreateView, TaskDetailView
urlpatterns = [
    path("projects/<int:pk>/tasks/", ProjectTaskListCreateView.as_view(), name="project-tasks"),
    path("tasks/<int:pk>/", TaskDetailView.as_view(), name="task-detail"),
]
