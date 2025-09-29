"""
API Routes pro Social Media AI Assistant
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime

from database import get_db
from agent import SocialMediaAgent
from schemas import (
    PostGenerationRequest, PostGenerationResponse,
    PostScheduleRequest, PostScheduleResponse,
    UserPreferencesRequest, UserPreferencesResponse,
    ScheduledPostResponse
)
from models import Post, User

# Inicializace routeru
router = APIRouter()

# Globální instance agenta
agent = SocialMediaAgent()

@router.get("/")
async def root():
    """Základní endpoint pro kontrolu funkčnosti API."""
    return {
        "message": "Social Media AI Assistant API",
        "version": "1.0.0",
        "status": "running"
    }

@router.get("/agent/status")
async def get_agent_status():
    """Vrací status AI agenta."""
    return agent.get_status()

@router.post("/posts/generate", response_model=PostGenerationResponse)
async def generate_post(request: PostGenerationRequest):
    """Generuje příspěvek pro sociální sítě."""
    try:
        result = await agent.generate_post(
            topic=request.topic,
            platform=request.platform,
            tone=request.tone,
            keywords=request.keywords,
            max_length=request.max_length
        )
        
        return PostGenerationResponse(
            text=result["text"],
            hashtags=result["hashtags"],
            emoji=result["emoji"],
            estimated_engagement=result["estimated_engagement"],
            word_count=result["word_count"],
            character_count=result["character_count"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/posts/schedule", response_model=PostScheduleResponse)
async def schedule_post(request: PostScheduleRequest, db: Session = Depends(get_db)):
    """Naplánuje příspěvek pro pozdější publikaci."""
    try:
        post = await agent.schedule_post(
            db=db,
            post_text=request.text,
            platform=request.platform,
            scheduled_time=request.scheduled_time,
            hashtags=request.hashtags,
            user_id=request.user_id
        )
        
        return PostScheduleResponse(
            id=post.id,
            message="Příspěvek byl úspěšně naplánován",
            scheduled_time=post.scheduled_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/posts/scheduled", response_model=List[ScheduledPostResponse])
async def get_scheduled_posts(user_id: str = "default", db: Session = Depends(get_db)):
    """Vrací seznam naplánovaných příspěvků."""
    try:
        posts = await agent.get_scheduled_posts(db=db, user_id=user_id)
        
        return [
            ScheduledPostResponse(
                id=post.id,
                text=post.text,
                platform=post.platform,
                hashtags=post.hashtags,
                scheduled_time=post.scheduled_time,
                status=post.status,
                created_at=post.created_at
            )
            for post in posts
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/posts/{post_id}")
async def delete_scheduled_post(post_id: int, db: Session = Depends(get_db)):
    """Smaže naplánovaný příspěvek."""
    try:
        success = await agent.delete_scheduled_post(db=db, post_id=post_id)
        
        if success:
            return {"message": "Příspěvek byl úspěšně smazán"}
        else:
            raise HTTPException(status_code=404, detail="Příspěvek nebyl nalezen")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/users/preferences", response_model=UserPreferencesResponse)
async def update_user_preferences(request: UserPreferencesRequest, db: Session = Depends(get_db)):
    """Aktualizuje uživatelské preference."""
    try:
        preferences = await agent.update_user_preferences(
            db=db,
            user_id=request.user_id,
            default_tone=request.default_tone.value if request.default_tone else None,
            preferred_hashtags=request.preferred_hashtags,
            target_audience=request.target_audience,
            default_platforms=[p.value for p in request.default_platforms] if request.default_platforms else None
        )
        
        return UserPreferencesResponse(**preferences)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/users/{user_id}/preferences", response_model=UserPreferencesResponse)
async def get_user_preferences(user_id: str, db: Session = Depends(get_db)):
    """Vrací uživatelské preference."""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="Uživatel nebyl nalezen")
        
        return UserPreferencesResponse(
            user_id=user.id,
            default_tone=user.default_tone,
            preferred_hashtags=user.preferred_hashtags,
            target_audience=user.target_audience,
            default_platforms=user.default_platforms
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/posts/{user_id}")
async def get_post_analytics(user_id: str = "default", db: Session = Depends(get_db)):
    """Vrací analytické údaje o příspěvcích uživatele."""
    try:
        posts = db.query(Post).filter(Post.user_id == user_id).all()
        
        # Základní statistiky
        total_posts = len(posts)
        platforms = {}
        statuses = {}
        
        for post in posts:
            # Počet příspěvků podle platforem
            platforms[post.platform] = platforms.get(post.platform, 0) + 1
            
            # Počet příspěvků podle statusů
            statuses[post.status] = statuses.get(post.status, 0) + 1
        
        return {
            "user_id": user_id,
            "total_posts": total_posts,
            "platforms_breakdown": platforms,
            "status_breakdown": statuses,
            "recent_posts": [
                {
                    "id": post.id,
                    "platform": post.platform,
                    "text": post.text[:100] + "..." if len(post.text) > 100 else post.text,
                    "scheduled_time": post.scheduled_time,
                    "status": post.status
                }
                for post in sorted(posts, key=lambda x: x.created_at, reverse=True)[:5]
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

