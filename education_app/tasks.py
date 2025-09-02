import asyncio
import logging
from celery import shared_task
from django.utils import timezone

from .models import Story, QAHistory, Quiz, Question, Flashcard
from ai_integration.enhanced_huggingface import EnhancedHuggingFaceService

logger = logging.getLogger(__name__)

hf_service = EnhancedHuggingFaceService()

# ✅ Sentiment Analysis Task
@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def analyze_story_sentiment_task(self, story_id: int) -> dict:
    """Analyze sentiment of a story asynchronously."""
    try:
        story = Story.objects.get(id=story_id)
        result = asyncio.run(hf_service.analyze_sentiment_advanced(story.content))

        story.sentiment_score = result.get("confidence")
        story.sentiment_label = result.get("sentiment") ##### type: ignore
        story.sentiment_data = result ##### type: ignore
        story.save(update_fields=["sentiment_score", "sentiment_label", "sentiment_data"])

        return {"status": "success", "story_id": story_id, "result": result}
    except Story.DoesNotExist:
        logger.error(f"Story with ID {story_id} not found")
        return {"status": "error", "message": "Story not found"}
    except Exception as exc:
        logger.error(f"Sentiment analysis failed: {str(exc)}")
        raise self.retry(exc=exc)

# ✅ Educational Content Task (Flashcards/Quiz)
@shared_task(bind=True, max_retries=3, default_retry_delay=15)
def generate_educational_content_task(self, topic: str, content_type: str, user_id: int, difficulty="medium") -> dict:
    """Generate educational content (flashcards or quiz)."""
    try:
        result = asyncio.run(hf_service.generate_educational_content(topic, content_type, difficulty))

        if content_type == "quiz":
            quiz = Quiz.objects.create(
                title=f"{topic.title()} Quiz",
                topic=topic,
                description=f"Auto-generated quiz on {topic}",
                created_by_id=user_id
            )
            for q in result.get("questions", []):
                Question.objects.create(
                    quiz=quiz,
                    text=q.get("question"),
                    options=q.get("options"),
                    correct_answer=q.get("options")[q["correct"]] if "correct" in q else q.get("correct_answer")
                )
            return {"status": "success", "quiz_id": quiz.id, "count": len(result.get("questions", []))} ##### type: ignore

        elif content_type == "flashcards":
            for card in result.get("flashcards", []):
                Flashcard.objects.create(
                    user_id=user_id,
                    question=card.get("question"),
                    answer=card.get("answer"),
                    category=topic,
                    difficulty=2
                )
            return {"status": "success", "flashcards_created": len(result.get("flashcards", []))}

        return {"status": "error", "message": "Unsupported content type"}

    except Exception as exc:
        logger.error(f"Educational content generation failed: {str(exc)}")
        raise self.retry(exc=exc)

# ✅ Question Answering Task
@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def answer_question_task(self, user_id: int, question: str, context: str = None) -> dict: ##### type: ignore
    """Answer student question asynchronously."""
    try:
        result = asyncio.run(hf_service.answer_educational_question(question, context))

        qa = QAHistory.objects.create(
            user_id=user_id,
            question=question,
            answer=result.get("answer"),
            confidence_score=result.get("confidence", 0.0),
            created_at=timezone.now()
        )

        return {"status": "success", "qa_id": qa.id, "result": result} ##### type: ignore
    except Exception as exc:
        logger.error(f"QA task failed: {str(exc)}")
        raise self.retry(exc=exc)
