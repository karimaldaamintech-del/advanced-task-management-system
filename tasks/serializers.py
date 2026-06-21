from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Task, Category

# 1. سيريلايزر خاص بالمستخدم (لعرض بيانات محدودة عنه)
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

# سيريلايزر مخصص لإنشاء مستخدم جديد من الـ UI
class RegisterUserSerializer(serializers.ModelSerializer):
    # جعل الباسورد حقل للكتابة فقط عشان ما يظهرش في الـ Response لأمان المستخدم
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']

    # دالة مخصصة لإنشاء المستخدم وتشفير الباسورد
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user


# 2. سيريلايزر الخاص بالتصنيفات
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']

# 3. السيريلايزر الرئيسي للمهام (الـ Masterpiece)
class TaskSerializer(serializers.ModelSerializer):
    # عرض بيانات المستخدم والتصنيف كاملة عند القراءة (Nested Serializers)
    assigned_to_detail = UserSerializer(source='assigned_to', read_only=True)
    category_detail = CategorySerializer(source='category', read_only=True)
    
    # حقل مخصص يتم حسابه برمجياً (Read-only)
    priority_display = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'priority', 'priority_display',
            'is_completed', 'created_at', 'category', 'category_detail', 
            'assigned_to', 'assigned_to_detail'
        ]
        # جعل حقول التفاصيل للقراءة فقط حتى نستخدم المعرفات (IDs) عند الإنشاء والتعديل
        extra_kwargs = {
            'assigned_to': {'write_only': True},
            'category': {'write_only': True}
        }


    # جلب القيمة النصية للـ Priority بدلاً من الحرف المفرط
    def get_priority_display(self, obj):
        return obj.get_priority_display()

    # --- الـ Validation (التحقق من البيانات) ---
    
    # 1. Field-level validation (على حقل العنوان)

    def validate_title(self, value):
        if "test" in value.lower():
            raise serializers.ValidationError("لا يمكنك استخدام كلمة 'test' كعنوان للمهمة!")
        return value

    # 2. Object-level validation (على مستوى السيريلايزر ككل)
    def validate(self, data):
        # كمثال: إذا كانت الأولوية High، يجب كتابة وصف للمهمة
        if data.get('priority') == 'H' and not data.get('description'):
            raise serializers.ValidationError({
                "description": "يجب كتابة وصف للمهمة إذا كانت ذات أهمية عالية (High Priority)."
            })
        return data