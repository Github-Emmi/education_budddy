import requests
from django.conf import settings
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import json
import asyncio
import aiohttp
from celery import shared_task
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from django.core.cache import cache

logger = logging.getLogger(__name__)

class EnhancedHuggingFaceService:
    def __init__(self):
        self.api_key = settings.HUGGING_FACE_API_KEY
        self.headers = {"Authorization": f"Bearer {self.api_key}"}
        self.base_url = "https://api-inference.huggingface.co/models"
        
        # Model endpoints
        self.models = {
            'sentiment': 'cardiffnlp/twitter-roberta-base-sentiment-latest',
            'qa': 'deepset/roberta-base-squad2',
            'text_generation': 'microsoft/DialoGPT-medium',
            'summarization': 'facebook/bart-large-cnn',
            'educational_qa': 'microsoft/DialoGPT-medium',
            'nigerian_context': 'microsoft/DialoGPT-medium'
        }
    
    async def analyze_sentiment_advanced(self, text: str) -> Dict:
        """Advanced sentiment analysis with emotion detection"""
        cache_key = f"sentiment_{hash(text)}"
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
            
        try:
            # Primary sentiment analysis
            sentiment_url = f"{self.base_url}/{self.models['sentiment']}"
            sentiment_payload = {"inputs": text}
            
            async with aiohttp.ClientSession() as session:
                async with session.post(sentiment_url, headers=self.headers, json=sentiment_payload) as response:
                    if response.status == 200:
                        sentiment_data = await response.json()
                        
                        # Parse sentiment results
                        if sentiment_data and isinstance(sentiment_data[0], list):
                            results = sentiment_data[0]
                            best_result = max(results, key=lambda x: x['score'])
                            
                            # Emotion analysis
                            emotions = self._analyze_emotions(text)
                            
                            result = {
                                'sentiment': best_result['label'].lower(),
                                'confidence': best_result['score'],
                                'emotions': emotions,
                                'summary': self._generate_sentiment_summary(best_result['label'], emotions),
                                'timestamp': datetime.now().isoformat()
                            }
                            
                            # Cache result for 1 hour
                            cache.set(cache_key, result, 3600)
                            return result
                            
        except Exception as e:
            logger.error(f"Sentiment analysis error: {str(e)}")
            
        return {
            'sentiment': 'neutral',
            'confidence': 0.5,
            'emotions': {'neutral': 0.5},
            'summary': 'Unable to analyze sentiment at this time.',
            'timestamp': datetime.now().isoformat()
        }
    
    def _analyze_emotions(self, text: str) -> Dict[str, float]:
        """Analyze emotions in text"""
        emotion_keywords = {
            'joy': ['happy', 'excited', 'wonderful', 'amazing', 'great', 'excellent', 'love'],
            'sadness': ['sad', 'disappointed', 'upset', 'depressed', 'down', 'unhappy'],
            'anger': ['angry', 'frustrated', 'annoyed', 'mad', 'furious', 'hate'],
            'fear': ['scared', 'afraid', 'worried', 'anxious', 'nervous', 'concerned'],
            'surprise': ['surprised', 'shocked', 'amazed', 'unexpected', 'wow'],
            'trust': ['trust', 'confident', 'sure', 'believe', 'faith'],
            'anticipation': ['excited', 'looking forward', 'eager', 'hopeful', 'anticipate']
        }
        
        text_lower = text.lower()
        emotions = {}
        
        for emotion, keywords in emotion_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower) / len(keywords)
            if score > 0:
                emotions[emotion] = min(score, 1.0)
                
        return emotions or {'neutral': 0.8}
    
    def _generate_sentiment_summary(self, sentiment: str, emotions: Dict[str, float]) -> str:
        """Generate human-readable sentiment summary"""
        dominant_emotion = max(emotions.items(), key=lambda x: x[1])[0] if emotions else 'neutral'
        
        summaries = {
            'LABEL_2': f"Your story expresses positive sentiment with traces of {dominant_emotion}. This suggests a constructive outlook on your educational journey.",
            'LABEL_1': f"Your story shows neutral sentiment with underlying {dominant_emotion}. This indicates a balanced perspective on your experiences.",
            'LABEL_0': f"Your story contains challenging emotions including {dominant_emotion}. This reflects honest engagement with difficult experiences."
        }
        
        return summaries.get(sentiment, "Your story shows a complex emotional landscape that reflects real educational experiences.")
    
    async def generate_educational_content(self, topic: str, content_type: str, difficulty: str = 'medium') -> Dict:
        """Generate educational content (flashcards, quizzes, explanations)"""
        cache_key = f"educational_{content_type}_{topic}_{difficulty}"
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
        
        try:
            if content_type == 'flashcards':
                result = await self._generate_flashcards(topic, difficulty)
            elif content_type == 'quiz':
                result = await self._generate_quiz_questions(topic, difficulty)
            elif content_type == 'explanation':
                result = await self._generate_explanation(topic, difficulty) # type: ignore
            else:
                raise ValueError(f"Unsupported content type: {content_type}")
            
            # Cache for 6 hours
            cache.set(cache_key, result, 21600)
            return result
            
        except Exception as e:
            logger.error(f"Content generation error: {str(e)}")
            return self._get_fallback_content(topic, content_type)
    
    async def _generate_flashcards(self, topic: str, difficulty: str) -> Dict:
        """Generate flashcards for a topic"""
        nigerian_context = self._get_nigerian_educational_context(topic)
        
        prompt = f"""Create 5 educational flashcards about {topic} for Nigerian students at {difficulty} level.
        Context: {nigerian_context}
        
        Format each flashcard as:
        Q: [Question]
        A: [Answer]
        
        Focus on practical knowledge relevant to Nigerian curriculum and WAEC/NECO examinations."""
        
        try:
            generated_text = await self._call_text_generation(prompt)
            flashcards = self._parse_flashcards(generated_text)
            
            return {
                'flashcards': flashcards,
                'topic': topic,
                'difficulty': difficulty,
                'count': len(flashcards),
                'generated_at': datetime.now().isoformat()
            }
        except Exception as e:
            return self._get_fallback_flashcards(topic)
    
    async def _generate_quiz_questions(self, topic: str, difficulty: str) -> Dict:
        """Generate quiz questions for a topic"""
        nigerian_context = self._get_nigerian_educational_context(topic)
        
        prompt = f"""Generate 5 multiple choice questions about {topic} for Nigerian students at {difficulty} level.
        Context: {nigerian_context}
        
        Format:
        Q: [Question]
        A) [Option A]
        B) [Option B] 
        C) [Option C]
        D) [Option D]
        Correct: [Letter]
        
        Ensure questions align with Nigerian curriculum standards."""
        
        try:
            generated_text = await self._call_text_generation(prompt)
            questions = self._parse_quiz_questions(generated_text)
            
            return {
                'questions': questions,
                'topic': topic,
                'difficulty': difficulty,
                'count': len(questions),
                'generated_at': datetime.now().isoformat()
            }
        except Exception as e:
            return self._get_fallback_quiz(topic)
    
    async def answer_educational_question(self, question: str, context: str = None) -> Dict: # type: ignore
        """Answer educational questions with Nigerian context"""
        if not context:
            context = self._get_default_educational_context()
        
        # Add Nigerian educational context
        enhanced_context = f"{context}\n\nNigerian Educational Context: {self._get_nigerian_educational_context('')}"
        
        try:
            qa_url = f"{self.base_url}/{self.models['qa']}"
            payload = {
                "inputs": {
                    "question": question,
                    "context": enhanced_context
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(qa_url, headers=self.headers, json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        
                        # Enhance answer with Nigerian context if relevant
                        enhanced_answer = self._enhance_answer_with_context(
                            question, result.get('answer', ''), result.get('score', 0)
                        )
                        
                        return {
                            'answer': enhanced_answer['answer'],
                            'confidence': result.get('score', 0),
                            'sources': enhanced_answer.get('sources', []),
                            'related_topics': self._get_related_topics(question),
                            'timestamp': datetime.now().isoformat()
                        }
                        
        except Exception as e:
            logger.error(f"QA error: {str(e)}")
        
        return {
            'answer': 'I apologize, but I cannot provide a detailed answer right now. Please try rephrasing your question or contact your teacher for assistance.',
            'confidence': 0.0,
            'sources': [],
            'related_topics': [],
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_nigerian_educational_context(self, topic: str) -> str:
        """Get Nigerian-specific educational context"""
        base_context = """
        The Nigerian education system follows a 6-3-3-4 structure with primary, junior secondary, 
        senior secondary, and tertiary levels. Major examination bodies include WAEC, NECO, and JAMB.
        """
        
        topic_contexts = {
            'mathematics': 'Mathematics curriculum covers algebra, geometry, statistics, and calculus, aligned with WAEC and NECO syllabi.',
            'english': 'English Language focuses on comprehension, essay writing, grammar, and literature as required for WAEC.',
            'science': 'Sciences include Biology, Chemistry, and Physics with practical components for SSCE examinations.',
            'history': 'Nigerian History covers pre-colonial, colonial, and post-independence periods including major figures and events.',
            'government': 'Government studies cover Nigerian political system, democracy, federalism, and civic responsibilities.',
            'economics': 'Economics covers basic principles, Nigerian economic system, and development challenges.',
            'geography': 'Geography includes physical and human geography with focus on Nigerian and African contexts.'
        }
        
        topic_lower = topic.lower()
        for key, context in topic_contexts.items():
            if key in topic_lower:
                return f"{base_context}\n{context}"
        
        return base_context
    
    def _get_default_educational_context(self) -> str:
        """Default educational context for Q&A"""
        return """
        Nigerian Education System Overview:
        - Structure: 6-3-3-4 (Primary-Junior Secondary-Senior Secondary-Tertiary)
        - Major Exams: WAEC SSCE, NECO SSCE, JAMB UTME
        - Languages: English (official), plus local languages
        - Curriculum: National curriculum with state adaptations
        - Challenges: Funding, infrastructure, teacher shortage
        - Recent reforms: Focus on technical education and skill development
        """
    
    def _enhance_answer_with_context(self, question: str, answer: str, confidence: float) -> Dict:
        """Enhance answers with Nigerian educational context"""
        enhanced_answer = answer
        sources = []
        
        # Add context-specific enhancements
        if any(term in question.lower() for term in ['waec', 'neco', 'jamb', 'ssce']):
            enhanced_answer += "\n\nFor Nigerian examinations (WAEC/NECO), focus on past questions and official syllabi."
            sources.append("WAEC/NECO Official Syllabus")
        
        if 'university' in question.lower() or 'admission' in question.lower():
            enhanced_answer += "\n\nFor Nigerian university admission, check JAMB requirements and cut-off marks."
            sources.append("JAMB Official Guidelines")
        
        if confidence < 0.3:
            enhanced_answer = f"Based on Nigerian curriculum: {enhanced_answer}\n\nPlease consult your textbook or teacher for complete information."
        
        return {
            'answer': enhanced_answer,
            'sources': sources
        }
    
    def _get_related_topics(self, question: str) -> List[str]:
        """Get related topics for a question"""
        topic_map = {
            'mathematics': ['algebra', 'geometry', 'calculus', 'statistics'],
            'science': ['biology', 'chemistry', 'physics', 'laboratory work'],
            'english': ['grammar', 'literature', 'comprehension', 'essay writing'],
            'history': ['colonialism', 'independence', 'civil war', 'democracy'],
            'government': ['democracy', 'federalism', 'constitution', 'elections']
        }
        
        question_lower = question.lower()
        related = []
        
        for subject, topics in topic_map.items():
            if subject in question_lower:
                related.extend(topics[:3])  # Limit to 3 related topics
                break
        
        return related or ['study skills', 'exam preparation', 'time management']
    
    async def _call_text_generation(self, prompt: str) -> str:
        """Call text generation API"""
        try:
            url = f"{self.base_url}/{self.models['text_generation']}"
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 500,
                    "temperature": 0.7,
                    "do_sample": True
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=self.headers, json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result[0].get('generated_text', '')
        except Exception as e:
            logger.error(f"Text generation error: {str(e)}")
            
        return ""
    
    def _parse_flashcards(self, text: str) -> List[Dict]:
        """Parse generated flashcard text"""
        flashcards = []
        lines = text.split('\n')
        current_card = {}
        
        for line in lines:
            line = line.strip()
            if line.startswith('Q:'):
                if current_card and 'question' in current_card and 'answer' in current_card:
                    flashcards.append(current_card)
                current_card = {'question': line[2:].strip()}
            elif line.startswith('A:') and 'question' in current_card:
                current_card['answer'] = line[2:].strip()
        
        if current_card and 'question' in current_card and 'answer' in current_card:
            flashcards.append(current_card)
        
        return flashcards[:5]  # Limit to 5 cards
    
    def _parse_quiz_questions(self, text: str) -> List[Dict]:
        """Parse generated quiz questions"""
        questions = []
        lines = text.split('\n')
        current_question = {}
        
        for line in lines:
            line = line.strip()
            if line.startswith('Q:'):
                if current_question and self._is_complete_question(current_question):
                    questions.append(current_question)
                current_question = {'question': line[2:].strip(), 'options': []}
            elif line.startswith(('A)', 'B)', 'C)', 'D)')) and 'question' in current_question:
                current_question['options'].append(line)
            elif line.startswith('Correct:') and 'question' in current_question:
                correct_letter = line[8:].strip().upper()
                current_question['correct'] = ord(correct_letter) - ord('A')
        
        if current_question and self._is_complete_question(current_question):
            questions.append(current_question)
        
        return questions[:5]  # Limit to 5 questions
    
    def _is_complete_question(self, question: Dict) -> bool:
        """Check if question has all required fields"""
        return (
            'question' in question and 
            'options' in question and 
            len(question['options']) == 4 and
            'correct' in question and
            0 <= question['correct'] < 4
        )
    
    def _get_fallback_content(self, topic: str, content_type: str) -> Dict:
        """Provide fallback content when AI generation fails"""
        if content_type == 'flashcards':
            return self._get_fallback_flashcards(topic)
        elif content_type == 'quiz':
            return self._get_fallback_quiz(topic)
        else:
            return {'error': 'Content generation temporarily unavailable'}
    
    def _get_fallback_flashcards(self, topic: str) -> Dict:
        """Fallback flashcards when generation fails"""
        return {
            'flashcards': [
                {
                    'question': f'What is a key concept in {topic}?',
                    'answer': f'A fundamental principle that helps understand {topic} better.'
                },
                {
                    'question': f'How is {topic} relevant to Nigerian students?',
                    'answer': f'{topic} is part of the Nigerian curriculum and important for WAEC/NECO exams.'
                }
            ],
            'topic': topic,
            'difficulty': 'medium',
            'count': 2,
            'generated_at': datetime.now().isoformat(),
            'fallback': True
        }
    
    def _get_fallback_quiz(self, topic: str) -> Dict:
        """Fallback quiz when generation fails"""
        return {
            'questions': [
                {
                    'question': f'Which statement about {topic} is most accurate?',
                    'options': [
                        'A) It is not important for students',
                        'B) It is essential for understanding the subject',
                        'C) It only applies to advanced students',
                        'D) It is optional in the curriculum'
                    ],
                    'correct': 1
                }
            ],
            'topic': topic,
            'difficulty': 'medium',
            'count': 1,
            'generated_at': datetime.now().isoformat(),
            'fallback': True
        }