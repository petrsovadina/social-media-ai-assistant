"""
Komplexní testovací sada pro AI Osobního Asistenta pro Sociální Sítě
"""

import pytest
import asyncio
import json
from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from models import Base
from database import get_db
from auth import AuthManager, UserAuth
from agent import SocialMediaAgent
from analytics import ContentAnalytics
from ab_testing import ABTestManager

# Test databáze
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    """Override databáze pro testování."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

class TestSetup:
    """Nastavení pro testy."""
    
    @classmethod
    def setup_class(cls):
        """Nastavení před spuštěním testů."""
        Base.metadata.create_all(bind=engine)
        cls.client = TestClient(app)
        cls.auth_manager = AuthManager()
        cls.agent = SocialMediaAgent()
        cls.analytics = ContentAnalytics()
        cls.ab_manager = ABTestManager()
    
    @classmethod
    def teardown_class(cls):
        """Úklid po testech."""
        Base.metadata.drop_all(bind=engine)

class TestAuthentication(TestSetup):
    """Testy pro autentifikaci."""
    
    def test_user_registration(self):
        """Test registrace uživatele."""
        response = self.client.post("/auth/register", json={
            "email": "test@example.com",
            "password": "testpassword123",
            "confirm_password": "testpassword123"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "user_id" in data
    
    def test_user_registration_password_mismatch(self):
        """Test registrace s neshodujícími se hesly."""
        response = self.client.post("/auth/register", json={
            "email": "test2@example.com",
            "password": "testpassword123",
            "confirm_password": "differentpassword"
        })
        
        assert response.status_code == 400
    
    def test_user_login(self):
        """Test přihlášení uživatele."""
        # Nejprve registrace
        self.client.post("/auth/register", json={
            "email": "login@example.com",
            "password": "testpassword123",
            "confirm_password": "testpassword123"
        })
        
        # Pak přihlášení
        response = self.client.post("/auth/login", json={
            "email": "login@example.com",
            "password": "testpassword123"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
    
    def test_invalid_login(self):
        """Test neplatného přihlášení."""
        response = self.client.post("/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "wrongpassword"
        })
        
        assert response.status_code == 401

class TestContentGeneration(TestSetup):
    """Testy pro generování obsahu."""
    
    def test_generate_post_basic(self):
        """Test základního generování příspěvku."""
        response = self.client.post("/generate_post", json={
            "topic": "Umělá inteligence v marketingu",
            "platform": "linkedin",
            "tone": "professional"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "post_text" in data
        assert "hashtags" in data
        assert data["platform"] == "linkedin"
    
    def test_generate_post_all_platforms(self):
        """Test generování pro všechny platformy."""
        platforms = ["linkedin", "twitter", "facebook", "instagram", "youtube", "tiktok", "pinterest"]
        
        for platform in platforms:
            response = self.client.post("/generate_post", json={
                "topic": "Test téma",
                "platform": platform,
                "tone": "casual"
            })
            
            assert response.status_code == 200
            data = response.json()
            assert data["platform"] == platform
    
    def test_generate_post_with_keywords(self):
        """Test generování s klíčovými slovy."""
        response = self.client.post("/generate_post", json={
            "topic": "Digitální marketing",
            "platform": "linkedin",
            "tone": "professional",
            "keywords": ["SEO", "analytics", "ROI"]
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True

class TestContentOptimization(TestSetup):
    """Testy pro optimalizaci obsahu."""
    
    def test_optimize_content(self):
        """Test optimalizace obsahu."""
        response = self.client.post("/optimize_content", json={
            "content": "Základní příspěvek o marketingu bez optimalizace.",
            "platform": "linkedin",
            "optimization_goals": ["engagement", "reach"]
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "optimized_text" in data
        assert "improvements" in data

class TestAnalytics(TestSetup):
    """Testy pro analytické funkce."""
    
    def test_sentiment_analysis(self):
        """Test analýzy sentimentu."""
        response = self.client.post("/analyze_sentiment", json={
            "content": "Skvělý den pro nové příležitosti! 😊"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "sentiment" in data
        assert "confidence" in data
    
    def test_engagement_prediction(self):
        """Test predikce engagement."""
        response = self.client.post("/predict_engagement", json={
            "content": "Zajímavý příspěvek o technologiích #tech #innovation",
            "platform": "linkedin"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "engagement_score" in data
        assert "predicted_likes" in data
    
    def test_platform_comparison(self):
        """Test porovnání platforem."""
        response = self.client.post("/compare_platforms", json={
            "content": "Univerzální obsah pro testování napříč platformami"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "best_platform" in data
        assert "platform_rankings" in data

class TestABTesting(TestSetup):
    """Testy pro A/B testování."""
    
    def test_create_ab_test(self):
        """Test vytvoření A/B testu."""
        response = self.client.post("/ab_tests", json={
            "user_id": "test_user",
            "test_name": "Test optimalizace",
            "platform": "linkedin",
            "original_content": "Původní obsah pro testování",
            "test_type": "optimization"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "test_id" in data
        assert "variant_a" in data
        assert "variant_b" in data
    
    def test_get_ab_tests(self):
        """Test získání seznamu A/B testů."""
        # Nejprve vytvoříme test
        create_response = self.client.post("/ab_tests", json={
            "user_id": "test_user_2",
            "test_name": "Test seznam",
            "platform": "twitter",
            "original_content": "Obsah pro seznam testů"
        })
        
        # Pak získáme seznam
        response = self.client.get("/ab_tests/test_user_2")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "tests" in data

class TestSecurity(TestSetup):
    """Testy pro bezpečnost."""
    
    def test_input_validation(self):
        """Test validace vstupů."""
        # Test příliš dlouhého vstupu
        long_content = "a" * 15000
        response = self.client.post("/generate_post", json={
            "topic": long_content,
            "platform": "linkedin",
            "tone": "professional"
        })
        
        # Mělo by být zamítnuto kvůli délce
        assert response.status_code in [400, 422]
    
    def test_invalid_platform(self):
        """Test neplatné platformy."""
        response = self.client.post("/generate_post", json={
            "topic": "Test téma",
            "platform": "invalid_platform",
            "tone": "professional"
        })
        
        assert response.status_code == 422
    
    def test_empty_content(self):
        """Test prázdného obsahu."""
        response = self.client.post("/optimize_content", json={
            "content": "",
            "platform": "linkedin"
        })
        
        assert response.status_code == 422

class TestRateLimiting(TestSetup):
    """Testy pro rate limiting."""
    
    def test_rate_limit_enforcement(self):
        """Test vynucování rate limitů."""
        # Simulace mnoha požadavků
        responses = []
        for i in range(70):  # Více než limit 60/min
            response = self.client.post("/generate_post", json={
                "topic": f"Test téma {i}",
                "platform": "linkedin",
                "tone": "professional"
            })
            responses.append(response.status_code)
        
        # Některé požadavky by měly být zamítnuty
        assert 429 in responses or 401 in responses  # Rate limit nebo auth error

class TestErrorHandling(TestSetup):
    """Testy pro zpracování chyb."""
    
    def test_malformed_json(self):
        """Test neplatného JSON."""
        response = self.client.post(
            "/generate_post",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422
    
    def test_missing_required_fields(self):
        """Test chybějících povinných polí."""
        response = self.client.post("/generate_post", json={
            "platform": "linkedin"
            # Chybí topic
        })
        
        assert response.status_code == 422
    
    def test_health_endpoint(self):
        """Test health check endpointu."""
        response = self.client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data

class TestPerformance(TestSetup):
    """Testy výkonu."""
    
    def test_response_time(self):
        """Test doby odezvy."""
        import time
        
        start_time = time.time()
        response = self.client.get("/")
        end_time = time.time()
        
        response_time = end_time - start_time
        
        assert response.status_code == 200
        assert response_time < 2.0  # Méně než 2 sekundy
    
    def test_concurrent_requests(self):
        """Test souběžných požadavků."""
        import threading
        
        results = []
        
        def make_request():
            response = self.client.get("/health")
            results.append(response.status_code)
        
        # Vytvoření 10 souběžných požadavků
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Čekání na dokončení
        for thread in threads:
            thread.join()
        
        # Všechny by měly být úspěšné
        assert all(status == 200 for status in results)

def run_tests():
    """Spustí všechny testy."""
    print("🧪 Spouštění testovací sady...")
    
    # Spuštění pytest
    pytest_args = [
        __file__,
        "-v",
        "--tb=short",
        "--color=yes"
    ]
    
    exit_code = pytest.main(pytest_args)
    
    if exit_code == 0:
        print("✅ Všechny testy prošly úspěšně!")
    else:
        print("❌ Některé testy selhaly.")
    
    return exit_code

if __name__ == "__main__":
    run_tests()

