from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from authorization.policy_engine import authorize
from authorization.policies import PROJECT_VIEW, PROJECT_UPDATE, PROJECT_DELETE
from .models import Project, ProjectMember
from .serializers import ProjectSerializer, MemberSerializer

class ProjectListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectSerializer
    def get_queryset(self):
        return Project.objects.filter(memberships__user=self.request.user).select_related("owner").distinct()
    def perform_create(self, serializer):
        project = serializer.save(owner=self.request.user)
        ProjectMember.objects.create(project=project, user=self.request.user)

class ProjectDetailView(APIView):
    def get_project(self, pk): return get_object_or_404(Project.objects.select_related("owner"), pk=pk)
    def get(self, request, pk):
        project = self.get_project(pk); authorize(request.user, PROJECT_VIEW, project)
        return Response(ProjectSerializer(project).data)
    def patch(self, request, pk):
        project = self.get_project(pk); authorize(request.user, PROJECT_UPDATE, project)
        serializer = ProjectSerializer(project, data=request.data, partial=True); serializer.is_valid(raise_exception=True); serializer.save()
        return Response(serializer.data)
    def delete(self, request, pk):
        project = self.get_project(pk); authorize(request.user, PROJECT_DELETE, project); project.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class ProjectMembersView(APIView):
    def get_project(self, pk): return get_object_or_404(Project, pk=pk)
    def get(self, request, pk):
        project = self.get_project(pk); authorize(request.user, PROJECT_VIEW, project)
        return Response(MemberSerializer(project.memberships.select_related("user"), many=True).data)
    def post(self, request, pk):
        project = self.get_project(pk); authorize(request.user, PROJECT_UPDATE, project)
        serializer = MemberSerializer(data=request.data, context={"project": project}); serializer.is_valid(raise_exception=True); member = serializer.save()
        return Response(MemberSerializer(member).data, status=status.HTTP_201_CREATED)

class ProjectMemberDeleteView(APIView):
    def delete(self, request, pk, user_id):
        project = get_object_or_404(Project, pk=pk); authorize(request.user, PROJECT_UPDATE, project)
        if project.owner_id == user_id:
            return Response({"detail": "The project owner cannot remove themselves."}, status=status.HTTP_400_BAD_REQUEST)
        membership = get_object_or_404(ProjectMember, project=project, user_id=user_id); membership.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
