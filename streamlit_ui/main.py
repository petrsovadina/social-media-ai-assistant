"""
Streamlit UI pro AI Osobního Asistenta pro Sociální Sítě
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time

# Import vlastních modulů
from api_client import get_api_client, handle_api_error, show_api_status, get_cached_trending_topics
from auth_ui import require_authentication, show_user_menu, show_profile_modal, show_change_password_modal, init_session_state

# Konfigurace stránky
st.set_page_config(
    page_title="AI Social Media Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS styly pro lepší vzhled
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    
    .platform-card {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        transition: all 0.3s ease;
    }
    
    .platform-card:hover {
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        transform: translateY(-2px);
    }
    
    .success-message {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    
    .error-message {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    
    .sidebar-section {
        background: #f1f3f4;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Inicializace
init_session_state()
api_client = get_api_client()

def show_header():
    """Zobrazí hlavičku aplikace"""
    st.markdown('<h1 class="main-header">🤖 AI Osobní Asistent pro Sociální Sítě</h1>', unsafe_allow_html=True)
    
    # Kontrola připojení k API
    show_api_status(api_client)

def show_sidebar():
    """Zobrazí boční panel"""
    with st.sidebar:
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("### 🎛️ Navigace")
        
        page = st.selectbox(
            "Vyberte stránku:",
            [
                "🏠 Domů",
                "✍️ Generování Obsahu", 
                "📊 Analytics Dashboard",
                "🧪 A/B Testování",
                "⚙️ Nastavení"
            ]
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Uživatelské menu
        show_user_menu()
        
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("### 📈 Rychlé Statistiky")
        st.metric("Generované příspěvky", "42", "↗️ +5")
        st.metric("A/B testy", "8", "↗️ +2")
        st.metric("Úspěšnost", "87%", "↗️ +3%")
        st.markdown('</div>', unsafe_allow_html=True)
    
    return page

def show_home_page():
    """Zobrazí domovskou stránku"""
    st.markdown("## 🏠 Vítejte v AI Asistentovi pro Sociální Sítě!")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>🎯 Generování Obsahu</h3>
            <p>AI-powered tvorba příspěvků pro 7 sociálních platforem</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>📊 Pokročilé Analytics</h3>
            <p>Analýza sentimentu, predikce engagement a trendy</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>🧪 A/B Testování</h3>
            <p>Optimalizace obsahu pomocí datově řízených testů</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Přehled funkcí
    st.markdown("### 🌟 Klíčové Funkce")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **🎯 Multi-platformní Podpora:**
        - LinkedIn (profesionální obsah)
        - Twitter (krátké zprávy)  
        - Facebook (osobní obsah)
        - Instagram (vizuální obsah)
        - YouTube (video popisy)
        - TikTok (krátká videa)
        - Pinterest (vizuální piny)
        """)
        
        st.markdown("""
        **📊 Analytické Nástroje:**
        - Analýza sentimentu obsahu
        - Predikce engagement a dosahu
        - Porovnání výkonu platforem
        - Sledování trendů podle odvětví
        """)
    
    with col2:
        st.markdown("""
        **🧪 A/B Testování:**
        - Automatické generování variant
        - Sledování výkonnostních metrik
        - Statistické vyhodnocení
        - Poznatky a doporučení
        """)
        
        st.markdown("""
        **🔒 Bezpečnost:**
        - JWT autentifikace
        - Rate limiting
        - Input validace
        - Audit logging
        """)
    
    # Rychlé akce
    st.markdown("### ⚡ Rychlé Akce")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("✍️ Nový Příspěvek", use_container_width=True):
            st.session_state.page = "✍️ Generování Obsahu"
            st.rerun()
    
    with col2:
        if st.button("📊 Zobrazit Analytics", use_container_width=True):
            st.session_state.page = "📊 Analytics Dashboard"
            st.rerun()
    
    with col3:
        if st.button("🧪 Nový A/B Test", use_container_width=True):
            st.session_state.page = "🧪 A/B Testování"
            st.rerun()
    
    with col4:
        if st.button("⚙️ Nastavení", use_container_width=True):
            st.session_state.page = "⚙️ Nastavení"
            st.rerun()

def show_content_generation_page():
    """Zobrazí stránku pro generování obsahu"""
    st.markdown("## ✍️ Generování Obsahu")
    
    # Formulář pro generování
    with st.form("content_generation_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            topic = st.text_area(
                "📝 Téma příspěvku:",
                placeholder="Napište téma nebo popis obsahu, který chcete vytvořit...",
                height=100
            )
            
            platform = st.selectbox(
                "🌐 Platforma:",
                ["linkedin", "twitter", "facebook", "instagram", "youtube", "tiktok", "pinterest"],
                format_func=lambda x: {
                    "linkedin": "💼 LinkedIn",
                    "twitter": "🐦 Twitter", 
                    "facebook": "📘 Facebook",
                    "instagram": "📸 Instagram",
                    "youtube": "📺 YouTube",
                    "tiktok": "🎵 TikTok",
                    "pinterest": "📌 Pinterest"
                }[x]
            )
            
            tone = st.selectbox(
                "🎭 Tón komunikace:",
                ["professional", "casual", "friendly", "humorous", "inspirational"],
                format_func=lambda x: {
                    "professional": "👔 Profesionální",
                    "casual": "😊 Casualní",
                    "friendly": "🤝 Přátelský", 
                    "humorous": "😄 Humorný",
                    "inspirational": "✨ Inspirativní"
                }[x]
            )
        
        with col2:
            keywords = st.text_input(
                "🔑 Klíčová slova (oddělená čárkami):",
                placeholder="AI, marketing, automatizace"
            )
            
            target_audience = st.text_input(
                "🎯 Cílové publikum:",
                placeholder="Marketingoví profesionálové, podnikatelé"
            )
            
            max_length = st.slider(
                "📏 Maximální délka:",
                min_value=50,
                max_value=2000,
                value=500,
                step=50
            )
        
        submitted = st.form_submit_button("🚀 Generovat Příspěvek", use_container_width=True)
    
    if submitted and topic:
        with st.spinner("🤖 Generuji obsah..."):
            # Příprava dat pro API
            data = {
                "topic": topic,
                "platform": platform,
                "tone": tone,
                "max_length": max_length
            }
            
            if keywords:
                data["keywords"] = [k.strip() for k in keywords.split(",")]
            
            if target_audience:
                data["target_audience"] = target_audience
            
            # Volání API
            result = api_client.generate_post(data)
            
            if handle_api_error(result, "Generování obsahu"):
                st.success("✅ Příspěvek byl úspěšně vygenerován!")
                
                # Zobrazení výsledku
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown("### 📝 Vygenerovaný Obsah")
                    generated_content = result.get("post_text", result.get("content", ""))
                    st.text_area(
                        "Obsah:",
                        value=generated_content,
                        height=200,
                        key="generated_content"
                    )
                    
                    hashtags = result.get("hashtags", result.get("suggested_hashtags", []))
                    if hashtags:
                        st.markdown("**Hashtags:**")
                        st.write(" ".join([f"#{tag}" for tag in hashtags]))
                
                with col2:
                    st.markdown("### 📊 Informace")
                    st.metric("Platforma", platform.title())
                    st.metric("Délka", f"{len(generated_content)} znaků")
                    st.metric("Tón", tone.title())
                    
                    # Tlačítka pro další akce
                    if st.button("🔧 Optimalizovat", use_container_width=True):
                        st.session_state.content_to_optimize = generated_content
                        st.session_state.optimize_platform = platform
                    
                    if st.button("🧪 Vytvořit A/B Test", use_container_width=True):
                        st.session_state.ab_test_content = generated_content
                        st.session_state.ab_test_platform = platform
                
                # Analýza sentimentu
                if st.button("📊 Analyzovat Sentiment"):
                    with st.spinner("Analyzuji sentiment..."):
                        sentiment_result = api_client.analyze_sentiment(generated_content)
                        
                        if handle_api_error(sentiment_result, "Analýza sentimentu"):
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                sentiment = sentiment_result.get("sentiment", "neutral")
                                confidence = sentiment_result.get("confidence", 0)
                                st.metric(
                                    "Sentiment", 
                                    sentiment.title(),
                                    f"{confidence:.1%} jistota"
                                )
                            
                            with col2:
                                emotions = sentiment_result.get("emotions", {})
                                if emotions:
                                    dominant_emotion = max(emotions.items(), key=lambda x: x[1])
                                    st.metric("Dominantní Emoce", dominant_emotion[0].title(), f"{dominant_emotion[1]:.1%}")
                            
                            with col3:
                                tone_analysis = sentiment_result.get("tone_analysis", {})
                                if tone_analysis:
                                    st.metric("Tón Analýza", "Detekován", "✅")
                
                # Predikce engagement
                if st.button("🎯 Predikovat Engagement"):
                    with st.spinner("Počítám predikci..."):
                        engagement_result = api_client.predict_engagement(generated_content, platform)
                        
                        if handle_api_error(engagement_result, "Predikce engagement"):
                            col1, col2, col3, col4 = st.columns(4)
                            
                            with col1:
                                score = engagement_result.get("engagement_score", 0)
                                st.metric("Engagement Score", f"{score:.1f}/10")
                            
                            with col2:
                                likes = engagement_result.get("predicted_likes", 0)
                                st.metric("Očekávané Liky", f"{likes:,}")
                            
                            with col3:
                                comments = engagement_result.get("predicted_comments", 0)
                                st.metric("Komentáře", f"{comments:,}")
                            
                            with col4:
                                shares = engagement_result.get("predicted_shares", 0)
                                st.metric("Sdílení", f"{shares:,}")
    
    # Optimalizace obsahu (pokud je nastavena v session state)
    if st.session_state.get("content_to_optimize"):
        st.markdown("---")
        st.markdown("### 🔧 Optimalizace Obsahu")
        
        content_to_optimize = st.text_area(
            "Obsah k optimalizaci:",
            value=st.session_state.content_to_optimize,
            height=100
        )
        
        optimization_goals = st.multiselect(
            "Cíle optimalizace:",
            ["engagement", "reach", "conversions", "brand_awareness"],
            default=["engagement"],
            format_func=lambda x: {
                "engagement": "📈 Engagement",
                "reach": "🌐 Dosah",
                "conversions": "💰 Konverze", 
                "brand_awareness": "🏷️ Povědomí o značce"
            }[x]
        )
        
        if st.button("🚀 Optimalizovat Obsah"):
            with st.spinner("🔧 Optimalizuji..."):
                optimize_data = {
                    "content": content_to_optimize,
                    "platform": st.session_state.get("optimize_platform", "linkedin"),
                    "optimization_goals": optimization_goals
                }
                
                optimize_result = api_client.optimize_content(optimize_data)
                
                if handle_api_error(optimize_result, "Optimalizace obsahu"):
                    st.success("✅ Obsah byl optimalizován!")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("#### 📝 Původní Obsah")
                        st.text_area("", value=content_to_optimize, height=150, disabled=True)
                    
                    with col2:
                        st.markdown("#### ✨ Optimalizovaný Obsah")
                        optimized_content = optimize_result.get("optimized_content", "")
                        st.text_area("", value=optimized_content, height=150, disabled=True)
                    
                    # Doporučení
                    improvements = optimize_result.get("improvements", [])
                    if improvements:
                        st.markdown("#### 💡 Doporučení pro Zlepšení")
                        for improvement in improvements:
                            st.write(f"• {improvement}")
        
        if st.button("❌ Zrušit Optimalizaci"):
            del st.session_state.content_to_optimize
            if "optimize_platform" in st.session_state:
                del st.session_state.optimize_platform
            st.rerun()

def show_analytics_dashboard():
    """Zobrazí analytics dashboard"""
    st.markdown("## 📊 Analytics Dashboard")
    
    # Tabs pro různé typy analýz
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Přehled", "💭 Sentiment", "🎯 Engagement", "📊 Trendy"])
    
    with tab1:
        st.markdown("### 📈 Celkový Přehled")
        
        # Metriky
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Celkem Příspěvků", "156", "↗️ +12")
        
        with col2:
            st.metric("Průměrný Engagement", "4.2%", "↗️ +0.3%")
        
        with col3:
            st.metric("Nejlepší Platforma", "LinkedIn", "📈")
        
        with col4:
            st.metric("A/B Testy", "23", "↗️ +5")
        
        # Graf výkonu platforem
        st.markdown("### 🌐 Výkon podle Platforem")
        
        # Simulovaná data pro demo
        platform_data = {
            "Platforma": ["LinkedIn", "Twitter", "Facebook", "Instagram", "YouTube", "TikTok", "Pinterest"],
            "Příspěvky": [45, 32, 28, 25, 15, 8, 3],
            "Engagement": [5.2, 3.8, 4.1, 6.3, 2.9, 8.1, 3.2],
            "Dosah": [12500, 8900, 11200, 15600, 5400, 22100, 2800]
        }
        
        df_platforms = pd.DataFrame(platform_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig_posts = px.bar(
                df_platforms, 
                x="Platforma", 
                y="Příspěvky",
                title="Počet Příspěvků podle Platforem",
                color="Příspěvky",
                color_continuous_scale="viridis"
            )
            st.plotly_chart(fig_posts, use_container_width=True)
        
        with col2:
            fig_engagement = px.scatter(
                df_platforms,
                x="Dosah",
                y="Engagement", 
                size="Příspěvky",
                color="Platforma",
                title="Engagement vs Dosah",
                hover_name="Platforma"
            )
            st.plotly_chart(fig_engagement, use_container_width=True)
    
    with tab2:
        st.markdown("### 💭 Analýza Sentimentu")
        
        # Formulář pro analýzu sentimentu
        content_to_analyze = st.text_area(
            "Zadejte text pro analýzu:",
            placeholder="Vložte text, který chcete analyzovat...",
            height=100
        )
        
        if st.button("🔍 Analyzovat Sentiment") and content_to_analyze:
            with st.spinner("Analyzuji..."):
                result = api_client.analyze_sentiment(content_to_analyze)
                
                if "error" not in result:
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        sentiment = result.get("sentiment", "neutral")
                        confidence = result.get("confidence", 0)
                        
                        # Barva podle sentimentu
                        color = {"positive": "green", "negative": "red", "neutral": "gray"}.get(sentiment, "gray")
                        
                        st.markdown(f"""
                        <div style="text-align: center; padding: 20px; border: 2px solid {color}; border-radius: 10px;">
                            <h3 style="color: {color};">{sentiment.upper()}</h3>
                            <p>Jistota: {confidence:.1%}</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        emotions = result.get("emotions", {})
                        if emotions:
                            st.markdown("**Detekované Emoce:**")
                            for emotion, score in emotions.items():
                                st.progress(score, text=f"{emotion.title()}: {score:.1%}")
                    
                    with col3:
                        recommendations = result.get("recommendations", [])
                        if recommendations:
                            st.markdown("**Doporučení:**")
                            for rec in recommendations:
                                st.write(f"• {rec}")
        
        # Historie analýz (simulovaná data)
        st.markdown("### 📊 Historie Analýz")
        
        sentiment_history = {
            "Datum": pd.date_range(start="2024-01-01", periods=30, freq="D"),
            "Positive": [0.6 + 0.3 * (i % 3) / 3 for i in range(30)],
            "Neutral": [0.3 + 0.2 * (i % 2) / 2 for i in range(30)], 
            "Negative": [0.1 + 0.1 * (i % 4) / 4 for i in range(30)]
        }
        
        df_sentiment = pd.DataFrame(sentiment_history)
        
        fig_sentiment_trend = go.Figure()
        fig_sentiment_trend.add_trace(go.Scatter(x=df_sentiment["Datum"], y=df_sentiment["Positive"], name="Pozitivní", line=dict(color="green")))
        fig_sentiment_trend.add_trace(go.Scatter(x=df_sentiment["Datum"], y=df_sentiment["Neutral"], name="Neutrální", line=dict(color="gray")))
        fig_sentiment_trend.add_trace(go.Scatter(x=df_sentiment["Datum"], y=df_sentiment["Negative"], name="Negativní", line=dict(color="red")))
        
        fig_sentiment_trend.update_layout(title="Vývoj Sentimentu v Čase", xaxis_title="Datum", yaxis_title="Podíl")
        st.plotly_chart(fig_sentiment_trend, use_container_width=True)
    
    with tab3:
        st.markdown("### 🎯 Predikce Engagement")
        
        # Formulář pro predikci
        col1, col2 = st.columns(2)
        
        with col1:
            content_for_prediction = st.text_area(
                "Obsah pro predikci:",
                placeholder="Vložte obsah pro predikci engagement...",
                height=100
            )
        
        with col2:
            platform_for_prediction = st.selectbox(
                "Platforma:",
                ["linkedin", "twitter", "facebook", "instagram", "youtube", "tiktok", "pinterest"],
                format_func=lambda x: x.title()
            )
        
        if st.button("🔮 Predikovat Engagement") and content_for_prediction:
            with st.spinner("Počítám predikci..."):
                result = api_client.predict_engagement(content_for_prediction, platform_for_prediction)
                
                if "error" not in result:
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Engagement Score", f"{result.get('engagement_score', 0):.1f}/10")
                    
                    with col2:
                        st.metric("Očekávané Liky", f"{result.get('predicted_likes', 0):,}")
                    
                    with col3:
                        st.metric("Očekávané Komentáře", f"{result.get('predicted_comments', 0):,}")
                    
                    with col4:
                        st.metric("Očekávané Sdílení", f"{result.get('predicted_shares', 0):,}")
                    
                    # Doporučení pro zlepšení
                    improvements = result.get("improvement_suggestions", [])
                    if improvements:
                        st.markdown("### 💡 Doporučení pro Zlepšení")
                        for suggestion in improvements:
                            st.write(f"• {suggestion}")
    
    with tab4:
        st.markdown("### 📊 Aktuální Trendy")
        
        # Výběr odvětví pro trendy
        industry = st.selectbox(
            "Vyberte odvětví:",
            ["technology", "marketing", "healthcare", "finance", "education", "retail"],
            format_func=lambda x: {
                "technology": "💻 Technologie",
                "marketing": "📈 Marketing", 
                "healthcare": "🏥 Zdravotnictví",
                "finance": "💰 Finance",
                "education": "🎓 Vzdělávání",
                "retail": "🛍️ Maloobchod"
            }[x]
        )
        
        # Simulovaná data trendů
        st.markdown("### 🔥 Top Trendy")
        
        trends_data = {
            "technology": ["AI", "Machine Learning", "Cloud Computing", "Cybersecurity", "IoT"],
            "marketing": ["Content Marketing", "Social Media", "SEO", "Email Marketing", "Influencer Marketing"],
            "healthcare": ["Telemedicine", "Digital Health", "Personalized Medicine", "Mental Health", "Preventive Care"],
            "finance": ["Fintech", "Cryptocurrency", "Digital Banking", "Investment", "Insurance"],
            "education": ["E-learning", "EdTech", "Online Courses", "Digital Literacy", "Remote Learning"],
            "retail": ["E-commerce", "Omnichannel", "Customer Experience", "Sustainability", "Mobile Commerce"]
        }
        
        current_trends = trends_data.get(industry, [])
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🏆 Nejpopulárnější Témata:**")
            for i, trend in enumerate(current_trends[:5], 1):
                st.write(f"{i}. {trend}")
        
        with col2:
            # Graf popularity trendů
            trend_scores = [100 - i*10 for i in range(len(current_trends[:5]))]
            
            fig_trends = px.bar(
                x=current_trends[:5],
                y=trend_scores,
                title="Popularita Trendů",
                labels={"x": "Trend", "y": "Popularita"}
            )
            st.plotly_chart(fig_trends, use_container_width=True)

def show_ab_testing_page():
    """Zobrazí stránku A/B testování"""
    st.markdown("## 🧪 A/B Testování")
    
    tab1, tab2, tab3 = st.tabs(["🆕 Nový Test", "📊 Aktivní Testy", "📈 Výsledky"])
    
    with tab1:
        st.markdown("### 🆕 Vytvoření Nového A/B Testu")
        
        with st.form("ab_test_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                test_name = st.text_input(
                    "📝 Název testu:",
                    placeholder="Např. Test optimalizace LinkedIn příspěvku"
                )
                
                platform = st.selectbox(
                    "🌐 Platforma:",
                    ["linkedin", "twitter", "facebook", "instagram", "youtube", "tiktok", "pinterest"],
                    format_func=lambda x: x.title()
                )
                
                test_type = st.selectbox(
                    "🎯 Typ testu:",
                    ["optimization", "tone", "length", "cta", "hashtags", "structure"],
                    format_func=lambda x: {
                        "optimization": "🔧 Optimalizace",
                        "tone": "🎭 Tón komunikace",
                        "length": "📏 Délka obsahu", 
                        "cta": "📢 Call-to-Action",
                        "hashtags": "🏷️ Hashtags",
                        "structure": "🏗️ Struktura"
                    }[x]
                )
            
            with col2:
                original_content = st.text_area(
                    "📄 Původní obsah:",
                    placeholder="Vložte obsah, který chcete testovat...",
                    height=150
                )
            
            submitted = st.form_submit_button("🚀 Vytvořit A/B Test", use_container_width=True)
        
        if submitted and test_name and original_content:
            with st.spinner("🤖 Vytvářím A/B test..."):
                data = {
                    "user_id": st.session_state.user_id,
                    "test_name": test_name,
                    "platform": platform,
                    "original_content": original_content,
                    "test_type": test_type
                }
                
                result = api_client.create_ab_test(data)
                
                if "error" in result:
                    st.error(f"❌ Chyba při vytváření testu: {result['error']}")
                else:
                    st.success("✅ A/B test byl úspěšně vytvořen!")
                    
                    # Zobrazení variant
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("#### 🅰️ Varianta A (Původní)")
                        st.text_area("", value=result.get("variant_a", ""), height=100, disabled=True)
                    
                    with col2:
                        st.markdown("#### 🅱️ Varianta B (Optimalizovaná)")
                        st.text_area("", value=result.get("variant_b", ""), height=100, disabled=True)
                    
                    st.info(f"🆔 ID testu: {result.get('test_id', 'N/A')}")
    
    with tab2:
        st.markdown("### 📊 Aktivní A/B Testy")
        
        # Načtení aktivních testů
        if st.button("🔄 Obnovit Seznam"):
            with st.spinner("Načítám testy..."):
                tests_result = api_client.get_ab_tests(st.session_state.user_id)
                
                if "error" not in tests_result and tests_result.get("tests"):
                    st.session_state.ab_tests = tests_result["tests"]
                else:
                    st.session_state.ab_tests = []
        
        # Zobrazení testů
        if hasattr(st.session_state, 'ab_tests') and st.session_state.ab_tests:
            for test in st.session_state.ab_tests:
                with st.expander(f"🧪 {test.get('test_name', 'Neznámý test')} - {test.get('status', 'unknown').upper()}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write(f"**Platforma:** {test.get('platform', 'N/A').title()}")
                        st.write(f"**Status:** {test.get('status', 'N/A').title()}")
                    
                    with col2:
                        st.write(f"**Engagement A:** {test.get('variant_a_engagement', 0)}")
                        st.write(f"**Engagement B:** {test.get('variant_b_engagement', 0)}")
                    
                    with col3:
                        if test.get('winner'):
                            st.success(f"🏆 Vítěz: Varianta {test['winner'].upper()}")
                        else:
                            st.info("⏳ Test probíhá...")
        else:
            st.info("📭 Žádné aktivní A/B testy nenalezeny.")
    
    with tab3:
        st.markdown("### 📈 Výsledky A/B Testů")
        
        # Simulovaná data výsledků
        results_data = {
            "Test": ["LinkedIn CTA Test", "Twitter Hashtag Test", "Facebook Tone Test", "Instagram Length Test"],
            "Vítěz": ["B", "A", "B", "B"],
            "Zlepšení": ["+23%", "+8%", "+31%", "+15%"],
            "Confidence": [95, 87, 98, 92]
        }
        
        df_results = pd.DataFrame(results_data)
        
        # Tabulka výsledků
        st.dataframe(df_results, use_container_width=True)
        
        # Graf úspěšnosti
        success_data = {
            "Měsíc": ["Leden", "Únor", "Březen", "Duben", "Květen"],
            "Úspěšné Testy": [3, 5, 4, 7, 6],
            "Celkem Testů": [5, 8, 6, 9, 8]
        }
        
        df_success = pd.DataFrame(success_data)
        df_success["Úspěšnost %"] = (df_success["Úspěšné Testy"] / df_success["Celkem Testů"] * 100).round(1)
        
        fig_success = px.line(
            df_success,
            x="Měsíc",
            y="Úspěšnost %",
            title="Úspěšnost A/B Testů v Čase",
            markers=True
        )
        st.plotly_chart(fig_success, use_container_width=True)
        
        # Poznatky
        st.markdown("### 💡 Klíčové Poznatky")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **🎯 Nejúspěšnější Optimalizace:**
            - Call-to-Action změny (+23% engagement)
            - Tón komunikace (+31% engagement)
            - Délka obsahu (+15% engagement)
            """)
        
        with col2:
            st.markdown("""
            **📊 Statistiky:**
            - Průměrné zlepšení: +19%
            - Úspěšnost testů: 78%
            - Nejlepší platforma: Facebook
            """)

def show_settings_page():
    """Zobrazí stránku nastavení"""
    st.markdown("## ⚙️ Nastavení")
    
    tab1, tab2, tab3 = st.tabs(["👤 Profil", "🔧 Preference", "🔗 API"])
    
    with tab1:
        st.markdown("### 👤 Uživatelský Profil")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.text_input("📧 Email:", value="petr.sovadina9@gmail.com", disabled=True)
            st.text_input("👤 Jméno:", value="Petr Sovadina")
            st.text_input("🏢 Společnost:", value="AI Consultant")
        
        with col2:
            st.selectbox("🌍 Jazyk:", ["Čeština", "English"], index=0)
            st.selectbox("🕒 Časové pásmo:", ["Europe/Prague", "UTC"], index=0)
            st.checkbox("📧 Email notifikace", value=True)
        
        if st.button("💾 Uložit Profil", use_container_width=True):
            st.success("✅ Profil byl uložen!")
    
    with tab2:
        st.markdown("### 🔧 Preference Generování")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.selectbox(
                "🎭 Výchozí tón:",
                ["professional", "casual", "friendly", "humorous", "inspirational"],
                index=0
            )
            
            st.multiselect(
                "🌐 Preferované platformy:",
                ["linkedin", "twitter", "facebook", "instagram", "youtube", "tiktok", "pinterest"],
                default=["linkedin", "twitter", "facebook"]
            )
            
            st.text_input("🎯 Výchozí cílové publikum:", value="Profesionálové v IT")
        
        with col2:
            st.slider("📏 Výchozí délka příspěvků:", 100, 2000, 500)
            st.checkbox("🏷️ Automatické hashtags", value=True)
            st.checkbox("📊 Automatická analýza sentimentu", value=True)
        
        if st.button("💾 Uložit Preference", use_container_width=True):
            st.success("✅ Preference byly uloženy!")
    
    with tab3:
        st.markdown("### 🔗 API Konfigurace")
        
        st.text_input(
            "🔑 OpenAI API Klíč:",
            value="sk-..." if st.session_state.get("openai_key") else "",
            type="password",
            help="Váš OpenAI API klíč pro generování obsahu"
        )
        
        st.text_input(
            "🌐 API Base URL:",
            value=API_BASE_URL,
            help="URL adresa FastAPI serveru"
        )
        
        # Test připojení
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔍 Test Připojení"):
                if api_client.health_check():
                    st.success("✅ Připojení k API je funkční!")
                else:
                    st.error("❌ Nelze se připojit k API!")
        
        with col2:
            if st.button("💾 Uložit API Nastavení"):
                st.success("✅ API nastavení bylo uloženo!")
        
        # API statistiky
        st.markdown("### 📊 API Statistiky")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Požadavky Dnes", "47", "↗️ +12")
        
        with col2:
            st.metric("Úspěšnost", "98.3%", "↗️ +0.5%")
        
        with col3:
            st.metric("Průměrná Odezva", "1.2s", "↘️ -0.3s")
        
        with col4:
            st.metric("Rate Limit", "60/min", "📊")

def main():
    """Hlavní funkce aplikace"""
    # Kontrola autentifikace
    if not require_authentication(api_client):
        return
    
    show_header()
    
    # Sidebar navigace
    current_page = show_sidebar()
    
    # Zobrazení modálních oken
    show_profile_modal()
    show_change_password_modal()
    
    # Zobrazení stránek podle výběru
    if current_page == "🏠 Domů":
        show_home_page()
    elif current_page == "✍️ Generování Obsahu":
        show_content_generation_page()
    elif current_page == "📊 Analytics Dashboard":
        show_analytics_dashboard()
    elif current_page == "🧪 A/B Testování":
        show_ab_testing_page()
    elif current_page == "⚙️ Nastavení":
        show_settings_page()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; padding: 20px;'>"
        "🤖 AI Osobní Asistent pro Sociální Sítě v1.0.0 | "
        "Vytvořeno s ❤️ pro Petra Sovadinu"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()

