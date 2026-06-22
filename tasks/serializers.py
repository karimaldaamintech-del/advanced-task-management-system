from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Project, Task, Comment, Category

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']

class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.ReadOnlyField(source='author.username')

    class Meta:
        model = Comment
        fields = ['id', 'task', 'author', 'author_name', 'content', 'created_at']
        read_only_fields = ['author', 'created_at']

class TaskSerializer(serializers.ModelSerializer):
    assigned_to_detail = UserSerializer(source='assigned_to', read_only=True)
    categories_detail = CategorySerializer(source='categories', many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    
    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), required=False, allow_null=True
    )
    categories = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), many=True, required=False
    )

    class Meta:
        model = Task
        fields = [
            'id', 'project', 'title', 'description', 'status', 'priority', 
            'due_date', 'assigned_to', 'assigned_to_detail', 'categories', 
            'categories_detail', 'comments', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def validate_title(self, value):
        if len(value) < 5:
            raise serializers.ValidationError("The task title must be at least 5 characters long.")
        return value

    def validate(self, data):
        status = data.get('status')
        due_date = data.get('due_date')
        
        if not due_date and self.instance:
            due_date = self.instance.due_date

        from django.utils import timezone
        if status != 'COMPLETED' and due_date and due_date < timezone.now().date():
            raise serializers.ValidationError({
                "due_date": "You cannot set a past due date for an active or pending task."
            })
        return data

class ProjectSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, read_only=True)
    owner_name = serializers.ReadOnlyField(source='owner.username')
    task_count = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            'id', 'name', 'description', 'owner', 'owner_name', 
            'start_date', 'end_date', 'tasks', 'task_count', 'created_at'
        ]
        read_only_fields = ['owner', 'created_at']

    def get_task_count(self, obj):
        return obj.tasks.count()

    def validate(self, data):
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        if self.instance:
            if not start_date: start_date = self.instance.start_date
            if not end_date: end_date = self.instance.end_date

        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError({
                "end_date": "The project end date must be after the start date."
            })
        return data