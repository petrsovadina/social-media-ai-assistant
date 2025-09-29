"""
Pydantic schémata pro validaci vstupních a výstupních dat
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class SocialPlatform(str, Enum):
    """Podporované sociální platformy."""
    LINKEDIN = "linkedin"
    TWITTER = "twitter"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    PINTEREST = "pinterest"

class ToneType(str, Enum):
    """Typy tónu komunikace."""
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    FRIENDLY = "friendly"
    FORMAL = "formal"
    HUMOROUS = "humorous"
    INSPIRATIONAL = "inspirational"

class PostGenerationRequest(BaseModel):
    """Request model pro generování příspěvku."""
    topic: str = Field(..., description="Téma příspěvku", min_length=3, max_length=200)
    platform: SocialPlatform = Field(..., description="Cílová sociální platforma")
    tone: ToneType = Field(default=ToneType.PROFESSIONAL, description="Tón komunikace")
    keywords: Optional[List[str]] = Field(default=[], description="Klíčová slova k zahrnutí")
    max_length: Optional[int] = Field(default=280, description="Maximální délka příspěvku", ge=50, le=2000)
    include_hashtags: bool = Field(default=True, description="Zda zahrnout hashtags")
    include_emoji: bool = Field(default=True, description="Zda zahrnout emoji")

class PostGenerationResponse(BaseModel):
    """Response model pro generování příspěvku."""
    success: bool
    post_text: str
    hashtags: List[str]
    emoji: List[str]
    platform: SocialPlatform
    estimated_engagement: str
    word_count: Optional[int] = None
    character_count: Optional[int] = None

class PostScheduleRequest(BaseModel):
    """Request model pro plánování příspěvku."""
    post_text: str = Field(..., description="Text příspěvku", min_length=10)
    platform: SocialPlatform = Field(..., description="Cílová sociální platforma")
    scheduled_time: datetime = Field(..., description="Čas publikace")
    hashtags: Optional[List[str]] = Field(default=[], description="Hashtags")
    user_id: str = Field(default="default", description="ID uživatele")

class PostScheduleResponse(BaseModel):
    """Response model pro plánování příspěvku."""
    success: bool
    post_id: int
    message: str
    scheduled_time: datetime

class ContentOptimizationRequest(BaseModel):
    """Request model pro optimalizaci obsahu."""
    content: str = Field(..., description="Původní obsah k optimalizaci", min_length=10)
    platform: SocialPlatform = Field(..., description="Cílová sociální platforma")
    optimization_goals: Optional[List[str]] = Field(default=["engagement", "reach", "clarity"], description="Cíle optimalizace")

class ContentOptimizationResponse(BaseModel):
    """Response model pro optimalizaci obsahu."""
    success: bool
    optimized_text: str
    improvements: List[str]
    hashtags: List[str]
    engagement_score: str
    recommendations: List[str]

class UserPreferencesRequest(BaseModel):
    """Request model pro uživatelské preference."""
    user_id: str = Field(..., description="ID uživatele")
    default_tone: ToneType = Field(default=ToneType.PROFESSIONAL, description="Výchozí tón")
    preferred_hashtags: Optional[List[str]] = Field(default=[], description="Preferované hashtags")
    target_audience: Optional[str] = Field(default="", description="Cílové publikum")
    default_platforms: Optional[List[SocialPlatform]] = Field(default=[], description="Výchozí platformy")

class UserPreferencesResponse(BaseModel):
    """Response model pro uživatelské preference."""
    success: bool
    message: str
    preferences: dict

class PostStatus(str, Enum):
    """Stavy příspěvku."""
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ScheduledPost(BaseModel):
    """Model pro naplánovaný příspěvek."""
    id: int
    text: str
    platform: SocialPlatform
    scheduled_time: datetime
    status: PostStatus
    hashtags: List[str]
    created_at: datetime
    user_id: str

class ContentAnalysisRequest(BaseModel):
    """Request model pro analýzu obsahu."""
    content: str = Field(..., description="Obsah k analýze", min_length=10)
    platform: Optional[SocialPlatform] = Field(default=None, description="Platforma pro analýzu")

class SentimentAnalysisResponse(BaseModel):
    """Response model pro analýzu sentimentu."""
    success: bool
    sentiment: str
    confidence: str
    emotions: List[str]
    tone_analysis: str
    recommendations: List[str]

class EngagementPredictionResponse(BaseModel):
    """Response model pro predikci engagement."""
    success: bool
    engagement_score: float
    predicted_likes: int
    predicted_comments: int
    predicted_shares: int
    predicted_reach: int
    optimal_posting_time: str
    improvement_suggestions: List[str]

class PlatformComparisonResponse(BaseModel):
    """Response model pro porovnání platforem."""
    success: bool
    best_platform: str
    platform_rankings: List[tuple]
    recommendations: Dict[str, List[str]]

class TrendingTopicsRequest(BaseModel):
    """Request model pro získání trendů."""
    platform: SocialPlatform = Field(..., description="Platforma pro trendy")
    industry: str = Field(default="general", description="Odvětví")

class TrendingTopicsResponse(BaseModel):
    """Response model pro trendy."""
    success: bool
    platform: str
    industry: str
    topics: List[str]

class UserHistoryAnalysisRequest(BaseModel):
    """Request model pro analýzu historie uživatele."""
    user_id: str = Field(..., description="ID uživatele")
    days: int = Field(default=30, description="Počet dní k analýze", ge=1, le=365)

class UserHistoryAnalysisResponse(BaseModel):
    """Response model pro analýzu historie."""
    success: bool
    total_posts: int
    posting_frequency: float
    platform_distribution: Dict[str, Any]
    most_active_platform: str
    recommendations: List[str]
    analysis_period: str

class ABTestCreateRequest(BaseModel):
    """Request model pro vytvoření A/B testu."""
    user_id: str = Field(..., description="ID uživatele")
    test_name: str = Field(..., description="Název testu", min_length=3, max_length=100)
    platform: SocialPlatform = Field(..., description="Platforma pro test")
    original_content: str = Field(..., description="Původní obsah", min_length=10)
    test_type: str = Field(default="optimization", description="Typ testu")

class ABTestCreateResponse(BaseModel):
    """Response model pro vytvoření A/B testu."""
    success: bool
    test_id: str
    test_name: str
    platform: str
    variant_a: str
    variant_b: str
    status: str
    created_at: str

class ABTestListResponse(BaseModel):
    """Response model pro seznam A/B testů."""
    success: bool
    tests: List[Dict[str, Any]]

class ABTestDetailsResponse(BaseModel):
    """Response model pro detaily A/B testu."""
    success: bool
    test_id: str
    test_name: str
    platform: str
    status: str
    variant_a: Dict[str, Any]
    variant_b: Dict[str, Any]
    winner: Optional[str]
    total_engagement: float
    total_reach: int
    recommendations: List[str]

class ABTestUpdateMetricsRequest(BaseModel):
    """Request model pro aktualizaci metrik A/B testu."""
    test_id: str = Field(..., description="ID testu")
    variant: str = Field(..., description="Varianta (a nebo b)")
    engagement: float = Field(..., description="Engagement metriky", ge=0)
    reach: int = Field(..., description="Dosah", ge=0)

class ABTestInsightsResponse(BaseModel):
    """Response model pro poznatky z A/B testů."""
    success: bool
    total_tests: int
    variant_a_wins: int
    variant_b_wins: int
    ties: int
    success_rate: float
    platform_performance: Dict[str, Any]
    insights: List[str]
    recommendations: List[str]

class AgentStatus(BaseModel):
    """Status AI agenta."""
    is_ready: bool
    llm_model: str
    available_tools: List[str]
    last_activity: Optional[datetime] = None

