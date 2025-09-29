"""
AI Osobní Asistent pro Sociální Sítě
FastAPI aplikace s LangChain agentem
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
from dotenv import load_dotenv

from models import Base, engine
from schemas import (
    PostGenerationRequest, 
    PostGenerationResponse,
    PostScheduleRequest,
    PostScheduleResponse,
    ContentOptimizationRequest,
    ContentOptimizationResponse,
    ContentAnalysisRequest,
    SentimentAnalysisResponse,
    EngagementPredictionResponse,
    PlatformComparisonResponse,
    TrendingTopicsRequest,
    TrendingTopicsResponse,
    UserHistoryAnalysisRequest,
    UserHistoryAnalysisResponse,
    ABTestCreateRequest,
    ABTestCreateResponse,
    ABTestListResponse,
    ABTestDetailsResponse,
    ABTestUpdateMetricsRequest,
    ABTestInsightsResponse,
    UserPreferencesRequest,
    UserPreferencesResponse
)
from database import get_db
from agent import SocialMediaAgent

# Načtení proměnných prostředí
load_dotenv()

# Vytvoření FastAPI aplikace
app = FastAPI(
    title="AI Osobní Asistent pro Sociální Sítě",
    description="FastAPI aplikace s LangChain agentem pro generování a plánování obsahu na sociálních sítích",
    version="1.0.0"
)

# CORS middleware pro povolení cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # V produkci by mělo být omezeno na konkrétní domény
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Vytvoření databázových tabulek
Base.metadata.create_all(bind=engine)

# Inicializace AI agenta
agent = SocialMediaAgent()

@app.get("/")
async def root():
    """Základní endpoint pro ověření funkčnosti API."""
    return {
        "message": "AI Osobní Asistent pro Sociální Sítě je spuštěn!",
        "version": "1.0.0",
        "endpoints": [
            "/docs - Swagger dokumentace",
            "/generate_post - Generování příspěvku",
            "/optimize_content - Optimalizace obsahu",
            "/analyze_sentiment - Analýza sentimentu",
            "/predict_engagement - Predikce engagement",
            "/compare_platforms - Porovnání platforem",
            "/trending_topics - Aktuální trendy",
            "/analyze_history - Analýza historie",
            "/ab_tests - A/B testování",
            "/schedule_post - Plánování příspěvku",
            "/posts - Správa příspěvků",
            "/preferences - Uživatelské preference"
        ]
    }

@app.post("/generate_post", response_model=PostGenerationResponse)
async def generate_post(request: PostGenerationRequest):
    """
    Generuje příspěvek pro sociální sítě na základě zadaných parametrů.
    """
    try:
        # Volání AI agenta pro generování příspěvku
        generated_post = await agent.generate_post(
            topic=request.topic,
            platform=request.platform,
            tone=request.tone,
            keywords=request.keywords,
            max_length=request.max_length
        )
        
        return PostGenerationResponse(
            success=True,
            post_text=generated_post["text"],
            hashtags=generated_post["hashtags"],
            emoji=generated_post["emoji"],
            platform=request.platform,
            estimated_engagement=generated_post.get("estimated_engagement", "Střední")
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při generování příspěvku: {str(e)}")

@app.post("/optimize_content", response_model=ContentOptimizationResponse)
async def optimize_content(request: ContentOptimizationRequest):
    """
    Optimalizuje existující obsah pro lepší engagement a dosah.
    """
    try:
        # Volání AI agenta pro optimalizaci obsahu
        optimization_result = await agent.optimize_content(
            content=request.content,
            platform=request.platform,
            optimization_goals=request.optimization_goals
        )
        
        return ContentOptimizationResponse(
            success=True,
            optimized_text=optimization_result["optimized_text"],
            improvements=optimization_result["improvements"],
            hashtags=optimization_result["hashtags"],
            engagement_score=optimization_result["engagement_score"],
            recommendations=optimization_result["recommendations"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při optimalizaci obsahu: {str(e)}")

@app.post("/schedule_post", response_model=PostScheduleResponse)
async def schedule_post(request: PostScheduleRequest, db = Depends(get_db)):
    """
    Naplánuje příspěvek pro pozdější publikaci.
    """
    try:
        # Uložení příspěvku do databáze
        scheduled_post = await agent.schedule_post(
            db=db,
            post_text=request.post_text,
            platform=request.platform,
            scheduled_time=request.scheduled_time,
            hashtags=request.hashtags,
            user_id=request.user_id
        )
        
        return PostScheduleResponse(
            success=True,
            post_id=scheduled_post.id,
            message="Příspěvek byl úspěšně naplánován",
            scheduled_time=scheduled_post.scheduled_time
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při plánování příspěvku: {str(e)}")

@app.get("/posts")
async def get_posts(user_id: str = "default", db = Depends(get_db)):
    """
    Vrací seznam všech naplánovaných příspěvků pro daného uživatele.
    """
    try:
        posts = await agent.get_scheduled_posts(db=db, user_id=user_id)
        return {
            "success": True,
            "posts": [
                {
                    "id": post.id,
                    "text": post.text,
                    "platform": post.platform,
                    "scheduled_time": post.scheduled_time,
                    "status": post.status,
                    "hashtags": post.hashtags
                }
                for post in posts
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při načítání příspěvků: {str(e)}")

@app.delete("/posts/{post_id}")
async def delete_post(post_id: int, db = Depends(get_db)):
    """
    Smaže naplánovaný příspěvek.
    """
    try:
        success = await agent.delete_scheduled_post(db=db, post_id=post_id)
        if success:
            return {"success": True, "message": "Příspěvek byl úspěšně smazán"}
        else:
            raise HTTPException(status_code=404, detail="Příspěvek nebyl nalezen")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při mazání příspěvku: {str(e)}")

@app.post("/preferences", response_model=UserPreferencesResponse)
async def update_preferences(request: UserPreferencesRequest, db = Depends(get_db)):
    """
    Aktualizuje uživatelské preference.
    """
    try:
        preferences = await agent.update_user_preferences(
            db=db,
            user_id=request.user_id,
            default_tone=request.default_tone,
            preferred_hashtags=request.preferred_hashtags,
            target_audience=request.target_audience
        )
        
        return UserPreferencesResponse(
            success=True,
            message="Preference byly úspěšně aktualizovány",
            preferences=preferences
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při aktualizaci preferencí: {str(e)}")

@app.post("/analyze_sentiment", response_model=SentimentAnalysisResponse)
async def analyze_sentiment(request: ContentAnalysisRequest):
    """
    Analyzuje sentiment obsahu.
    """
    try:
        result = await agent.analyze_content_sentiment(request.content)
        
        return SentimentAnalysisResponse(
            success=True,
            sentiment=result["sentiment"],
            confidence=result["confidence"],
            emotions=result["emotions"],
            tone_analysis=result["tone_analysis"],
            recommendations=result["recommendations"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při analýze sentimentu: {str(e)}")

@app.post("/predict_engagement", response_model=EngagementPredictionResponse)
async def predict_engagement(request: ContentAnalysisRequest):
    """
    Predikuje engagement pro daný obsah.
    """
    try:
        if not request.platform:
            raise HTTPException(status_code=400, detail="Platforma je povinná pro predikci engagement")
        
        result = await agent.predict_content_engagement(request.content, request.platform)
        
        return EngagementPredictionResponse(
            success=True,
            engagement_score=result["engagement_score"],
            predicted_likes=result["predicted_likes"],
            predicted_comments=result["predicted_comments"],
            predicted_shares=result["predicted_shares"],
            predicted_reach=result["predicted_reach"],
            optimal_posting_time=result["optimal_posting_time"],
            improvement_suggestions=result["improvement_suggestions"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při predikci engagement: {str(e)}")

@app.post("/compare_platforms", response_model=PlatformComparisonResponse)
async def compare_platforms(request: ContentAnalysisRequest):
    """
    Porovná výkon obsahu napříč platformami.
    """
    try:
        result = await agent.compare_platform_performance(request.content)
        
        return PlatformComparisonResponse(
            success=True,
            best_platform=result["best_platform"],
            platform_rankings=result["platform_rankings"],
            recommendations=result["recommendations"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při porovnání platforem: {str(e)}")

@app.post("/trending_topics", response_model=TrendingTopicsResponse)
async def get_trending_topics(request: TrendingTopicsRequest):
    """
    Získá aktuální trendy pro danou platformu.
    """
    try:
        topics = await agent.get_trending_topics(request.platform, request.industry)
        
        return TrendingTopicsResponse(
            success=True,
            platform=request.platform.value,
            industry=request.industry,
            topics=topics
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při získávání trendů: {str(e)}")

@app.post("/analyze_history", response_model=UserHistoryAnalysisResponse)
async def analyze_user_history(request: UserHistoryAnalysisRequest, db = Depends(get_db)):
    """
    Analyzuje historii příspěvků uživatele.
    """
    try:
        result = await agent.analyze_user_history(db, request.user_id, request.days)
        
        return UserHistoryAnalysisResponse(
            success=True,
            total_posts=result.get("total_posts", 0),
            posting_frequency=result.get("posting_frequency", 0.0),
            platform_distribution=result.get("platform_distribution", {}),
            most_active_platform=result.get("most_active_platform", ""),
            recommendations=result.get("recommendations", []),
            analysis_period=result.get("analysis_period", f"{request.days} dní")
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při analýze historie: {str(e)}")

@app.post("/ab_tests", response_model=ABTestCreateResponse)
async def create_ab_test(request: ABTestCreateRequest, db = Depends(get_db)):
    """
    Vytvoří nový A/B test pro obsah.
    """
    try:
        result = await agent.create_ab_test(
            db=db,
            user_id=request.user_id,
            test_name=request.test_name,
            platform=request.platform,
            original_content=request.original_content,
            test_type=request.test_type
        )
        
        return ABTestCreateResponse(
            success=True,
            test_id=result["test_id"],
            test_name=result["test_name"],
            platform=result["platform"],
            variant_a=result["variant_a"],
            variant_b=result["variant_b"],
            status=result["status"],
            created_at=result["created_at"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při vytváření A/B testu: {str(e)}")

@app.get("/ab_tests/{user_id}", response_model=ABTestListResponse)
async def get_ab_tests(user_id: str, status: str = None, db = Depends(get_db)):
    """
    Získá seznam A/B testů uživatele.
    """
    try:
        tests = await agent.get_ab_tests(db, user_id, status)
        
        return ABTestListResponse(
            success=True,
            tests=tests
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při načítání A/B testů: {str(e)}")

@app.get("/ab_tests/details/{test_id}", response_model=ABTestDetailsResponse)
async def get_ab_test_details(test_id: str, db = Depends(get_db)):
    """
    Získá detaily konkrétního A/B testu.
    """
    try:
        result = await agent.get_ab_test_details(db, test_id)
        
        return ABTestDetailsResponse(
            success=True,
            test_id=result["test_id"],
            test_name=result["test_name"],
            platform=result["platform"],
            status=result["status"],
            variant_a=result["variant_a"],
            variant_b=result["variant_b"],
            winner=result["winner"],
            total_engagement=result["total_engagement"],
            total_reach=result["total_reach"],
            recommendations=result["recommendations"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při načítání detailů A/B testu: {str(e)}")

@app.put("/ab_tests/metrics")
async def update_ab_test_metrics(request: ABTestUpdateMetricsRequest, db = Depends(get_db)):
    """
    Aktualizuje metriky A/B testu.
    """
    try:
        result = await agent.update_ab_test_metrics(
            db=db,
            test_id=request.test_id,
            variant=request.variant,
            engagement=request.engagement,
            reach=request.reach
        )
        
        return {"success": True, "message": result["message"]}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při aktualizaci metrik: {str(e)}")

@app.post("/ab_tests/complete/{test_id}")
async def complete_ab_test(test_id: str, db = Depends(get_db)):
    """
    Dokončí A/B test a určí vítěze.
    """
    try:
        result = await agent.complete_ab_test(db, test_id)
        
        return {
            "success": True,
            "winner": result["winner"],
            "winning_performance": result["winning_performance"],
            "recommendations": result["recommendations"]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při dokončování A/B testu: {str(e)}")

@app.get("/ab_tests/insights/{user_id}", response_model=ABTestInsightsResponse)
async def get_ab_test_insights(user_id: str, db = Depends(get_db)):
    """
    Získá poznatky z A/B testů uživatele.
    """
    try:
        result = await agent.get_ab_test_insights(db, user_id)
        
        return ABTestInsightsResponse(
            success=True,
            total_tests=result.get("total_tests", 0),
            variant_a_wins=result.get("variant_a_wins", 0),
            variant_b_wins=result.get("variant_b_wins", 0),
            ties=result.get("ties", 0),
            success_rate=result.get("success_rate", 0.0),
            platform_performance=result.get("platform_performance", {}),
            insights=result.get("insights", []),
            recommendations=result.get("recommendations", [])
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chyba při analýze poznatků: {str(e)}")

@app.get("/health")
async def health_check():
    """
    Health check endpoint pro monitoring.
    """
    return {
        "status": "healthy",
        "agent_status": agent.get_status(),
        "database": "connected"
    }

if __name__ == "__main__":
    # Spuštění aplikace
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if os.getenv("DEBUG", "False").lower() == "true" else False
    )

