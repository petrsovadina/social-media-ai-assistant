"""
LangChain Agent pro AI Osobního Asistenta pro Sociální Sítě
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import BaseTool
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import BaseMessage
from pydantic import BaseModel, Field

from models import Post, User, AgentActivity
from schemas import SocialPlatform, ToneType, PostStatus
from analytics import ContentAnalytics, TrendAnalyzer
from ab_testing import ABTestManager

class SocialMediaPostGeneratorTool(BaseTool):
    """Nástroj pro generování příspěvků na sociální sítě."""
    
    name = "social_media_post_generator"
    description = "Generuje příspěvky pro sociální sítě na základě tématu, platformy a tónu"
    
    def _run(self, topic: str, platform: str, tone: str, keywords: List[str] = None, max_length: int = 280) -> Dict[str, Any]:
        """Generuje příspěvek pro sociální sítě pomocí OpenAI API."""
        
        # Definice charakteristik různých platforem
        platform_specs = {
            "linkedin": {
                "max_length": 3000,
                "style": "profesionální, informativní",
                "hashtag_count": "3-5",
                "emoji_usage": "umírněné"
            },
            "twitter": {
                "max_length": 280,
                "style": "stručný, vtipný",
                "hashtag_count": "1-3",
                "emoji_usage": "časté"
            },
            "facebook": {
                "max_length": 2000,
                "style": "osobní, poutavý",
                "hashtag_count": "2-4",
                "emoji_usage": "časté"
            },
            "instagram": {
                "max_length": 2200,
                "style": "vizuální, inspirativní",
                "hashtag_count": "5-10",
                "emoji_usage": "velmi časté"
            },
            "youtube": {
                "max_length": 5000,
                "style": "popisný, SEO optimalizovaný",
                "hashtag_count": "3-8",
                "emoji_usage": "umírněné"
            },
            "tiktok": {
                "max_length": 300,
                "style": "zábavný, trendový",
                "hashtag_count": "3-7",
                "emoji_usage": "velmi časté"
            },
            "pinterest": {
                "max_length": 500,
                "style": "inspirativní, SEO optimalizovaný",
                "hashtag_count": "5-15",
                "emoji_usage": "časté"
            }
        }
        
        # Definice tónů
        tone_descriptions = {
            "professional": "profesionální, formální, odborný",
            "casual": "neformální, přátelský, uvolněný",
            "friendly": "přátelský, vstřícný, pozitivní",
            "formal": "formální, oficiální, seriózní",
            "humorous": "vtipný, zábavný, lehký",
            "inspirational": "inspirativní, motivační, povzbuzující"
        }
        
        spec = platform_specs.get(platform, platform_specs["linkedin"])
        tone_desc = tone_descriptions.get(tone, "profesionální")
        
        # Vytvoření promptu pro generování
        prompt = f"""
        Vytvoř příspěvek pro sociální síť {platform.upper()} na téma: {topic}
        
        Specifikace platformy:
        - Maximální délka: {min(max_length, spec['max_length'])} znaků
        - Styl: {spec['style']}
        - Počet hashtagů: {spec['hashtag_count']}
        - Použití emoji: {spec['emoji_usage']}
        
        Požadovaný tón: {tone_desc}
        
        Klíčová slova k zahrnutí: {', '.join(keywords) if keywords else 'žádná'}
        
        Požadavky:
        1. Vytvoř poutavý a relevantní text příspěvku
        2. Navrhni vhodné hashtags (bez # na začátku)
        3. Navrhni vhodná emoji
        4. Zajisti, aby obsah byl vhodný pro danou platformu
        5. Dodržuj požadovaný tón komunikace
        
        Vrať odpověď ve formátu JSON:
        {{
            "text": "text příspěvku",
            "hashtags": ["hashtag1", "hashtag2", "hashtag3"],
            "emoji": ["😊", "🚀", "💡"],
            "estimated_engagement": "Vysoká/Střední/Nízká"
        }}
        """
        
        try:
            # Volání OpenAI API pro generování obsahu
            from openai import OpenAI
            
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Jsi expert na sociální sítě a marketing. Vytváříš poutavý obsah optimalizovaný pro různé platformy."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            # Parsování odpovědi
            content = response.choices[0].message.content
            
            # Pokus o parsování JSON odpovědi
            try:
                import json
                result = json.loads(content)
                
                # Validace a doplnění chybějících polí
                if "text" not in result:
                    result["text"] = f"Zajímavé pozorování o {topic}."
                if "hashtags" not in result:
                    result["hashtags"] = ["trending", "content"]
                if "emoji" not in result:
                    result["emoji"] = ["😊", "🚀"]
                if "estimated_engagement" not in result:
                    result["estimated_engagement"] = "Střední"
                
                return result
                
            except json.JSONDecodeError:
                # Fallback pokud AI nevrátí validní JSON
                return {
                    "text": content[:max_length] if len(content) > max_length else content,
                    "hashtags": ["ai", "content", "social"],
                    "emoji": ["🤖", "📱", "✨"],
                    "estimated_engagement": "Střední"
                }
                
        except Exception as e:
            # Fallback na ukázkový obsah při chybě API
            print(f"Chyba při volání OpenAI API: {e}")
            
            sample_posts = {
                "linkedin": {
                    "text": f"Zajímavé pozorování o {topic}. V dnešním rychle se měnícím světě je důležité zůstat informovaný a adaptabilní. Jaké jsou vaše zkušenosti s tímto tématem?",
                    "hashtags": ["business", "innovation", "growth"],
                    "emoji": ["💼", "🚀", "💡"],
                    "estimated_engagement": "Střední"
                },
                "twitter": {
                    "text": f"Právě jsem se zamyslel nad {topic} 🤔 Co si o tom myslíte?",
                    "hashtags": ["trending", "thoughts"],
                    "emoji": ["🤔", "💭", "🔥"],
                    "estimated_engagement": "Vysoká"
                },
                "facebook": {
                    "text": f"Chtěl bych se s vámi podělit o své myšlenky ohledně {topic}. Je to téma, které mě v poslední době velmi zajímá a myslím, že by mohlo zajímat i vás!",
                    "hashtags": ["sharing", "thoughts", "community"],
                    "emoji": ["😊", "💭", "👥"],
                    "estimated_engagement": "Střední"
                },
                "instagram": {
                    "text": f"✨ {topic} ✨\n\nInspirativní moment dne! Někdy stačí se zastavit a zamyslet se nad tím, co nás obklopuje.",
                    "hashtags": ["inspiration", "motivation", "lifestyle", "thoughts", "daily"],
                    "emoji": ["✨", "🌟", "💫", "🌈", "💖"],
                    "estimated_engagement": "Vysoká"
                },
                "youtube": {
                    "text": f"V tomto videu se podíváme na {topic} a prozkoumáme všechny důležité aspekty. Nezapomeňte se přihlásit k odběru a zapnout zvonček pro notifikace!",
                    "hashtags": ["youtube", "video", "content", "subscribe"],
                    "emoji": ["📹", "🔔", "👍"],
                    "estimated_engagement": "Střední"
                },
                "tiktok": {
                    "text": f"POV: Když se snažíš pochopit {topic} 😅 #fyp #viral",
                    "hashtags": ["fyp", "viral", "trending", "pov"],
                    "emoji": ["😅", "🤯", "🔥", "✨"],
                    "estimated_engagement": "Vysoká"
                },
                "pinterest": {
                    "text": f"Objevte nejlepší tipy a triky pro {topic}. Uložte si tento pin pro pozdější inspiraci!",
                    "hashtags": ["tips", "inspiration", "diy", "lifestyle", "ideas"],
                    "emoji": ["📌", "💡", "✨"],
                    "estimated_engagement": "Střední"
                }
            }
            
            return sample_posts.get(platform, sample_posts["linkedin"])

class ContentOptimizationTool(BaseTool):
    """Nástroj pro optimalizaci existujícího obsahu."""
    
    name = "content_optimizer"
    description = "Optimalizuje existující obsah pro lepší engagement a dosah"
    
    def _run(self, content: str, platform: str, optimization_goals: List[str] = None) -> Dict[str, Any]:
        """Optimalizuje existující obsah."""
        
        goals = optimization_goals or ["engagement", "reach", "clarity"]
        
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            
            prompt = f"""
            Optimalizuj následující obsah pro sociální síť {platform.upper()}:
            
            Původní obsah:
            {content}
            
            Cíle optimalizace: {', '.join(goals)}
            
            Proveď následující optimalizace:
            1. Zlepši poutavost a čitelnost
            2. Optimalizuj pro danou platformu
            3. Navrhni lepší hashtags
            4. Zlepši call-to-action
            5. Optimalizuj pro SEO (pokud relevantní)
            
            Vrať odpověď ve formátu JSON:
            {{
                "optimized_text": "optimalizovaný text",
                "improvements": ["seznam vylepšení"],
                "hashtags": ["optimalizované hashtags"],
                "engagement_score": "1-10",
                "recommendations": ["doporučení pro další zlepšení"]
            }}
            """
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Jsi expert na optimalizaci obsahu pro sociální sítě. Specializuješ se na zvyšování engagementu a dosahu."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=1000
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            
            return result
            
        except Exception as e:
            print(f"Chyba při optimalizaci obsahu: {e}")
            
            return {
                "optimized_text": content,
                "improvements": ["Přidání emoji", "Zlepšení struktury"],
                "hashtags": ["optimized", "content"],
                "engagement_score": "6",
                "recommendations": ["Přidat call-to-action", "Zkrátit text"]
            }

class SocialMediaSchedulerTool(BaseTool):
    """Nástroj pro plánování příspěvků."""
    
    name = "social_media_scheduler"
    description = "Plánuje příspěvky pro pozdější publikaci"
    
    def _run(self, db: Session, post_text: str, platform: str, scheduled_time: datetime, 
             hashtags: List[str] = None, user_id: str = "default") -> Post:
        """Naplánuje příspěvek do databáze."""
        
        new_post = Post(
            user_id=user_id,
            text=post_text,
            hashtags=hashtags or [],
            platform=platform,
            scheduled_time=scheduled_time,
            status=PostStatus.SCHEDULED.value
        )
        
        db.add(new_post)
        db.commit()
        db.refresh(new_post)
        
        return new_post

class UserPreferencesTool(BaseTool):
    """Nástroj pro správu uživatelských preferencí."""
    
    name = "user_preferences_manager"
    description = "Spravuje uživatelské preference a nastavení"
    
    def _run(self, db: Session, user_id: str, **preferences) -> Dict[str, Any]:
        """Aktualizuje uživatelské preference."""
        
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            user = User(id=user_id)
            db.add(user)
        
        # Aktualizace preferencí
        for key, value in preferences.items():
            if hasattr(user, key):
                setattr(user, key, value)
        
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
        
        return {
            "user_id": user.id,
            "default_tone": user.default_tone,
            "preferred_hashtags": user.preferred_hashtags,
            "target_audience": user.target_audience,
            "default_platforms": user.default_platforms
        }

class SocialMediaAgent:
    """Hlavní třída pro AI agenta sociálních sítí."""
    
    def __init__(self):
        """Inicializace agenta."""
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.7,
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Inicializace nástrojů
        self.post_generator = SocialMediaPostGeneratorTool()
        self.content_optimizer = ContentOptimizationTool()
        self.scheduler = SocialMediaSchedulerTool()
        self.preferences_manager = UserPreferencesTool()
        
        # Inicializace analytics modulů
        self.analytics = ContentAnalytics()
        self.trend_analyzer = TrendAnalyzer()
        self.ab_test_manager = ABTestManager()
        
        # Seznam všech nástrojů
        self.tools = [
            self.post_generator,
            self.content_optimizer,
            self.scheduler,
            self.preferences_manager
        ]
        
        # Vytvoření promptu pro agenta
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """Jsi AI asistent specializovaný na sociální sítě. Pomáháš uživatelům:
            1. Generovat kvalitní obsah pro různé sociální platformy
            2. Plánovat a organizovat příspěvky
            3. Optimalizovat obsah pro maximální engagement
            4. Spravovat uživatelské preference
            
            Vždy se snaž vytvořit obsah, který je:
            - Relevantní pro danou platformu
            - Poutavý a zajímavý
            - Vhodný pro cílové publikum
            - Optimalizovaný pro engagement
            
            Používej dostupné nástroje k plnění úkolů."""),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Vytvoření agenta
        self.agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self.prompt
        )
        
        # Vytvoření executoru
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            return_intermediate_steps=True
        )
        
        self.is_ready = True
        self.last_activity = datetime.utcnow()
    
    async def generate_post(self, topic: str, platform: SocialPlatform, tone: ToneType, 
                          keywords: List[str] = None, max_length: int = 280) -> Dict[str, Any]:
        """Generuje příspěvek pomocí AI agenta."""
        
        try:
            self.last_activity = datetime.utcnow()
            
            # Volání nástroje pro generování příspěvku
            result = self.post_generator._run(
                topic=topic,
                platform=platform.value,
                tone=tone.value,
                keywords=keywords or [],
                max_length=max_length
            )
            
            # Přidání metadat
            result["word_count"] = len(result["text"].split())
            result["character_count"] = len(result["text"])
            
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při generování příspěvku: {str(e)}")
    
    async def optimize_content(self, content: str, platform: SocialPlatform, 
                             optimization_goals: List[str] = None) -> Dict[str, Any]:
        """Optimalizuje existující obsah."""
        
        try:
            self.last_activity = datetime.utcnow()
            
            result = self.content_optimizer._run(
                content=content,
                platform=platform.value,
                optimization_goals=optimization_goals or ["engagement", "reach", "clarity"]
            )
            
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při optimalizaci obsahu: {str(e)}")
    
    async def schedule_post(self, db: Session, post_text: str, platform: SocialPlatform,
                          scheduled_time: datetime, hashtags: List[str] = None, 
                          user_id: str = "default") -> Post:
        """Naplánuje příspěvek."""
        
        try:
            self.last_activity = datetime.utcnow()
            
            result = self.scheduler._run(
                db=db,
                post_text=post_text,
                platform=platform.value,
                scheduled_time=scheduled_time,
                hashtags=hashtags,
                user_id=user_id
            )
            
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při plánování příspěvku: {str(e)}")
    
    async def get_scheduled_posts(self, db: Session, user_id: str = "default") -> List[Post]:
        """Vrací naplánované příspěvky."""
        
        try:
            posts = db.query(Post).filter(
                Post.user_id == user_id,
                Post.status == PostStatus.SCHEDULED.value
            ).order_by(Post.scheduled_time).all()
            
            return posts
            
        except Exception as e:
            raise Exception(f"Chyba při načítání příspěvků: {str(e)}")
    
    async def delete_scheduled_post(self, db: Session, post_id: int) -> bool:
        """Smaže naplánovaný příspěvek."""
        
        try:
            post = db.query(Post).filter(Post.id == post_id).first()
            if post:
                db.delete(post)
                db.commit()
                return True
            return False
            
        except Exception as e:
            raise Exception(f"Chyba při mazání příspěvku: {str(e)}")
    
    async def update_user_preferences(self, db: Session, user_id: str, **preferences) -> Dict[str, Any]:
        """Aktualizuje uživatelské preference."""
        
        try:
            self.last_activity = datetime.utcnow()
            
            result = self.preferences_manager._run(
                db=db,
                user_id=user_id,
                **preferences
            )
            
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při aktualizaci preferencí: {str(e)}")
    
    async def analyze_content_sentiment(self, content: str) -> Dict[str, Any]:
        """Analyzuje sentiment obsahu."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.analytics.analyze_sentiment(content)
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při analýze sentimentu: {str(e)}")
    
    async def predict_content_engagement(self, content: str, platform: SocialPlatform) -> Dict[str, Any]:
        """Predikuje engagement pro obsah."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.analytics.predict_engagement(content, platform.value)
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při predikci engagement: {str(e)}")
    
    async def compare_platform_performance(self, content: str) -> Dict[str, Any]:
        """Porovná výkon obsahu napříč platformami."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.analytics.compare_platforms(content)
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při porovnání platforem: {str(e)}")
    
    async def get_trending_topics(self, platform: SocialPlatform, industry: str = "general") -> List[str]:
        """Získá aktuální trendy."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.trend_analyzer.get_trending_topics(platform.value, industry)
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při získávání trendů: {str(e)}")
    
    async def analyze_user_history(self, db: Session, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Analyzuje historii příspěvků uživatele."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.analytics.analyze_posting_history(db, user_id, days)
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při analýze historie: {str(e)}")
    
    async def create_ab_test(self, db: Session, user_id: str, test_name: str,
                           platform: SocialPlatform, original_content: str,
                           test_type: str = "optimization") -> Dict[str, Any]:
        """Vytvoří nový A/B test."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.ab_test_manager.create_ab_test(
                db=db,
                user_id=user_id,
                test_name=test_name,
                platform=platform.value,
                original_content=original_content,
                test_type=test_type
            )
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při vytváření A/B testu: {str(e)}")
    
    async def get_ab_tests(self, db: Session, user_id: str, 
                         status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Získá A/B testy uživatele."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.ab_test_manager.get_ab_tests(db, user_id, status)
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při načítání A/B testů: {str(e)}")
    
    async def get_ab_test_details(self, db: Session, test_id: str) -> Dict[str, Any]:
        """Získá detaily A/B testu."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.ab_test_manager.get_ab_test_details(db, test_id)
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při načítání detailů A/B testu: {str(e)}")
    
    async def update_ab_test_metrics(self, db: Session, test_id: str,
                                   variant: str, engagement: float,
                                   reach: int) -> Dict[str, Any]:
        """Aktualizuje metriky A/B testu."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.ab_test_manager.update_ab_test_metrics(
                db, test_id, variant, engagement, reach
            )
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při aktualizaci metrik A/B testu: {str(e)}")
    
    async def complete_ab_test(self, db: Session, test_id: str) -> Dict[str, Any]:
        """Dokončí A/B test."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.ab_test_manager.complete_ab_test(db, test_id)
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při dokončování A/B testu: {str(e)}")
    
    async def get_ab_test_insights(self, db: Session, user_id: str) -> Dict[str, Any]:
        """Získá poznatky z A/B testů."""
        
        try:
            self.last_activity = datetime.utcnow()
            result = self.ab_test_manager.analyze_ab_test_insights(db, user_id)
            return result
            
        except Exception as e:
            raise Exception(f"Chyba při analýze poznatků A/B testů: {str(e)}")
    
    def get_status(self) -> Dict[str, Any]:
        """Vrací status agenta."""
        
        return {
            "is_ready": self.is_ready,
            "llm_model": "gpt-3.5-turbo",
            "available_tools": [tool.name for tool in self.tools],
            "last_activity": self.last_activity.isoformat() if self.last_activity else None
        }

