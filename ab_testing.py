"""
Modul pro A/B testování příspěvků na sociálních sítích
"""

import os
import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import Column, String, DateTime, Float, Integer, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base

from models import Base
from openai import OpenAI

class ABTest(Base):
    """Model pro A/B testy."""
    
    __tablename__ = "ab_tests"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False)
    test_name = Column(String, nullable=False)
    platform = Column(String, nullable=False)
    
    # Varianty obsahu
    variant_a_text = Column(Text, nullable=False)
    variant_b_text = Column(Text, nullable=False)
    
    # Metriky
    variant_a_engagement = Column(Float, default=0.0)
    variant_b_engagement = Column(Float, default=0.0)
    variant_a_reach = Column(Integer, default=0)
    variant_b_reach = Column(Integer, default=0)
    
    # Status testu
    status = Column(String, default="active")  # active, completed, paused
    winner = Column(String, nullable=True)  # a, b, or None
    
    # Časové údaje
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ABTestManager:
    """Správce A/B testů."""
    
    def __init__(self):
        """Inicializace A/B test manageru."""
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def create_ab_test(self, db: Session, user_id: str, test_name: str, 
                      platform: str, original_content: str, 
                      test_type: str = "optimization") -> Dict[str, Any]:
        """Vytvoří nový A/B test."""
        
        try:
            # Generování varianty B na základě původního obsahu
            variant_b = self._generate_variant(original_content, platform, test_type)
            
            # Vytvoření A/B testu
            ab_test = ABTest(
                user_id=user_id,
                test_name=test_name,
                platform=platform,
                variant_a_text=original_content,
                variant_b_text=variant_b
            )
            
            db.add(ab_test)
            db.commit()
            db.refresh(ab_test)
            
            return {
                "test_id": ab_test.id,
                "test_name": ab_test.test_name,
                "platform": ab_test.platform,
                "variant_a": ab_test.variant_a_text,
                "variant_b": ab_test.variant_b_text,
                "status": ab_test.status,
                "created_at": ab_test.created_at.isoformat()
            }
            
        except Exception as e:
            raise Exception(f"Chyba při vytváření A/B testu: {str(e)}")
    
    def _generate_variant(self, original_content: str, platform: str, 
                         test_type: str) -> str:
        """Generuje alternativní variantu obsahu."""
        
        try:
            test_strategies = {
                "optimization": "Optimalizuj obsah pro lepší engagement zachováním hlavní zprávy",
                "tone": "Změň tón komunikace při zachování hlavní zprávy",
                "length": "Zkrať nebo rozšiř obsah pro lepší čitelnost",
                "cta": "Zlepši call-to-action při zachování zbytku obsahu",
                "hashtags": "Optimalizuj hashtags a emoji při zachování textu",
                "structure": "Změň strukturu a formátování při zachování obsahu"
            }
            
            strategy = test_strategies.get(test_type, test_strategies["optimization"])
            
            prompt = f"""
            Vytvoř alternativní variantu následujícího obsahu pro A/B test na platformě {platform.upper()}:
            
            Původní obsah:
            {original_content}
            
            Strategie: {strategy}
            
            Požadavky:
            1. Zachovej hlavní zprávu a účel
            2. Vytvoř výrazně odlišnou variantu
            3. Optimalizuj pro danou platformu
            4. Zajisti, aby byla varianta testovatelná
            
            Vrať pouze nový text bez dalších komentářů.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Jsi expert na A/B testování obsahu pro sociální sítě."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Chyba při generování varianty: {e}")
            return f"Alternativní verze: {original_content}"
    
    def get_ab_tests(self, db: Session, user_id: str, 
                    status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Získá A/B testy uživatele."""
        
        try:
            query = db.query(ABTest).filter(ABTest.user_id == user_id)
            
            if status:
                query = query.filter(ABTest.status == status)
            
            tests = query.order_by(ABTest.created_at.desc()).all()
            
            return [
                {
                    "test_id": test.id,
                    "test_name": test.test_name,
                    "platform": test.platform,
                    "status": test.status,
                    "winner": test.winner,
                    "variant_a_engagement": test.variant_a_engagement,
                    "variant_b_engagement": test.variant_b_engagement,
                    "created_at": test.created_at.isoformat(),
                    "end_date": test.end_date.isoformat() if test.end_date else None
                }
                for test in tests
            ]
            
        except Exception as e:
            raise Exception(f"Chyba při načítání A/B testů: {str(e)}")
    
    def get_ab_test_details(self, db: Session, test_id: str) -> Dict[str, Any]:
        """Získá detaily konkrétního A/B testu."""
        
        try:
            test = db.query(ABTest).filter(ABTest.id == test_id).first()
            
            if not test:
                raise Exception("A/B test nebyl nalezen")
            
            # Výpočet statistik
            total_engagement = test.variant_a_engagement + test.variant_b_engagement
            total_reach = test.variant_a_reach + test.variant_b_reach
            
            variant_a_performance = (test.variant_a_engagement / max(test.variant_a_reach, 1)) * 100
            variant_b_performance = (test.variant_b_engagement / max(test.variant_b_reach, 1)) * 100
            
            # Určení vítěze
            if test.status == "completed" and not test.winner:
                winner = "a" if variant_a_performance > variant_b_performance else "b"
                test.winner = winner
                db.commit()
            
            return {
                "test_id": test.id,
                "test_name": test.test_name,
                "platform": test.platform,
                "status": test.status,
                "variant_a": {
                    "text": test.variant_a_text,
                    "engagement": test.variant_a_engagement,
                    "reach": test.variant_a_reach,
                    "performance_rate": round(variant_a_performance, 2)
                },
                "variant_b": {
                    "text": test.variant_b_text,
                    "engagement": test.variant_b_engagement,
                    "reach": test.variant_b_reach,
                    "performance_rate": round(variant_b_performance, 2)
                },
                "winner": test.winner,
                "total_engagement": total_engagement,
                "total_reach": total_reach,
                "start_date": test.start_date.isoformat(),
                "end_date": test.end_date.isoformat() if test.end_date else None,
                "recommendations": self._get_test_recommendations(test)
            }
            
        except Exception as e:
            raise Exception(f"Chyba při načítání detailů A/B testu: {str(e)}")
    
    def update_ab_test_metrics(self, db: Session, test_id: str, 
                              variant: str, engagement: float, 
                              reach: int) -> Dict[str, Any]:
        """Aktualizuje metriky A/B testu."""
        
        try:
            test = db.query(ABTest).filter(ABTest.id == test_id).first()
            
            if not test:
                raise Exception("A/B test nebyl nalezen")
            
            if variant.lower() == "a":
                test.variant_a_engagement = engagement
                test.variant_a_reach = reach
            elif variant.lower() == "b":
                test.variant_b_engagement = engagement
                test.variant_b_reach = reach
            else:
                raise Exception("Neplatná varianta (použij 'a' nebo 'b')")
            
            test.updated_at = datetime.utcnow()
            db.commit()
            
            return {"message": f"Metriky pro variantu {variant.upper()} byly aktualizovány"}
            
        except Exception as e:
            raise Exception(f"Chyba při aktualizaci metrik: {str(e)}")
    
    def complete_ab_test(self, db: Session, test_id: str) -> Dict[str, Any]:
        """Dokončí A/B test a určí vítěze."""
        
        try:
            test = db.query(ABTest).filter(ABTest.id == test_id).first()
            
            if not test:
                raise Exception("A/B test nebyl nalezen")
            
            # Výpočet výkonu
            variant_a_performance = (test.variant_a_engagement / max(test.variant_a_reach, 1)) * 100
            variant_b_performance = (test.variant_b_engagement / max(test.variant_b_reach, 1)) * 100
            
            # Určení vítěze
            if variant_a_performance > variant_b_performance:
                winner = "a"
                winning_performance = variant_a_performance
            elif variant_b_performance > variant_a_performance:
                winner = "b"
                winning_performance = variant_b_performance
            else:
                winner = "tie"
                winning_performance = variant_a_performance
            
            # Aktualizace testu
            test.status = "completed"
            test.winner = winner
            test.end_date = datetime.utcnow()
            test.updated_at = datetime.utcnow()
            
            db.commit()
            
            return {
                "test_id": test.id,
                "winner": winner,
                "winning_performance": round(winning_performance, 2),
                "variant_a_performance": round(variant_a_performance, 2),
                "variant_b_performance": round(variant_b_performance, 2),
                "recommendations": self._get_completion_recommendations(test, winner)
            }
            
        except Exception as e:
            raise Exception(f"Chyba při dokončování A/B testu: {str(e)}")
    
    def _get_test_recommendations(self, test: ABTest) -> List[str]:
        """Generuje doporučení pro probíhající test."""
        
        recommendations = []
        
        if test.variant_a_reach == 0 and test.variant_b_reach == 0:
            recommendations.append("Spusťte kampaň pro získání dat")
        
        if test.variant_a_reach < 100 or test.variant_b_reach < 100:
            recommendations.append("Zvyšte dosah pro statisticky významné výsledky")
        
        # Kontrola délky testu
        days_running = (datetime.utcnow() - test.start_date).days
        if days_running < 3:
            recommendations.append("Nechte test běžet alespoň 3 dny pro spolehlivé výsledky")
        
        return recommendations
    
    def _get_completion_recommendations(self, test: ABTest, winner: str) -> List[str]:
        """Generuje doporučení po dokončení testu."""
        
        recommendations = []
        
        if winner == "tie":
            recommendations.append("Výsledky jsou vyrovnané - zvažte další testování")
        elif winner == "a":
            recommendations.append("Původní varianta byla úspěšnější")
        else:
            recommendations.append("Nová varianta přinesla lepší výsledky")
        
        recommendations.append("Použijte vítěznou variantu pro budoucí kampaně")
        recommendations.append("Analyzujte, co způsobilo rozdíl ve výkonu")
        
        return recommendations
    
    def analyze_ab_test_insights(self, db: Session, user_id: str) -> Dict[str, Any]:
        """Analyzuje poznatky z A/B testů uživatele."""
        
        try:
            tests = db.query(ABTest).filter(
                ABTest.user_id == user_id,
                ABTest.status == "completed"
            ).all()
            
            if not tests:
                return {"message": "Žádné dokončené A/B testy k analýze"}
            
            # Statistiky
            total_tests = len(tests)
            variant_a_wins = sum(1 for test in tests if test.winner == "a")
            variant_b_wins = sum(1 for test in tests if test.winner == "b")
            ties = sum(1 for test in tests if test.winner == "tie")
            
            # Analýza podle platforem
            platform_performance = {}
            for test in tests:
                platform = test.platform
                if platform not in platform_performance:
                    platform_performance[platform] = {"tests": 0, "improvements": 0}
                
                platform_performance[platform]["tests"] += 1
                if test.winner == "b":  # Nová varianta vyhrála
                    platform_performance[platform]["improvements"] += 1
            
            # Doporučení
            insights = []
            if variant_b_wins > variant_a_wins:
                insights.append("Optimalizace obsahu často přináší lepší výsledky")
            
            if total_tests >= 5:
                success_rate = (variant_b_wins / total_tests) * 100
                insights.append(f"Úspěšnost optimalizací: {success_rate:.1f}%")
            
            return {
                "total_tests": total_tests,
                "variant_a_wins": variant_a_wins,
                "variant_b_wins": variant_b_wins,
                "ties": ties,
                "success_rate": round((variant_b_wins / total_tests) * 100, 1) if total_tests > 0 else 0,
                "platform_performance": platform_performance,
                "insights": insights,
                "recommendations": [
                    "Pokračujte v A/B testování pro kontinuální zlepšování",
                    "Testujte různé aspekty obsahu (tón, délka, CTA)",
                    "Sledujte trendy napříč platformami"
                ]
            }
            
        except Exception as e:
            raise Exception(f"Chyba při analýze poznatků: {str(e)}")

