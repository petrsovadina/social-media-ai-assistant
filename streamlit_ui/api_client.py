"""
Pokročilý API klient pro komunikaci s FastAPI backendem
"""

import requests
import streamlit as st
from typing import Dict, List, Optional, Any
import json
import time
from datetime import datetime
import logging

# Nastavení loggingu
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class APIError(Exception):
    """Vlastní výjimka pro API chyby"""
    def __init__(self, message: str, status_code: int = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class APIClient:
    """Pokročilý klient pro komunikaci s FastAPI backendem"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": "Streamlit-UI/1.0.0"
        })
        
        # Timeout nastavení
        self.timeout = 30
        self.retry_count = 3
        self.retry_delay = 1
    
    def _get_headers(self) -> Dict[str, str]:
        """Získá hlavičky pro API požadavky včetně autentifikace"""
        headers = self.session.headers.copy()
        
        if st.session_state.get("access_token"):
            headers["Authorization"] = f"Bearer {st.session_state.access_token}"
        
        return headers
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Provede HTTP požadavek s error handlingem a retry logikou"""
        url = f"{self.base_url}{endpoint}"
        
        # Přidání headers
        kwargs.setdefault("headers", {}).update(self._get_headers())
        kwargs.setdefault("timeout", self.timeout)
        
        for attempt in range(self.retry_count):
            try:
                logger.info(f"API Request: {method} {url} (attempt {attempt + 1})")
                
                response = self.session.request(method, url, **kwargs)
                
                # Logování response
                logger.info(f"API Response: {response.status_code} for {method} {url}")
                
                # Zpracování response
                if response.status_code == 200:
                    try:
                        return response.json()
                    except json.JSONDecodeError:
                        return {"success": True, "message": "Request successful"}
                
                elif response.status_code == 401:
                    # Neautorizovaný přístup
                    st.session_state.authenticated = False
                    st.session_state.access_token = None
                    raise APIError("Neautorizovaný přístup. Přihlaste se znovu.", 401)
                
                elif response.status_code == 429:
                    # Rate limit
                    raise APIError("Příliš mnoho požadavků. Zkuste to později.", 429)
                
                elif response.status_code >= 400:
                    # Klientská nebo serverová chyba
                    try:
                        error_data = response.json()
                        error_message = error_data.get("detail", f"HTTP {response.status_code}")
                    except:
                        error_message = f"HTTP {response.status_code}"
                    
                    raise APIError(error_message, response.status_code)
                
            except requests.exceptions.ConnectionError:
                if attempt == self.retry_count - 1:
                    raise APIError("Nelze se připojit k API serveru. Zkontrolujte, zda běží.")
                time.sleep(self.retry_delay * (attempt + 1))
            
            except requests.exceptions.Timeout:
                if attempt == self.retry_count - 1:
                    raise APIError("Požadavek vypršel. Server neodpovídá.")
                time.sleep(self.retry_delay * (attempt + 1))
            
            except APIError:
                raise
            
            except Exception as e:
                if attempt == self.retry_count - 1:
                    raise APIError(f"Neočekávaná chyba: {str(e)}")
                time.sleep(self.retry_delay * (attempt + 1))
        
        raise APIError("Maximální počet pokusů překročen")
    
    def health_check(self) -> bool:
        """Zkontroluje stav API serveru"""
        try:
            result = self._make_request("GET", "/health")
            return result.get("status") == "healthy"
        except:
            return False
    
    def get_api_info(self) -> Dict[str, Any]:
        """Získá informace o API"""
        try:
            return self._make_request("GET", "/")
        except APIError as e:
            return {"error": e.message}
    
    # === CONTENT GENERATION ===
    
    def generate_post(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generuje příspěvek pro sociální sítě"""
        try:
            return self._make_request("POST", "/generate_post", json=data)
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def optimize_content(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Optimalizuje existující obsah"""
        try:
            return self._make_request("POST", "/optimize_content", json=data)
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def schedule_post(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Naplánuje příspěvek"""
        try:
            return self._make_request("POST", "/schedule_post", json=data)
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    # === ANALYTICS ===
    
    def analyze_sentiment(self, content: str) -> Dict[str, Any]:
        """Analyzuje sentiment obsahu"""
        try:
            return self._make_request("POST", "/analyze_sentiment", json={"content": content})
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def predict_engagement(self, content: str, platform: str) -> Dict[str, Any]:
        """Predikuje engagement pro obsah"""
        try:
            return self._make_request("POST", "/predict_engagement", json={
                "content": content,
                "platform": platform
            })
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def compare_platforms(self, content: str) -> Dict[str, Any]:
        """Porovná výkon obsahu napříč platformami"""
        try:
            return self._make_request("POST", "/compare_platforms", json={"content": content})
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def get_trending_topics(self, platform: str, industry: str = None) -> Dict[str, Any]:
        """Získá aktuální trendy"""
        try:
            data = {"platform": platform}
            if industry:
                data["industry"] = industry
            return self._make_request("POST", "/trending_topics", json=data)
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def analyze_user_history(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Analyzuje historii uživatele"""
        try:
            return self._make_request("POST", "/analyze_history", json={
                "user_id": user_id,
                "days": days
            })
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    # === A/B TESTING ===
    
    def create_ab_test(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Vytvoří nový A/B test"""
        try:
            return self._make_request("POST", "/ab_tests", json=data)
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def get_ab_tests(self, user_id: str, status: str = None) -> Dict[str, Any]:
        """Získá seznam A/B testů uživatele"""
        try:
            params = {}
            if status:
                params["status"] = status
            
            return self._make_request("GET", f"/ab_tests/{user_id}", params=params)
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def get_ab_test_details(self, test_id: str) -> Dict[str, Any]:
        """Získá detaily konkrétního A/B testu"""
        try:
            return self._make_request("GET", f"/ab_tests/details/{test_id}")
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def update_ab_test_metrics(self, test_id: str, variant: str, 
                              engagement: float, reach: int) -> Dict[str, Any]:
        """Aktualizuje metriky A/B testu"""
        try:
            return self._make_request("PUT", "/ab_tests/metrics", json={
                "test_id": test_id,
                "variant": variant,
                "engagement": engagement,
                "reach": reach
            })
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def complete_ab_test(self, test_id: str) -> Dict[str, Any]:
        """Dokončí A/B test"""
        try:
            return self._make_request("POST", f"/ab_tests/complete/{test_id}")
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def get_ab_test_insights(self, user_id: str) -> Dict[str, Any]:
        """Získá poznatky z A/B testů"""
        try:
            return self._make_request("GET", f"/ab_tests/insights/{user_id}")
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    # === USER MANAGEMENT ===
    
    def get_user_preferences(self, user_id: str) -> Dict[str, Any]:
        """Získá uživatelské preference"""
        try:
            return self._make_request("GET", f"/preferences/{user_id}")
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def update_user_preferences(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Aktualizuje uživatelské preference"""
        try:
            return self._make_request("POST", "/preferences", json=data)
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def get_posts(self, user_id: str, status: str = None, limit: int = 50) -> Dict[str, Any]:
        """Získá seznam příspěvků uživatele"""
        try:
            params = {"limit": limit}
            if status:
                params["status"] = status
            
            return self._make_request("GET", f"/posts/{user_id}", params=params)
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}
    
    def delete_post(self, post_id: str) -> Dict[str, Any]:
        """Smaže příspěvek"""
        try:
            return self._make_request("DELETE", f"/posts/{post_id}")
        except APIError as e:
            return {"error": e.message, "status_code": e.status_code}

# === UTILITY FUNCTIONS ===

@st.cache_data(ttl=300)  # Cache na 5 minut
def get_cached_api_info(base_url: str) -> Dict[str, Any]:
    """Cachovaná verze API info"""
    client = APIClient(base_url)
    return client.get_api_info()

@st.cache_data(ttl=600)  # Cache na 10 minut
def get_cached_trending_topics(base_url: str, platform: str, industry: str = None) -> Dict[str, Any]:
    """Cachovaná verze trending topics"""
    client = APIClient(base_url)
    return client.get_trending_topics(platform, industry)

def handle_api_error(error_dict: Dict[str, Any], context: str = ""):
    """Zpracuje API chybu a zobrazí uživateli"""
    if "error" in error_dict:
        error_message = error_dict["error"]
        status_code = error_dict.get("status_code")
        
        if status_code == 401:
            st.error("🔐 Neautorizovaný přístup. Přihlaste se znovu.")
            st.session_state.authenticated = False
        elif status_code == 429:
            st.warning("⏳ Příliš mnoho požadavků. Zkuste to za chvíli.")
        elif status_code >= 500:
            st.error(f"🔧 Serverová chyba: {error_message}")
        else:
            st.error(f"❌ {context}: {error_message}")
        
        return False
    return True

def show_api_status(api_client: APIClient):
    """Zobrazí status API připojení"""
    if api_client.health_check():
        st.success("✅ API server je dostupný")
        
        # Získání info o API
        api_info = get_cached_api_info(api_client.base_url)
        if "error" not in api_info:
            with st.expander("ℹ️ Informace o API"):
                st.json(api_info)
    else:
        st.error("❌ API server není dostupný")
        st.info("💡 Ujistěte se, že FastAPI server běží na http://localhost:8000")
        
        if st.button("🔄 Zkusit znovu"):
            st.rerun()

# Globální instance API klienta
@st.cache_resource
def get_api_client() -> APIClient:
    """Vytvoří a vrátí globální instanci API klienta"""
    return APIClient()

# Export hlavních funkcí
__all__ = [
    'APIClient',
    'APIError', 
    'get_api_client',
    'handle_api_error',
    'show_api_status',
    'get_cached_api_info',
    'get_cached_trending_topics'
]

