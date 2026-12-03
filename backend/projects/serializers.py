from rest_framework import serializers
from accounts.models import User
from accounts.serializers import UserSerializer
from .models import Project, ProjectMember

class ProjectSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    member_count = serializers.IntegerField(source="memberships.count", read_only=True)
    class Meta:
        model = Project
        fields = ("id", "name", "description", "owner", "member_count", "created_at", "updated_at")
        read_only_fields = ("id", "owner", "member_count", "created_at", "updated_at")

class MemberSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    email = serializers.EmailField(write_only=True, required=False)
    class Meta:
        model = ProjectMember
        fields = ("id", "user", "email", "joined_at")
        read_only_fields = ("id", "user", "joined_at")
    def create(self, validated_data):
        email = validated_data.pop("email", "").lower()
        try: user = User.objects.get(email=email)
        except User.DoesNotExist: raise serializers.ValidationError({"email": "No registered user found with this email."})
        project = self.context["project"]
        if ProjectMember.objects.filter(project=project, user=user).exists():
            raise serializers.ValidationError({"email": "This user is already a project member."})
        return ProjectMember.objects.create(project=project, user=user)
