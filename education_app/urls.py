# education_app/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework.decorators import action
from rest_framework.response import Response

from .views import (
    AuthViewSet,
    StoryViewSet,
    FlashcardViewSet,
    QuizViewSet,
    QAHistoryViewSet,
    TaskViewSet,
)

# 🔹 DRF Router for API ViewSets
router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'stories', StoryViewSet, basename='story')
router.register(r'flashcards', FlashcardViewSet, basename='flashcard')
router.register(r'quiz', QuizViewSet, basename='quiz')
router.register(r'qa', QAHistoryViewSet, basename='qa')
router.register(r'tasks', TaskViewSet, basename='task')


# 🔹 Custom Template Routes for Frontend Pages
html_routes = [
    # Authentication
    path("auth/register/", AuthViewSet.as_view({"get": "register"}), name="register_html"),
    path("auth/login/", AuthViewSet.as_view({"post": "login"}), name="login_html"),
    path("auth/logout/", AuthViewSet.as_view({"get": "logout"}), name="logout_html"),
    path("auth/profile/", AuthViewSet.as_view({"get": "profile"}), name="profile_html"),
    path("auth/profile/update/", AuthViewSet.as_view({"get": "update_profile"}), name="update_profile_html"),

    # Stories
    path("stories/list/", StoryViewSet.as_view({"get": "list"}), name="stories_list_html"),
    path("stories/<int:pk>/detail/", StoryViewSet.as_view({"get": "retrieve"}), name="story_detail_html"),

    # Flashcards
    path("flashcards/list/", FlashcardViewSet.as_view({"get": "list"}), name="flashcards_list_html"),
    path("flashcards/<int:pk>/detail/", FlashcardViewSet.as_view({"get": "retrieve"}), name="flashcard_detail_html"),

    # Quizzes
    path("quiz/list/", QuizViewSet.as_view({"get": "list"}), name="quiz_list_html"),
    path("quiz/<int:pk>/detail/", QuizViewSet.as_view({"get": "retrieve"}), name="quiz_detail_html"),
    path("quiz/<int:pk>/results/", QuizViewSet.as_view({"get": "submit"}), name="quiz_results_html"),

    # Q&A
    path("qa/history/", QAHistoryViewSet.as_view({"get": "list"}), name="qa_history_html"),

    # Tasks
    path("tasks/list/", TaskViewSet.as_view({"get": "list"}), name="tasks_list_html"),
    path("tasks/<int:pk>/detail/", TaskViewSet.as_view({"get": "retrieve"}), name="task_detail_html"),
]

urlpatterns = [
    path("api/", include(router.urls)),   # 🔹 API endpoints
    path("", include(html_routes)),       # 🔹 HTML routes
]
