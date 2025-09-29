"""
Modul pro autentifikaci a zabezpečení AI asistenta
"""

import os
import jwt
import bcrypt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import Column, String, DateTime, Boolean, Integer
from pydantic import BaseModel

from models import Base
from database import get_db

# JWT konfigurace
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

class UserAuth(Base):
    """Model pro autentifikaci uživatelů."""
    
    __tablename__ = "user_auth"
    
    id = Column(String, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    failed_login_attempts = Column(Integer, default=0)
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class APIKey(Base):
    """Model pro API klíče."""
    
    __tablename__ = "api_keys"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    key_hash = Column(String, nullable=False)
    name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    last_used = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class RateLimitRecord(Base):
    """Model pro sledování rate limitů."""
    
    __tablename__ = "rate_limits"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    endpoint = Column(String, nullable=False)
    requests_count = Column(Integer, default=0)
    window_start = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

# Pydantic modely
class UserRegister(BaseModel):
    email: str
    password: str
    confirm_password: str

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None

class AuthManager:
    """Správce autentifikace a zabezpečení."""
    
    def __init__(self):
        """Inicializace auth manageru."""
        self.security = HTTPBearer()
    
    def hash_password(self, password: str) -> str:
        """Hashuje heslo pomocí bcrypt."""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """Ověří heslo proti hashi."""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    def create_access_token(self, data: Dict[str, Any], 
                          expires_delta: Optional[timedelta] = None) -> str:
        """Vytvoří JWT access token."""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    def create_refresh_token(self, data: Dict[str, Any]) -> str:
        """Vytvoří JWT refresh token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """Ověří a dekóduje JWT token."""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token vypršel",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Neplatný token",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    def register_user(self, db: Session, email: str, password: str, 
                     confirm_password: str) -> Dict[str, Any]:
        """Registruje nového uživatele."""
        
        # Validace
        if password != confirm_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Hesla se neshodují"
            )
        
        if len(password) < 8:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Heslo musí mít alespoň 8 znaků"
            )
        
        # Kontrola existence uživatele
        existing_user = db.query(UserAuth).filter(UserAuth.email == email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uživatel s tímto emailem již existuje"
            )
        
        # Vytvoření uživatele
        import uuid
        user_id = str(uuid.uuid4())
        password_hash = self.hash_password(password)
        
        user = UserAuth(
            id=user_id,
            email=email,
            password_hash=password_hash
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        return {
            "user_id": user.id,
            "email": user.email,
            "message": "Uživatel byl úspěšně registrován"
        }
    
    def login_user(self, db: Session, email: str, password: str) -> Token:
        """Přihlásí uživatele a vrátí tokeny."""
        
        # Najít uživatele
        user = db.query(UserAuth).filter(UserAuth.email == email).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Neplatné přihlašovací údaje"
            )
        
        # Kontrola rate limitu pro neúspěšné pokusy
        if user.failed_login_attempts >= 5:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Příliš mnoho neúspěšných pokusů. Zkuste to později."
            )
        
        # Ověření hesla
        if not self.verify_password(password, user.password_hash):
            user.failed_login_attempts += 1
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Neplatné přihlašovací údaje"
            )
        
        # Úspěšné přihlášení
        user.failed_login_attempts = 0
        user.last_login = datetime.utcnow()
        db.commit()
        
        # Vytvoření tokenů
        access_token = self.create_access_token(
            data={"sub": user.id, "email": user.email}
        )
        refresh_token = self.create_refresh_token(
            data={"sub": user.id, "email": user.email}
        )
        
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
    
    def refresh_access_token(self, refresh_token: str) -> Dict[str, str]:
        """Obnoví access token pomocí refresh tokenu."""
        
        payload = self.verify_token(refresh_token)
        
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Neplatný refresh token"
            )
        
        # Vytvoření nového access tokenu
        new_access_token = self.create_access_token(
            data={"sub": payload["sub"], "email": payload["email"]}
        )
        
        return {
            "access_token": new_access_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
    
    async def get_current_user(self, 
                             credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
                             db: Session = Depends(get_db)) -> UserAuth:
        """Získá aktuálního uživatele z tokenu."""
        
        token = credentials.credentials
        payload = self.verify_token(token)
        
        if payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Neplatný access token"
            )
        
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Neplatný token"
            )
        
        user = db.query(UserAuth).filter(UserAuth.id == user_id).first()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Uživatel nenalezen"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Neaktivní uživatel"
            )
        
        return user

class RateLimiter:
    """Rate limiter pro API endpointy."""
    
    def __init__(self, requests_per_minute: int = 60):
        """Inicializace rate limiteru."""
        self.requests_per_minute = requests_per_minute
        self.window_size = timedelta(minutes=1)
    
    def check_rate_limit(self, db: Session, user_id: str, endpoint: str) -> bool:
        """Kontroluje rate limit pro uživatele a endpoint."""
        
        now = datetime.utcnow()
        window_start = now - self.window_size
        
        # Najít nebo vytvořit záznam
        record = db.query(RateLimitRecord).filter(
            RateLimitRecord.user_id == user_id,
            RateLimitRecord.endpoint == endpoint,
            RateLimitRecord.window_start >= window_start
        ).first()
        
        if not record:
            # Vytvořit nový záznam
            import uuid
            record = RateLimitRecord(
                id=str(uuid.uuid4()),
                user_id=user_id,
                endpoint=endpoint,
                requests_count=1,
                window_start=now
            )
            db.add(record)
            db.commit()
            return True
        
        # Kontrola limitu
        if record.requests_count >= self.requests_per_minute:
            return False
        
        # Zvýšení počítadla
        record.requests_count += 1
        db.commit()
        return True
    
    def rate_limit_dependency(self, endpoint: str):
        """Dependency pro rate limiting."""
        def dependency(user: UserAuth = Depends(AuthManager().get_current_user),
                      db: Session = Depends(get_db)):
            if not self.check_rate_limit(db, user.id, endpoint):
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit překročen. Maximálně {self.requests_per_minute} požadavků za minutu."
                )
            return user
        return dependency

class SecurityValidator:
    """Validátor pro bezpečnostní kontroly."""
    
    @staticmethod
    def validate_input(text: str, max_length: int = 10000) -> str:
        """Validuje a sanitizuje vstupní text."""
        
        if not text or not text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Prázdný vstup není povolen"
            )
        
        # Kontrola délky
        if len(text) > max_length:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Text je příliš dlouhý. Maximálně {max_length} znaků."
            )
        
        # Základní sanitizace
        sanitized = text.strip()
        
        # Kontrola na potenciálně nebezpečný obsah
        dangerous_patterns = [
            '<script', '</script>', 'javascript:', 'data:text/html',
            'eval(', 'exec(', '__import__'
        ]
        
        text_lower = sanitized.lower()
        for pattern in dangerous_patterns:
            if pattern in text_lower:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Vstup obsahuje potenciálně nebezpečný obsah"
                )
        
        return sanitized
    
    @staticmethod
    def validate_platform(platform: str) -> str:
        """Validuje platformu."""
        allowed_platforms = [
            'linkedin', 'twitter', 'facebook', 'instagram', 
            'youtube', 'tiktok', 'pinterest'
        ]
        
        if platform.lower() not in allowed_platforms:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Nepodporovaná platforma. Povolené: {', '.join(allowed_platforms)}"
            )
        
        return platform.lower()

# Globální instance
auth_manager = AuthManager()
rate_limiter = RateLimiter()
security_validator = SecurityValidator()

