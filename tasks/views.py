# D:\Projects\Advanced Task Management System\drf-serializers-mastery\tasks\views.py

from rest_framework import viewsets
from .models import Project, Task, Comment, Category
from .serializers import ProjectSerializer, TaskSerializer, CommentSerializer, CategorySerializer

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer  # <-- تعديل السطر ده بالظبط

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user if not self.request.user.is_anonymous else None)

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user if not self.request.user.is_anonymous else None)