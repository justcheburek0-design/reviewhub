"""Sentiment analysis service."""
from typing import Dict, Any, Optional, List
from app.models.review import Review, SentimentLabel
from app.core.config import settings
from loguru import logger


class SentimentService:
    """AI-powered sentiment analysis for reviews."""

    def __init__(self):
        self.use_openai = bool(settings.OPENAI_API_KEY)

    async def analyze(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of review text."""
        if self.use_openai:
            return await self._analyze_with_openai(text)
        return self._analyze_local(text)

    async def _analyze_with_openai(self, text: str) -> Dict[str, Any]:
        """Use OpenAI API for sentiment analysis."""
        try:
            import openai
            client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            response = await client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": (
                        "You are a sentiment analysis expert. Analyze the review and return JSON "
                        "with keys: sentiment (very_positive/positive/neutral/negative/very_negative), "
                        "score (-1.0 to 1.0), confidence (0.0 to 1.0), keywords (array of strings), "
                        "summary (one sentence). Return ONLY valid JSON."
                    )},
                    {"role": "user", "content": text},
                ],
                temperature=0.1,
                max_tokens=256,
            )
            import json
            content = response.choices[0].message.content
            result = json.loads(content)
            return {
                "sentiment": result.get("sentiment", "neutral"),
                "score": max(-1.0, min(1.0, float(result.get("score", 0)))),
                "confidence": max(0.0, min(1.0, float(result.get("confidence", 0.5)))),
                "keywords": result.get("keywords", []),
                "summary": result.get("summary", ""),
            }
        except Exception as e:
            logger.error(f"OpenAI sentiment analysis failed: {e}")
            return self._analyze_local(text)

    def _analyze_local(self, text: str) -> Dict[str, Any]:
        """Fallback local sentiment analysis using keyword matching."""
        text_lower = text.lower()
        positive_words = ["great", "excellent", "amazing", "love", "fantastic", "wonderful",
                          "awesome", "perfect", "best", "happy", "satisfied", "recommend",
                          "good", "nice", "helpful", "professional", "fast", "quality"]
        negative_words = ["terrible", "awful", "horrible", "hate", "worst", "bad", "poor",
                          "disappointing", "slow", "rude", "unprofessional", "broken",
                          "waste", "useless", "angry", "frustrated", "never", "avoid"]

        pos_count = sum(1 for w in positive_words if w in text_lower)
        neg_count = sum(1 for w in negative_words if w in text_lower)

        total = pos_count + neg_count
        if total == 0:
            return {"sentiment": "neutral", "score": 0.0, "confidence": 0.3,
                    "keywords": [], "summary": "Neutral sentiment"}

        score = (pos_count - neg_count) / total
        if score > 0.5:
            sentiment = "very_positive"
        elif score > 0:
            sentiment = "positive"
        elif score < -0.5:
            sentiment = "very_negative"
        elif score < 0:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        keywords = [w for w in positive_words + negative_words if w in text_lower][:5]

        return {
            "sentiment": sentiment,
            "score": round(score, 2),
            "confidence": min(total / 10, 1.0),
            "keywords": keywords,
            "summary": f"{sentiment.replace('_', ' ').title()} sentiment detected",
        }

    async def analyze_review(self, review_id: int, text: str) -> Dict[str, Any]:
        """Analyze and cache sentiment for a review."""
        result = await self.analyze(text)
        result["review_id"] = review_id
        result["analyzed_at"] = __import__("datetime").datetime.utcnow().isoformat()
        return result

    async def batch_analyze(self, reviews: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze sentiment for multiple reviews."""
        results = []
        for review in reviews:
            result = await self.analyze(review.get("content", ""))
            result["review_id"] = review.get("id")
            results.append(result)
        return results
