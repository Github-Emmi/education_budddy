from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


# 🔹 Base model for consistency across all tables
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True


# 🔹 Custom User with RBAC & phone support
class User(AbstractUser, BaseModel):     # type: ignore
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
        ('admin', 'Admin'),
    ]

    email = models.EmailField(unique=True)
    education_level = models.CharField(max_length=50, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    phone_number = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


# 🔹 Flashcard model with spaced repetition
class Flashcard(BaseModel):
    DIFFICULTY_CHOICES = [
        (1, 'Easy'),
        (2, 'Medium'),
        (3, 'Hard'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='flashcards')
    question = models.TextField()
    answer = models.TextField()
    category = models.CharField(max_length=100)
    difficulty = models.IntegerField(choices=DIFFICULTY_CHOICES, default=2)
    review_count = models.IntegerField(default=0)
    last_reviewed = models.DateTimeField(null=True, blank=True)
    next_review_date = models.DateTimeField(null=True, blank=True)  # For spaced repetition
    is_mastered = models.BooleanField(default=False)

    def __str__(self):
        return self.question

    class Meta:   # type: ignore
        ordering = ['-created_at']


# 🔹 AI-powered Story model with sentiment
class Story(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stories')
    title = models.CharField(max_length=200)
    content = models.TextField()
    sentiment_score = models.FloatField(null=True, blank=True)
    sentiment_label = models.CharField(max_length=50, blank=True)
    sentiment_data = models.JSONField(null=True, blank=True)  # Raw HF response
    model_used = models.CharField(max_length=100, blank=True)  # Hugging Face model
    feedback_given = models.BooleanField(default=False)

    class Meta:   # type: ignore
        ordering = ['-created_at']
        verbose_name_plural = 'Stories'


# 🔹 Quiz & Question models
class Quiz(BaseModel):
    title = models.CharField(max_length=255)
    topic = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_quizzes')
    time_limit = models.IntegerField(null=True, blank=True, help_text="Seconds allowed for quiz")

    def __str__(self):
        return f"{self.title} - {self.topic}"


class Question(BaseModel):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    options = models.JSONField()  # List of choices
    correct_answer = models.CharField(max_length=255)
    explanation = models.TextField(blank=True)  # AI explanation for correct answer
    ai_metadata = models.JSONField(null=True, blank=True)  # Hugging Face details

    def __str__(self):
        return self.text


class Answer(BaseModel):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='answers')
    selected_option = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)
    answered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.question}"


class UserQuizHistory(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_history')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='user_histories')
    best_score = models.IntegerField(default=0)
    attempts = models.IntegerField(default=0)
    last_attempt_date = models.DateTimeField(auto_now=True)

    class Meta: # type: ignore
        unique_together = ('user', 'quiz')

    def __str__(self):
        return f"{self.user} - {self.quiz} (Best Score: {self.best_score})"


# 🔹 Q&A History with AI metadata
class QAHistory(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='qa_history')
    question = models.TextField()
    answer = models.TextField()
    confidence_score = models.FloatField(default=0.0)
    source_model = models.CharField(max_length=100, blank=True)  # e.g., roberta-squad2
    response_time_ms = models.IntegerField(default=0)  # For monitoring

    class Meta: # type: ignore
        ordering = ['-created_at']
        verbose_name = 'Q&A History'
        verbose_name_plural = 'Q&A History'


# 🔹 Task Management
class Task(BaseModel):
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    due_date = models.DateField(null=True, blank=True)
    reminder_datetime = models.DateTimeField(null=True, blank=True)

    class Meta:    # type: ignore
        ordering = ['due_date', '-priority', '-created_at']

    @property
    def is_overdue(self):
        return (
            self.due_date
            and self.due_date < timezone.now().date()
            and self.status != 'completed'
        )
