# education_app/views.py

from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, throttle_classes
from rest_framework.response import Response
from rest_framework.renderers import TemplateHTMLRenderer, JSONRenderer
from rest_framework.throttling import UserRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from celery.result import AsyncResult
from rest_framework.views import APIView
from django.conf import settings


from .models import Flashcard, QAHistory, Quiz, Question, Answer, UserQuizHistory, Story, Task
from .serializers import (
    UserSerializer, RegisterSerializer, LoginSerializer,
    FlashcardSerializer, QAHistorySerializer, QuizSerializer,
    StorySerializer, TaskSerializer
)
from .tasks import (
    analyze_story_sentiment_task,
    generate_educational_content_task,
    answer_question_task
)

User = get_user_model()


# 🔹 Auth ViewSet
class AuthViewSet(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]
    renderer_classes = [TemplateHTMLRenderer, JSONRenderer]

    @action(detail=False, methods=["post"])
    def register(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user) ### type: ignore
            return Response({
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            }, template_name="auth/register_success.html")
        return Response({"errors": serializer.errors}, template_name="auth/register.html")

    @action(detail=False, methods=["post"])
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data
            refresh = RefreshToken.for_user(user) ### type: ignore
            return Response({
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            }, template_name="auth/dashboard.html")
        return Response({"errors": serializer.errors}, template_name="auth/login.html")

    @action(detail=False, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def logout(self, request):
        try:
            token = RefreshToken(request.data["refresh"])
            token.blacklist()
            return Response({"message": "Logged out"}, template_name="auth/logout.html")
        except Exception:
            return Response({"error": "Invalid refresh"}, template_name="auth/logout.html")

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def profile(self, request):
        return Response({"user": UserSerializer(request.user).data}, template_name="auth/profile.html")

    @action(detail=False, methods=["put"], permission_classes=[permissions.IsAuthenticated])
    def update_profile(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"user": serializer.data}, template_name="auth/profile_updated.html")
        return Response({"errors": serializer.errors}, template_name="auth/profile.html")


# 🔹 Story ViewSet
class StoryViewSet(viewsets.ModelViewSet):
    serializer_class = StorySerializer
    renderer_classes = [TemplateHTMLRenderer, JSONRenderer]

    def get_queryset(self):  ### type: ignore
        return Story.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"])
    @throttle_classes([UserRateThrottle])
    def analyze_sentiment(self, request, pk=None):
        story = self.get_object()
        task = analyze_story_sentiment_task.delay(story.id)
        return Response(
            {"task_id": task.id, "message": "Sentiment analysis in progress"},
            template_name="stories/detail.html"
        )


# 🔹 Flashcard ViewSet
class FlashcardViewSet(viewsets.ModelViewSet):
    serializer_class = FlashcardSerializer
    renderer_classes = [TemplateHTMLRenderer, JSONRenderer]

    def get_queryset(self): ### type: ignore
        return Flashcard.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        flashcard = self.get_object()
        flashcard.review_count += 1
        flashcard.last_reviewed = timezone.now()
        flashcard.save()
        return Response(self.get_serializer(flashcard).data, template_name="flashcards/review.html")


# 🔹 Quiz ViewSet
class QuizViewSet(viewsets.ModelViewSet):
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer
    renderer_classes = [TemplateHTMLRenderer, JSONRenderer]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=["post"])
    @throttle_classes([UserRateThrottle])
    def generate(self, request):
        topic = request.data.get("topic")
        if not topic:
            return Response({"error": "Topic required"}, status=status.HTTP_400_BAD_REQUEST)

        task = generate_educational_content_task.delay(topic, "quiz", request.user.id) ##### type: ignore
        return Response({"task_id": task.id}, template_name="quizzes/generating.html")

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        quiz = self.get_object()
        answers = request.data.get("answers", [])
        score = 0

        for ans in answers:
            try:
                question = Question.objects.get(id=ans["question"], quiz=quiz)
                is_correct = question.correct_answer == ans["selected_option"]
                Answer.objects.create(
                    question=question,
                    user=request.user,
                    selected_option=ans["selected_option"],
                    is_correct=is_correct
                )
                if is_correct:
                    score += 1
            except Question.DoesNotExist:
                continue

        history, _ = UserQuizHistory.objects.get_or_create(user=request.user, quiz=quiz)
        history.attempts += 1
        if score > history.best_score:
            history.best_score = score
        history.save()

        return Response(
            {"quiz": QuizSerializer(quiz).data, "score": score, "best_score": history.best_score},
            template_name="quizzes/result.html"
        )


# 🔹 Q&A History ViewSet
class QAHistoryViewSet(viewsets.ModelViewSet):
    serializer_class = QAHistorySerializer
    renderer_classes = [TemplateHTMLRenderer, JSONRenderer]

    def get_queryset(self): ##### type: ignore
        return QAHistory.objects.filter(user=self.request.user)

    @action(detail=False, methods=["post"])
    @throttle_classes([UserRateThrottle])
    def ask(self, request):
        question = request.data.get("question")
        context = request.data.get("context", "")
        task = answer_question_task.delay(request.user.id, question, context) ##### type: ignore
        return Response({"task_id": task.id}, template_name="qa/result.html")


# 🔹 Task ViewSet
class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    renderer_classes = [TemplateHTMLRenderer, JSONRenderer]

    def get_queryset(self): ##### type: ignore
        return Task.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["patch"])
    def update_status(self, request, pk=None):
        task = self.get_object()
        new_status = request.data.get("status")
        if new_status not in ["pending", "in_progress", "completed"]:
            return Response({"error": "Invalid status"}, status=400)
        task.status = new_status
        task.save()
        return Response(self.get_serializer(task).data, template_name="tasks/status_update.html")


class TaskResultView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, task_id):
        res = AsyncResult(task_id)
        data = {
            "id": task_id,
            "state": res.state,
            "result": res.result if res.successful() else None,
        }
        return Response(data)
