"""
Modul pro analýzu a sledování výkonu obsahu na sociálních sítích
"""

import os
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from openai import OpenAI

from models import Post, User

class ContentAnalytics:
    """Třída pro analýzu obsahu a predikci výkonu."""
    
    def __init__(self):
        """Inicializace analytics modulu."""
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def analyze_sentiment(self, content: str) -> Dict[str, Any]:
        """Analyzuje sentiment obsahu."""
        
        try:
            prompt = f"""
            Analyzuj sentiment následujícího obsahu pro sociální sítě:
            
            "{content}"
            
            Vrať odpověď ve formátu JSON:
            {{
                "sentiment": "positive/neutral/negative",
                "confidence": "0.0-1.0",
                "emotions": ["radost", "nadšení", "klid", ...],
                "tone_analysis": "popis tónu",
                "recommendations": ["doporučení pro zlepšení"]
            }}
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Jsi expert na analýzu sentimentu a emocí v textu."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            print(f"Chyba při analýze sentimentu: {e}")
            return {
                "sentiment": "neutral",
                "confidence": "0.5",
                "emotions": ["neutrální"],
                "tone_analysis": "Neutrální tón",
                "recommendations": ["Přidat více emocí"]
            }
    
    def predict_engagement(self, content: str, platform: str, 
                          user_history: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Predikuje engagement pro daný obsah."""
        
        try:
            # Analýza obsahu
            sentiment = self.analyze_sentiment(content)
            
            # Základní metriky obsahu
            word_count = len(content.split())
            char_count = len(content)
            hashtag_count = content.count('#')
            emoji_count = sum(1 for char in content if ord(char) > 127)
            
            # Platform-specific faktory
            platform_factors = {
                "linkedin": {"optimal_length": 150, "hashtag_weight": 0.3},
                "twitter": {"optimal_length": 100, "hashtag_weight": 0.5},
                "facebook": {"optimal_length": 80, "hashtag_weight": 0.2},
                "instagram": {"optimal_length": 125, "hashtag_weight": 0.7},
                "youtube": {"optimal_length": 200, "hashtag_weight": 0.4},
                "tiktok": {"optimal_length": 50, "hashtag_weight": 0.8},
                "pinterest": {"optimal_length": 100, "hashtag_weight": 0.6}
            }
            
            factors = platform_factors.get(platform, platform_factors["linkedin"])
            
            # Výpočet engagement skóre
            length_score = min(1.0, factors["optimal_length"] / max(word_count, 1))
            hashtag_score = min(1.0, hashtag_count * factors["hashtag_weight"])
            emoji_score = min(1.0, emoji_count * 0.1)
            sentiment_score = {"positive": 0.8, "neutral": 0.5, "negative": 0.3}[sentiment["sentiment"]]
            
            engagement_score = (length_score + hashtag_score + emoji_score + sentiment_score) / 4
            
            # Predikce metrik
            base_engagement = engagement_score * 100
            
            predictions = {
                "engagement_score": round(engagement_score * 10, 1),
                "predicted_likes": int(base_engagement * 2),
                "predicted_comments": int(base_engagement * 0.3),
                "predicted_shares": int(base_engagement * 0.1),
                "predicted_reach": int(base_engagement * 15),
                "optimal_posting_time": self._get_optimal_time(platform),
                "improvement_suggestions": self._get_improvement_suggestions(
                    content, platform, engagement_score
                )
            }
            
            return predictions
            
        except Exception as e:
            print(f"Chyba při predikci engagement: {e}")
            return {
                "engagement_score": 5.0,
                "predicted_likes": 50,
                "predicted_comments": 5,
                "predicted_shares": 2,
                "predicted_reach": 500,
                "optimal_posting_time": "12:00",
                "improvement_suggestions": ["Přidat více interaktivních prvků"]
            }
    
    def _get_optimal_time(self, platform: str) -> str:
        """Vrací optimální čas pro publikaci na dané platformě."""
        
        optimal_times = {
            "linkedin": "09:00-10:00 (pracovní dny)",
            "twitter": "12:00-15:00",
            "facebook": "13:00-16:00",
            "instagram": "11:00-13:00, 19:00-21:00",
            "youtube": "14:00-16:00, 20:00-22:00",
            "tiktok": "18:00-24:00",
            "pinterest": "20:00-23:00"
        }
        
        return optimal_times.get(platform, "12:00-15:00")
    
    def _get_improvement_suggestions(self, content: str, platform: str, 
                                   engagement_score: float) -> List[str]:
        """Generuje návrhy na zlepšení obsahu."""
        
        suggestions = []
        
        if engagement_score < 0.5:
            suggestions.append("Přidat více poutavých prvků")
            suggestions.append("Zlepšit call-to-action")
        
        if '#' not in content:
            suggestions.append("Přidat relevantní hashtags")
        
        if len(content.split()) < 10:
            suggestions.append("Rozšířit obsah pro lepší kontext")
        
        if platform in ["instagram", "tiktok"] and not any(ord(char) > 127 for char in content):
            suggestions.append("Přidat emoji pro větší vizuální přitažlivost")
        
        if platform == "linkedin" and "?" not in content:
            suggestions.append("Přidat otázku pro zvýšení interakce")
        
        return suggestions[:3]  # Maximálně 3 návrhy
    
    def compare_platforms(self, content: str) -> Dict[str, Any]:
        """Porovná výkon obsahu napříč platformami."""
        
        platforms = ["linkedin", "twitter", "facebook", "instagram", "youtube", "tiktok", "pinterest"]
        comparison = {}
        
        for platform in platforms:
            prediction = self.predict_engagement(content, platform)
            comparison[platform] = {
                "engagement_score": prediction["engagement_score"],
                "predicted_reach": prediction["predicted_reach"],
                "suitability": "Vysoká" if prediction["engagement_score"] > 7 else 
                             "Střední" if prediction["engagement_score"] > 5 else "Nízká"
            }
        
        # Seřazení podle engagement skóre
        sorted_platforms = sorted(
            comparison.items(), 
            key=lambda x: x[1]["engagement_score"], 
            reverse=True
        )
        
        return {
            "best_platform": sorted_platforms[0][0],
            "platform_rankings": sorted_platforms,
            "recommendations": {
                "primary_platforms": [p[0] for p in sorted_platforms[:3]],
                "avoid_platforms": [p[0] for p in sorted_platforms[-2:]]
            }
        }
    
    def analyze_posting_history(self, db: Session, user_id: str, 
                              days: int = 30) -> Dict[str, Any]:
        """Analyzuje historii příspěvků uživatele."""
        
        try:
            # Získání příspěvků za posledních X dní
            since_date = datetime.utcnow() - timedelta(days=days)
            posts = db.query(Post).filter(
                Post.user_id == user_id,
                Post.created_at >= since_date
            ).all()
            
            if not posts:
                return {"message": "Žádné příspěvky k analýze"}
            
            # Analýza podle platforem
            platform_stats = {}
            total_posts = len(posts)
            
            for post in posts:
                platform = post.platform
                if platform not in platform_stats:
                    platform_stats[platform] = {
                        "count": 0,
                        "avg_length": 0,
                        "total_length": 0
                    }
                
                platform_stats[platform]["count"] += 1
                platform_stats[platform]["total_length"] += len(post.text)
            
            # Výpočet průměrů
            for platform in platform_stats:
                stats = platform_stats[platform]
                stats["avg_length"] = stats["total_length"] / stats["count"]
                stats["percentage"] = (stats["count"] / total_posts) * 100
            
            # Nejaktivnější platforma
            most_active = max(platform_stats.items(), key=lambda x: x[1]["count"])
            
            # Doporučení
            recommendations = []
            if total_posts < days / 7:  # Méně než 1 příspěvek týdně
                recommendations.append("Zvýšit frekvenci publikování")
            
            if len(platform_stats) < 3:
                recommendations.append("Rozšířit na více platforem")
            
            return {
                "total_posts": total_posts,
                "posting_frequency": round(total_posts / days, 2),
                "platform_distribution": platform_stats,
                "most_active_platform": most_active[0],
                "recommendations": recommendations,
                "analysis_period": f"{days} dní"
            }
            
        except Exception as e:
            print(f"Chyba při analýze historie: {e}")
            return {"error": "Chyba při analýze historie příspěvků"}

class TrendAnalyzer:
    """Analyzátor trendů a populárních témat."""
    
    def __init__(self):
        """Inicializace trend analyzátoru."""
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def get_trending_topics(self, platform: str, industry: str = "general") -> List[str]:
        """Získá aktuální trendy pro danou platformu a odvětví."""
        
        try:
            prompt = f"""
            Navrhni 10 aktuálních trendových témat pro sociální síť {platform.upper()} 
            v oblasti {industry}.
            
            Zaměř se na:
            1. Aktuální události a trendy
            2. Sezónní témata
            3. Populární hashtags
            4. Virální obsah
            
            Vrať pouze seznam témat, každé na novém řádku.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Jsi expert na sociální média a trendy."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=300
            )
            
            topics = response.choices[0].message.content.strip().split('\n')
            return [topic.strip('- ').strip() for topic in topics if topic.strip()]
            
        except Exception as e:
            print(f"Chyba při získávání trendů: {e}")
            return [
                "Umělá inteligence v každodenním životě",
                "Udržitelnost a ekologie",
                "Digitální transformace",
                "Vzdálená práce a produktivita",
                "Zdravý životní styl"
            ]
    
    def analyze_hashtag_performance(self, hashtags: List[str], 
                                  platform: str) -> Dict[str, Any]:
        """Analyzuje výkon hashtagů."""
        
        # Simulace analýzy hashtagů (v reálné aplikaci by se připojilo k API platforem)
        hashtag_analysis = {}
        
        for hashtag in hashtags:
            # Simulované metriky
            popularity = hash(hashtag) % 100
            competition = hash(hashtag + platform) % 100
            
            hashtag_analysis[hashtag] = {
                "popularity_score": popularity,
                "competition_level": "Vysoká" if competition > 70 else "Střední" if competition > 40 else "Nízká",
                "recommendation": "Použít" if popularity > 50 and competition < 70 else "Zvážit alternativy"
            }
        
        return hashtag_analysis

