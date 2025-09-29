"""
Autentifikační UI komponenty pro Streamlit aplikaci
"""

import streamlit as st
from typing import Dict, Optional
import hashlib
import time
from api_client import APIClient, handle_api_error

def hash_password(password: str) -> str:
    """Hashuje heslo pro lokální ukládání"""
    return hashlib.sha256(password.encode()).hexdigest()

def show_login_form(api_client: APIClient) -> bool:
    """Zobrazí přihlašovací formulář"""
    st.markdown("### 🔐 Přihlášení")
    
    with st.form("login_form"):
        email = st.text_input("📧 Email:", placeholder="vas.email@example.com")
        password = st.text_input("🔒 Heslo:", type="password")
        remember_me = st.checkbox("🔄 Zapamatovat si mě")
        
        col1, col2 = st.columns(2)
        
        with col1:
            login_submitted = st.form_submit_button("🚀 Přihlásit se", use_container_width=True)
        
        with col2:
            register_button = st.form_submit_button("📝 Registrovat se", use_container_width=True)
    
    if login_submitted and email and password:
        with st.spinner("🔍 Ověřuji přihlašovací údaje..."):
            # Pro demo účely - simulace přihlášení
            if email == "petr.sovadina9@gmail.com" and password == "demo123":
                st.session_state.authenticated = True
                st.session_state.user_email = email
                st.session_state.user_id = "petr_sovadina"
                st.session_state.access_token = "demo_token_" + str(int(time.time()))
                
                if remember_me:
                    st.session_state.remember_login = True
                
                st.success("✅ Úspěšně přihlášen!")
                time.sleep(1)
                st.rerun()
                return True
            else:
                st.error("❌ Neplatné přihlašovací údaje")
                return False
    
    if register_button:
        st.session_state.show_register = True
        st.rerun()
    
    return False

def show_register_form(api_client: APIClient) -> bool:
    """Zobrazí registrační formulář"""
    st.markdown("### 📝 Registrace")
    
    with st.form("register_form"):
        email = st.text_input("📧 Email:", placeholder="vas.email@example.com")
        password = st.text_input("🔒 Heslo:", type="password", help="Minimálně 8 znaků")
        confirm_password = st.text_input("🔒 Potvrzení hesla:", type="password")
        
        # Dodatečné informace
        full_name = st.text_input("👤 Celé jméno:", placeholder="Jan Novák")
        company = st.text_input("🏢 Společnost:", placeholder="Vaše společnost (volitelné)")
        
        terms_accepted = st.checkbox("✅ Souhlasím s podmínkami použití")
        
        col1, col2 = st.columns(2)
        
        with col1:
            register_submitted = st.form_submit_button("🚀 Registrovat se", use_container_width=True)
        
        with col2:
            back_to_login = st.form_submit_button("🔙 Zpět na přihlášení", use_container_width=True)
    
    if back_to_login:
        st.session_state.show_register = False
        st.rerun()
        return False
    
    if register_submitted:
        # Validace
        errors = []
        
        if not email or "@" not in email:
            errors.append("Neplatný email")
        
        if not password or len(password) < 8:
            errors.append("Heslo musí mít alespoň 8 znaků")
        
        if password != confirm_password:
            errors.append("Hesla se neshodují")
        
        if not terms_accepted:
            errors.append("Musíte souhlasit s podmínkami použití")
        
        if errors:
            for error in errors:
                st.error(f"❌ {error}")
            return False
        
        with st.spinner("📝 Vytvářím účet..."):
            # Pro demo účely - simulace registrace
            time.sleep(2)
            st.success("✅ Účet byl úspěšně vytvořen!")
            st.info("🔐 Nyní se můžete přihlásit pomocí svých údajů")
            
            st.session_state.show_register = False
            time.sleep(2)
            st.rerun()
            return True
    
    return False

def show_user_menu():
    """Zobrazí uživatelské menu v sidebaru"""
    if st.session_state.get("authenticated"):
        with st.sidebar:
            st.markdown("---")
            st.markdown("### 👤 Uživatelský účet")
            
            user_email = st.session_state.get("user_email", "Neznámý uživatel")
            st.write(f"**📧 Email:** {user_email}")
            st.write(f"**🆔 ID:** {st.session_state.get('user_id', 'N/A')}")
            
            # Status
            if st.session_state.get("access_token"):
                st.success("🟢 Přihlášen")
            else:
                st.warning("🟡 Částečně přihlášen")
            
            # Tlačítka
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("👤 Profil", use_container_width=True):
                    st.session_state.show_profile = True
            
            with col2:
                if st.button("🚪 Odhlásit", use_container_width=True):
                    logout_user()

def logout_user():
    """Odhlásí uživatele"""
    # Vymazání session state
    keys_to_remove = [
        "authenticated", "user_email", "user_id", "access_token",
        "remember_login", "show_profile", "show_register"
    ]
    
    for key in keys_to_remove:
        if key in st.session_state:
            del st.session_state[key]
    
    st.success("✅ Úspěšně odhlášen")
    time.sleep(1)
    st.rerun()

def show_profile_modal():
    """Zobrazí modal s profilem uživatele"""
    if st.session_state.get("show_profile"):
        st.markdown("### 👤 Uživatelský profil")
        
        with st.form("profile_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                email = st.text_input("📧 Email:", value=st.session_state.get("user_email", ""), disabled=True)
                full_name = st.text_input("👤 Celé jméno:", value="Petr Sovadina")
                company = st.text_input("🏢 Společnost:", value="AI Consultant")
            
            with col2:
                phone = st.text_input("📱 Telefon:", value="+420 123 456 789")
                language = st.selectbox("🌍 Jazyk:", ["Čeština", "English"], index=0)
                timezone = st.selectbox("🕒 Časové pásmo:", ["Europe/Prague", "UTC"], index=0)
            
            # Notifikační nastavení
            st.markdown("#### 📬 Notifikace")
            
            col1, col2 = st.columns(2)
            
            with col1:
                email_notifications = st.checkbox("📧 Email notifikace", value=True)
                push_notifications = st.checkbox("📱 Push notifikace", value=False)
            
            with col2:
                weekly_reports = st.checkbox("📊 Týdenní reporty", value=True)
                marketing_emails = st.checkbox("📈 Marketingové emaily", value=False)
            
            # Tlačítka
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.form_submit_button("💾 Uložit", use_container_width=True):
                    st.success("✅ Profil byl aktualizován!")
            
            with col2:
                if st.form_submit_button("🔒 Změnit heslo", use_container_width=True):
                    st.session_state.show_change_password = True
            
            with col3:
                if st.form_submit_button("❌ Zavřít", use_container_width=True):
                    st.session_state.show_profile = False
                    st.rerun()

def show_change_password_modal():
    """Zobrazí modal pro změnu hesla"""
    if st.session_state.get("show_change_password"):
        st.markdown("### 🔒 Změna hesla")
        
        with st.form("change_password_form"):
            current_password = st.text_input("🔒 Současné heslo:", type="password")
            new_password = st.text_input("🆕 Nové heslo:", type="password", help="Minimálně 8 znaků")
            confirm_new_password = st.text_input("✅ Potvrzení nového hesla:", type="password")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.form_submit_button("🔄 Změnit heslo", use_container_width=True):
                    if not current_password:
                        st.error("❌ Zadejte současné heslo")
                    elif len(new_password) < 8:
                        st.error("❌ Nové heslo musí mít alespoň 8 znaků")
                    elif new_password != confirm_new_password:
                        st.error("❌ Nová hesla se neshodují")
                    else:
                        st.success("✅ Heslo bylo úspěšně změněno!")
                        st.session_state.show_change_password = False
                        time.sleep(1)
                        st.rerun()
            
            with col2:
                if st.form_submit_button("❌ Zrušit", use_container_width=True):
                    st.session_state.show_change_password = False
                    st.rerun()

def require_authentication(api_client: APIClient) -> bool:
    """Vyžaduje autentifikaci pro přístup k aplikaci"""
    if not st.session_state.get("authenticated"):
        # Zobrazení přihlašovací stránky
        st.markdown("""
        <div style="text-align: center; padding: 2rem;">
            <h1>🤖 AI Social Media Assistant</h1>
            <p style="font-size: 1.2rem; color: #666;">
                Přihlaste se pro přístup k pokročilým AI nástrojům pro sociální sítě
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            # Zobrazení demo přihlašovacích údajů
            with st.expander("🔍 Demo přihlašovací údaje"):
                st.code("""
Email: petr.sovadina9@gmail.com
Heslo: demo123
                """)
            
            if st.session_state.get("show_register"):
                show_register_form(api_client)
            else:
                show_login_form(api_client)
        
        return False
    
    return True

def init_session_state():
    """Inicializuje session state pro autentifikaci"""
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    
    if "user_email" not in st.session_state:
        st.session_state.user_email = None
    
    if "access_token" not in st.session_state:
        st.session_state.access_token = None
    
    if "show_register" not in st.session_state:
        st.session_state.show_register = False
    
    if "show_profile" not in st.session_state:
        st.session_state.show_profile = False
    
    if "show_change_password" not in st.session_state:
        st.session_state.show_change_password = False

# Export hlavních funkcí
__all__ = [
    'show_login_form',
    'show_register_form', 
    'show_user_menu',
    'logout_user',
    'show_profile_modal',
    'show_change_password_modal',
    'require_authentication',
    'init_session_state'
]

