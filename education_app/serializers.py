# education_app/serializers.py

from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers
from .models import Flashcard, QAHistory, Quiz, Question, Answer, UserQuizHistory, Story, Task

User = get_user_model()


# 🔹 User & Auth Serializers
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name",
            "education_level", "created_at", "updated_at", "is_active"
        ]
        read_only_fields = ["id", "created_at", "updated_at", "is_active"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={"input_type": "password"})
    password2 = serializers.CharField(write_only=True, required=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "password2", "education_level"]

    def validate(self, data): #### type: ignore
        if data["password"] != data["password2"]:
            raise serializers.ValidationError("Passwords must match.")
        return data

    def create(self, validated_data):
        validated_data.pop("password2")
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            education_level=validated_data.get("education_level", "")
        )
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=False)
    email = serializers.EmailField(required=False)
    password = serializers.CharField(write_only=True)

    def validate(self, data): #### type: ignore
        username = data.get("username")
        email = data.get("email")
        password = data.get("password")

        if not username and not email:
            raise serializers.ValidationError("Username or email is required")

        user = None
        if username:
            user = authenticate(username=username, password=password)
        elif email:
            try:
                user_obj = User.objects.get(email=email)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                raise serializers.ValidationError("Invalid email or password")

        if not user:
            raise serializers.ValidationError("Invalid credentials")

        return user



# 🔹 Flashcard Serializer
class FlashcardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flashcard
        fields = [
            "id", "user", "question", "answer", "category",
            "difficulty", "review_count", "last_reviewed", "created_at"
        ]
        read_only_fields = ["id", "user", "review_count", "last_reviewed", "created_at"]


# 🔹 Story Serializer
class StorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Story
        fields = [
            "id", "user", "title", "content",
            "sentiment_score", "sentiment_label", "sentiment_data", "created_at"
        ]
        read_only_fields = ["id", "user", "sentiment_score", "sentiment_label", "sentiment_data", "created_at"]


# 🔹 Quiz & Question Serializers
class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ["id", "quiz", "text", "options", "correct_answer"]
        read_only_fields = ["id", "quiz"]


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ["id", "question", "user", "selected_option", "is_correct", "answered_at"]
        read_only_fields = ["id", "user", "is_correct", "answered_at"]


class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "title", "topic", "description", "created_by", "created_at", "questions"]
        read_only_fields = ["id", "created_by", "created_at", "questions"]


class UserQuizHistorySerializer(serializers.ModelSerializer):
    quiz = QuizSerializer(read_only=True)

    class Meta:
        model = UserQuizHistory
        fields = ["id", "user", "quiz", "best_score", "attempts", "last_attempt_date"]
        read_only_fields = ["id", "user", "quiz", "last_attempt_date"]


# 🔹 Q&A Serializer
class QAHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = QAHistory
        fields = ["id", "user", "question", "answer", "confidence_score", "created_at"]
        read_only_fields = ["id", "user", "answer", "confidence_score", "created_at"]


# 🔹 Task Serializer
class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            "id", "user", "title", "description",
            "priority", "status", "due_date",
            "created_at", "updated_at"
        ]
        read_only_fields = ["id", "user", "created_at", "updated_at"]
