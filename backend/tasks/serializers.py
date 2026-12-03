from rest_framework import serializers
from accounts.serializers import UserSerializer
from projects.models import ProjectMember
from .models import Task
from authorization.policy_engine import authorize
from authorization.policies import TASK_COMPLETE

class TaskSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    assignee = UserSerializer(read_only=True)
    assignee_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    project_id = serializers.IntegerField(write_only=True, required=False)
    class Meta:
        model = Task
        fields = ("id", "project", "project_id", "title", "description", "created_by", "assignee", "assignee_id", "priority", "status", "due_date", "created_at", "updated_at")
        read_only_fields = ("id", "project", "created_by", "assignee", "created_at", "updated_at")
    def validate(self, attrs):
        project = self.context.get("project") or self.instance.project
        assignee_id = attrs.get("assignee_id", self.instance.assignee_id if self.instance else None)
        if assignee_id and not ProjectMember.objects.filter(project=project, user_id=assignee_id).exists():
            raise serializers.ValidationError({"assignee_id": "Assignee must be a member of this project."})
        status_value = attrs.get("status", self.instance.status if self.instance else Task.Status.TODO)
        if status_value == Task.Status.COMPLETED:
            # Evaluate completion against the final proposed values, without persisting them first.
            probe = self.instance
            if probe is None:
                probe = Task(project=project, title=attrs.get("title", ""), description=attrs.get("description", ""), assignee_id=assignee_id)
            else:
                probe.title = attrs.get("title", probe.title)
                probe.description = attrs.get("description", probe.description)
                probe.assignee_id = assignee_id
            authorize(self.context["request"].user, TASK_COMPLETE, probe)
        return attrs
    def create(self, validated_data):
        assignee_id = validated_data.pop("assignee_id", None)
        validated_data.pop("project_id", None)
        task = Task.objects.create(**validated_data)
        if assignee_id: task.assignee_id = assignee_id; task.save(update_fields=["assignee"])
        return task
    def update(self, instance, validated_data):
        assignee_id = validated_data.pop("assignee_id", serializers.empty)
        validated_data.pop("project_id", None)
        for key, value in validated_data.items(): setattr(instance, key, value)
        if assignee_id is not serializers.empty: instance.assignee_id = assignee_id
        instance.save()
        return instance
