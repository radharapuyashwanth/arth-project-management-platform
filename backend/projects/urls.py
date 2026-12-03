from django.urls import path
from .views import ProjectListCreateView, ProjectDetailView, ProjectMembersView, ProjectMemberDeleteView
urlpatterns = [
    path("projects/", ProjectListCreateView.as_view(), name="project-list"),
    path("projects/<int:pk>/", ProjectDetailView.as_view(), name="project-detail"),
    path("projects/<int:pk>/members/", ProjectMembersView.as_view(), name="project-members"),
    path("projects/<int:pk>/members/<int:user_id>/", ProjectMemberDeleteView.as_view(), name="project-member-delete"),
]
