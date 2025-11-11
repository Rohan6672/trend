from __future__ import annotations

import uuid
import requests
from datetime import datetime, timezone
from textwrap import dedent
from typing import Any, Dict, List, Optional

import streamlit as st


Trend = Dict[str, Any]

# ===== API CONFIGURATION =====
API_BASE_URL = "http://localhost:8000"  # Change this to your backend URL
API_TIMEOUT = 300  # 5 minutes timeout for trend discovery

# ===== BASE TRENDS (Fallback/Demo Data) =====
BASE_TRENDS: List[Trend] = [
    {
        "id": "1",
        "name": "Glass Skin",
        "summary": "A dewy, luminous, and ultra-hydrated skincare aesthetic originating from Korean beauty, emphasizing translucent, poreless skin.",
        "viralityScore": 91,
        "category": "Skincare",
        "categories": ["Serums", "Primers", "Moisturizers"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Vogue Beauty", "Allure"],
        "views": "57M",
        "engagement": "4.2M",
        "keywords": ["hydration", "dewy", "poreless", "Korean beauty", "luminous", "translucent"],
        "hashtags": ["#GlassSkin", "#KBeauty", "#DewySkin", "#KoreanSkincare", "#Hydration"]
    },
    {
        "id": "2",
        "name": "Barrier Repair",
        "summary": "Focus on strengthening skin's natural protective barrier using ceramides, niacinamide, and gentle formulations.",
        "viralityScore": 87,
        "category": "Skincare",
        "categories": ["Moisturizers", "Serums", "Cleansers"],
        "sentiment": "Positive",
        "sources": ["Dermstore", "TikTok", "Into The Gloss"],
        "views": "42M",
        "engagement": "3.1M",
        "keywords": ["ceramides", "niacinamide", "gentle", "barrier", "protective", "sensitive skin"],
        "hashtags": ["#BarrierRepair", "#SkinBarrier", "#GentleSkincare", "#Ceramides", "#SensitiveSkin"]
    },
    {
        "id": "3",
        "name": "Latte Makeup",
        "summary": "Warm, creamy neutral tones inspired by coffee drinks, creating a soft and natural monochromatic look.",
        "viralityScore": 84,
        "category": "Makeup",
        "categories": ["Eyeshadow", "Lipstick", "Blush"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Elle Beauty", "Instagram"],
        "views": "38M",
        "engagement": "2.8M",
        "keywords": ["neutral", "warm tones", "brown", "monochromatic", "natural", "coffee"],
        "hashtags": ["#LatteMakeup", "#BrownMakeup", "#NeutralMakeup", "#MonochromaticMakeup", "#WarmTones"]
    },
    {
        "id": "4",
        "name": "Blush Hacking",
        "summary": "Strategic placement of blush extending to temples and nose bridge for a lifted, youthful appearance.",
        "viralityScore": 79,
        "category": "Makeup",
        "categories": ["Blush", "Bronzer", "Cream Makeup"],
        "sentiment": "Positive",
        "sources": ["TikTok", "YouTube", "Refinery29"],
        "views": "31M",
        "engagement": "2.3M",
        "keywords": ["blush placement", "lifted look", "youthful", "strategic", "contouring", "cream blush"],
        "hashtags": ["#BlushHacking", "#BlushPlacement", "#MakeupHacks", "#LiftedLook", "#CreamBlush"]
    },
    {
        "id": "5",
        "name": "Scalp Care",
        "summary": "Treating the scalp as skincare, using exfoliants, serums, and treatments for optimal hair health.",
        "viralityScore": 76,
        "category": "Hair",
        "categories": ["Scalp Treatments", "Hair Serums", "Exfoliants"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Byrdie", "Who What Wear"],
        "views": "28M",
        "engagement": "2.1M",
        "keywords": ["scalp health", "hair growth", "exfoliation", "scalp serum", "healthy hair", "scalp microbiome"],
        "hashtags": ["#ScalpCare", "#HealthyScalp", "#HairCareRoutine", "#ScalpTreatment", "#HairGrowth"]
    },
    {
        "id": "6",
        "name": "Hair Slugging",
        "summary": "Applying rich oils or masks to hair overnight, inspired by skincare slugging, for deep hydration and shine.",
        "viralityScore": 65,
        "category": "Hair",
        "categories": ["Hair Masks", "Hair Oils", "Deep Conditioning"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Allure", "Byrdie"],
        "views": "17M",
        "engagement": "1.2M",
        "keywords": ["overnight treatment", "hair oil", "deep conditioning", "hydration", "shine", "damaged hair"],
        "hashtags": ["#HairSlugging", "#HairMask", "#HairOil", "#OvernightTreatment", "#DeepConditioning"]
    },
    {
        "id": "7",
        "name": "Clean Fragrance",
        "summary": "Transparent ingredient lists, sustainable sourcing, and allergen-free formulas in perfumes and body care.",
        "viralityScore": 71,
        "category": "Fragrance",
        "categories": ["Perfume", "Body Mist", "Natural Fragrance"],
        "sentiment": "Positive",
        "sources": ["The Zoe Report", "Goop", "TikTok"],
        "views": "22M",
        "engagement": "1.6M",
        "keywords": ["clean beauty", "sustainable", "transparent", "allergen-free", "natural ingredients", "eco-friendly"],
        "hashtags": ["#CleanFragrance", "#NonToxicBeauty", "#SustainablePerfume", "#CleanBeauty", "#EcoFragrance"]
    },
    {
        "id": "8",
        "name": "Layered Scents",
        "summary": "Combining multiple fragrances to create personalized, unique scent profiles and extend longevity.",
        "viralityScore": 68,
        "category": "Fragrance",
        "categories": ["Perfume", "Body Spray", "Fragrance Oil"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Byrdie", "Fragrantica"],
        "views": "19M",
        "engagement": "1.4M",
        "keywords": ["layering", "personalized scent", "fragrance mixing", "unique", "longevity", "custom"],
        "hashtags": ["#FragranceLayering", "#ScentLayering", "#CustomScent", "#PerfumeLayering", "#UniqueFragrance"]
    },
    {
        "id": "9",
        "name": "Shower Steamers",
        "summary": "Aromatherapy tablets that dissolve in the shower, offering spa-like experiences with essential oils.",
        "viralityScore": 62,
        "category": "Bath & Body",
        "categories": ["Aromatherapy", "Shower Products", "Wellness"],
        "sentiment": "Positive",
        "sources": ["Amazon", "TikTok", "Target"],
        "views": "15M",
        "engagement": "1.1M",
        "keywords": ["aromatherapy", "essential oils", "spa experience", "shower ritual", "relaxation", "eucalyptus"],
        "hashtags": ["#ShowerSteamers", "#SelfCare", "#Aromatherapy", "#SpaAtHome", "#ShowerRitual"]
    },
    {
        "id": "10",
        "name": "Body Slugging",
        "summary": "Applying occlusive balms and oils to damp skin after showering to lock in moisture for ultra-hydrated skin.",
        "viralityScore": 70,
        "category": "Bath & Body",
        "categories": ["Body Lotion", "Body Oil", "Moisturizers"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Reddit", "Allure"],
        "views": "24M",
        "engagement": "1.8M",
        "keywords": ["moisture lock", "hydration", "occlusive", "body oil", "dry skin", "skin barrier"],
        "hashtags": ["#BodySlugging", "#BodyCare", "#Hydration", "#BodyOil", "#SkinBarrier"]
    },
    {
        "id": "11",
        "name": "Gua Sha Tools",
        "summary": "Traditional Chinese massage tools for facial sculpting, lymphatic drainage, and improved circulation.",
        "viralityScore": 74,
        "category": "Tools & Brushes",
        "categories": ["Facial Tools", "Massage Tools", "Skincare Devices"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Vogue", "Harper's Bazaar"],
        "views": "29M",
        "engagement": "2.0M",
        "keywords": ["facial massage", "lymphatic drainage", "sculpting", "circulation", "jade roller", "Chinese medicine"],
        "hashtags": ["#GuaSha", "#FacialMassage", "#LymphaticDrainage", "#FaceSculpting", "#SkincareTools"]
    },
    {
        "id": "12",
        "name": "LED Face Masks",
        "summary": "Light therapy devices using different wavelengths to target acne, anti-aging, and skin rejuvenation.",
        "viralityScore": 72,
        "category": "Tools & Brushes",
        "categories": ["Skincare Devices", "LED Therapy", "Anti-Aging Tools"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Dermstore", "Allure"],
        "views": "26M",
        "engagement": "1.9M",
        "keywords": ["LED therapy", "light therapy", "anti-aging", "acne treatment", "skin rejuvenation", "red light"],
        "hashtags": ["#LEDMask", "#LightTherapy", "#SkincareDevice", "#AntiAging", "#RedLightTherapy"]
    },
    {
        "id": "13",
        "name": "Grooming Balms",
        "summary": "Multi-purpose balms for beard care, skin hydration, and styling in one convenient product for men.",
        "viralityScore": 66,
        "category": "Men",
        "categories": ["Beard Care", "Men's Skincare", "Styling Products"],
        "sentiment": "Positive",
        "sources": ["GQ", "TikTok", "Men's Health"],
        "views": "18M",
        "engagement": "1.3M",
        "keywords": ["beard balm", "grooming", "men's skincare", "multi-use", "moisturizing", "styling"],
        "hashtags": ["#BeardCare", "#MensGrooming", "#GroomingBalm", "#BeardBalm", "#MensSkincare"]
    },
    {
        "id": "14",
        "name": "Skin Cycling for Men",
        "summary": "Simplified skincare routine rotation focusing on cleansing, treating, and recovery for men's skin health.",
        "viralityScore": 78,
        "category": "Men",
        "categories": ["Men's Skincare", "Serums", "Anti-Aging"],
        "sentiment": "Positive",
        "sources": ["TikTok", "GQ", "Dermstore"],
        "views": "32M",
        "engagement": "2.4M",
        "keywords": ["men's routine", "skin cycling", "simple skincare", "retinol", "recovery", "active ingredients"],
        "hashtags": ["#MensSkincare", "#SkinCycling", "#MensRoutine", "#GroomingRoutine", "#SkinHealth"]
    },
    {
        "id": "15",
        "name": "Beauty Advent Calendars",
        "summary": "Curated 12 or 24-day gift sets featuring mini luxury beauty products for holiday countdowns.",
        "viralityScore": 81,
        "category": "Gifts",
        "categories": ["Gift Sets", "Holiday", "Mini Products"],
        "sentiment": "Positive",
        "sources": ["Instagram", "TikTok", "Sephora"],
        "views": "35M",
        "engagement": "2.6M",
        "keywords": ["advent calendar", "holiday gifts", "luxury beauty", "gift set", "mini products", "countdown"],
        "hashtags": ["#BeautyAdvent", "#HolidayGifts", "#AdventCalendar", "#BeautyGifts", "#LuxuryBeauty"]
    },
    {
        "id": "16",
        "name": "Personalized Gift Sets",
        "summary": "Customizable beauty collections tailored to recipient preferences, skin types, and beauty goals.",
        "viralityScore": 75,
        "category": "Gifts",
        "categories": ["Gift Sets", "Custom Beauty", "Curated Collections"],
        "sentiment": "Positive",
        "sources": ["Sephora", "Instagram", "Pinterest"],
        "views": "27M",
        "engagement": "2.0M",
        "keywords": ["personalized", "custom gifts", "curated", "tailored", "gift set", "beauty box"],
        "hashtags": ["#PersonalizedGifts", "#CustomBeauty", "#GiftSet", "#BeautyGifts", "#CuratedBeauty"]
    },
    {
        "id": "17",
        "name": "Travel-Size Skincare",
        "summary": "TSA-friendly mini skincare essentials perfect for on-the-go routines and testing new products.",
        "viralityScore": 69,
        "category": "Mini Size",
        "categories": ["Travel Size", "Skincare Minis", "TSA-Friendly"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Travel + Leisure", "Sephora"],
        "views": "21M",
        "engagement": "1.5M",
        "keywords": ["travel size", "mini products", "TSA-friendly", "portable", "on-the-go", "trial size"],
        "hashtags": ["#TravelSize", "#MiniProducts", "#TravelBeauty", "#TSAFriendly", "#OnTheGo"]
    },
    {
        "id": "18",
        "name": "Mini Makeup Sets",
        "summary": "Compact makeup collections with travel-friendly sizes for touch-ups and trying new shades.",
        "viralityScore": 67,
        "category": "Mini Size",
        "categories": ["Mini Makeup", "Travel Size", "Makeup Sets"],
        "sentiment": "Positive",
        "sources": ["TikTok", "Sephora", "Ulta"],
        "views": "20M",
        "engagement": "1.4M",
        "keywords": ["mini makeup", "travel friendly", "compact", "touch-up", "portable", "trial size"],
        "hashtags": ["#MiniMakeup", "#TravelMakeup", "#MiniSet", "#CompactBeauty", "#PortableMakeup"]
    },
]

CATEGORIES = [
    "All",
    "Skincare",
    "Makeup",
    "Hair",
    "Fragrance",
    "Bath & Body",
    "Tools & Brushes",
    "Men",
    "Gifts",
    "Mini Size",
]


# ===== BACKEND API HELPER FUNCTIONS =====

def get_api_url() -> str:
    """Get the current API base URL from session state or default"""
    return st.session_state.get("api_base_url", API_BASE_URL)


def check_backend_health() -> bool:
    """Check if the backend API is reachable"""
    try:
        response = requests.get(f"{get_api_url()}/", timeout=5)
        return response.status_code == 200
    except Exception:
        return False


def search_trends_backend(query: str, limit: int = 20) -> Optional[List[Dict]]:
    """Search for trends in the backend database"""
    try:
        response = requests.get(
            f"{get_api_url()}/trends/search",
            params={"q": query, "limit": limit},
            timeout=10
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error searching backend: {str(e)}")
        return None


def discover_trends_backend(query: str, user_id: str, session_id: str) -> Optional[Dict]:
    """Call the backend /analysis/ endpoint to discover new trends"""
    try:
        payload = {
            "session_id": session_id,
            "user_id": user_id,
            "trend_query": query,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        response = requests.post(
            f"{get_api_url()}/analysis/",
            json=payload,
            timeout=API_TIMEOUT
        )

        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Backend error: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.Timeout:
        st.error("Request timed out. The trend discovery process is taking longer than expected.")
        return None
    except Exception as e:
        st.error(f"Error calling backend: {str(e)}")
        return None


def load_recent_trends_backend(limit: int = 50) -> Optional[List[Dict]]:
    """Load recent trends from backend"""
    try:
        response = requests.get(
            f"{get_api_url()}/trends/recent",
            params={"limit": limit},
            timeout=10
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error loading trends: {str(e)}")
        return None


def map_backend_trend_to_frontend(backend_trend: Dict) -> Trend:
    """
    Map backend trend format to simplified frontend format.
    Only includes: name, summary, category, keywords, hashtags
    """
    # Get category associations
    categories = backend_trend.get("category_associations", [])
    main_category = categories[0] if categories else "Trending"

    # Extract hashtags
    hashtags = backend_trend.get("hashtags", [])
    if isinstance(hashtags, str):
        hashtags = [tag.strip() for tag in hashtags.split(",") if tag.strip()]

    # Extract keywords
    keywords = backend_trend.get("keywords", [])
    if isinstance(keywords, str):
        keywords = [kw.strip() for kw in keywords.split(",") if kw.strip()]

    return {
        "id": backend_trend.get("id", str(uuid.uuid4())),
        "name": backend_trend.get("trend_name", "Unknown Trend"),
        "summary": backend_trend.get("trend_summary", backend_trend.get("trend_description", ""))[:500],
        "viralityScore": 85,  # Default score
        "category": main_category,
        "categories": categories[:5],
        "sentiment": "Positive",  # Default sentiment
        "sources": ["Backend AI Discovery", "Multi-Source Research"],
        "views": "N/A",
        "engagement": "N/A",
        "keywords": keywords[:10],
        "hashtags": hashtags[:8]
    }


def map_backend_response_to_trends(backend_response: Dict) -> List[Trend]:
    """
    Convert backend SephoraTrendsReport response to list of simplified frontend Trends
    """
    trends_list = []

    # Get the trends dictionary from response
    trends_dict = backend_response.get("trends", {})

    # Map category names from backend to frontend
    category_map = {
        "makeupTrends": "Makeup",
        "skincareTrends": "Skincare",
        "hairTrends": "Hair",
        "toolsBrushesTrends": "Tools & Brushes",
        "miniSizeTrends": "Mini Size",
        "menTrends": "Men",
        "giftsTrends": "Gifts",
        "fragranceTrends": "Fragrance",
        "bathBodyTrends": "Bath & Body"
    }

    # Process each category
    for backend_key, frontend_category in category_map.items():
        category_trends = trends_dict.get(backend_key, [])
        for trend_item in category_trends:
            mapped_trend = map_backend_trend_to_frontend(trend_item)
            # Override category with the category it came from
            mapped_trend["category"] = frontend_category
            trends_list.append(mapped_trend)

    return trends_list


# ===== SESSION STATE INITIALIZATION =====

def init_state() -> None:
    if "all_trends" not in st.session_state:
        st.session_state["all_trends"] = list(BASE_TRENDS)
    if "selected_trend" not in st.session_state:
        st.session_state["selected_trend"] = None
    if "pending_query" not in st.session_state:
        st.session_state["pending_query"] = ""
    if "web_search_loading" not in st.session_state:
        st.session_state["web_search_loading"] = False
    if "search_result" not in st.session_state:
        st.session_state["search_result"] = None
    if "user_id" not in st.session_state:
        st.session_state["user_id"] = str(uuid.uuid4())
    if "backend_connected" not in st.session_state:
        st.session_state["backend_connected"] = False
    if "backend_checked" not in st.session_state:
        st.session_state["backend_checked"] = False
    if "api_base_url" not in st.session_state:
        st.session_state["api_base_url"] = API_BASE_URL
    if "auto_loaded" not in st.session_state:
        st.session_state["auto_loaded"] = False

    # Auto-load trends from backend on first run
    if not st.session_state["auto_loaded"]:
        # Check backend connection
        if check_backend_health():
            st.session_state["backend_connected"] = True
            st.session_state["backend_checked"] = True

            # Auto-load recent trends from backend
            backend_trends = load_recent_trends_backend(limit=100)
            if backend_trends and len(backend_trends) > 0:
                mapped_trends = [map_backend_trend_to_frontend(t) for t in backend_trends]
                # Merge with base trends (avoid duplicates by name)
                existing_names = {t["name"] for t in st.session_state["all_trends"]}
                new_trends = [t for t in mapped_trends if t["name"] not in existing_names]

                if new_trends:
                    # Add backend trends to the beginning
                    st.session_state["all_trends"] = new_trends + st.session_state["all_trends"]

        st.session_state["auto_loaded"] = True


# ===== UI RENDERING FUNCTIONS =====

def render_header(active_view: str) -> None:
    st.markdown(
        dedent(
            f"""
            <div style="display:flex; flex-wrap:wrap; margin-bottom:1.5rem;">
                <div style="font-size:2rem; font-weight:700; margin-right:1rem;">Sephora Trends Dashboard</div>
                <div style="font-size:1rem; color:#666;">{active_view}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    st.caption(
        f"Last updated: {datetime.now(timezone.utc).astimezone().strftime('%b %d, %Y %I:%M %p %Z')}"
    )


def render_trend_card(trend: Trend) -> None:
    """Render a trend card with all fields"""

    # Card container with custom styling
    card_html = f"""
    <div style="
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 12px;
        padding: 24px;
        min-height: 200px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        transition: box-shadow 0.3s;
    ">
        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 16px;">
            <div style="flex: 1;">
                <h3 style="margin: 0 0 8px 0; font-size: 20px; font-weight: 600; color: #1a1a1a;">
                    {trend['name']}
                </h3>
                <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
                    <span style="
                        background: #f0f0f0;
                        padding: 4px 12px;
                        border-radius: 12px;
                        font-size: 12px;
                        color: #555;
                        font-weight: 500;
                    ">{trend.get('category', 'Trending')}</span>
                    <span style="
                        background: #e8f4f8;
                        padding: 4px 12px;
                        border-radius: 12px;
                        font-size: 12px;
                        color: #0066cc;
                        font-weight: 500;
                    ">{trend.get('sentiment', 'Positive')}</span>
                </div>
            </div>
            <div style="display: flex; align-items: center; gap: 6px; margin-left: 16px;">
                <span style="color: #ff69b4; font-size: 16px;">🔥</span>
                <span style="color: #ff69b4; font-size: 28px; font-weight: 700;">{trend.get('viralityScore', 0)}</span>
            </div>
        </div>
        <p style="color: #666; font-size: 14px; line-height: 1.6; margin: 0 0 16px 0;">
            {trend['summary']}
        </p>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)

    # Metrics row
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"**👁️ Views:** {trend.get('views', 'N/A')}")
    with col2:
        st.markdown(f"**❤️ Engagement:** {trend.get('engagement', 'N/A')}")
    with col3:
        st.markdown(f"**📊 Sentiment:** {trend.get('sentiment', 'N/A')}")

    st.markdown("")

    # Sources
    if trend.get("sources") and len(trend["sources"]) > 0:
        st.markdown("**📰 Sources:**")
        sources_html = '<div style="margin: 8px 0 16px 0; display: flex; flex-wrap: wrap; gap: 6px;">'
        for source in trend["sources"][:5]:
            sources_html += f'<span style="background: #fff4e6; padding: 6px 12px; border-radius: 12px; font-size: 12px; color: #d97706; font-weight: 500;">{source}</span>'
        sources_html += '</div>'
        st.markdown(sources_html, unsafe_allow_html=True)

    # Product categories tags
    if trend.get("categories") and len(trend["categories"]) > 0:
        st.markdown("**📦 Product Categories:**")
        tags_html = '<div style="margin: 8px 0 16px 0; display: flex; flex-wrap: wrap; gap: 6px;">'
        for cat in trend["categories"][:5]:
            tags_html += f'<span style="background: #e8f4f8; padding: 6px 12px; border-radius: 12px; font-size: 12px; color: #0066cc;">{cat}</span>'
        tags_html += '</div>'
        st.markdown(tags_html, unsafe_allow_html=True)

    # Keywords
    if trend.get("keywords") and len(trend["keywords"]) > 0:
        st.markdown("**🔑 Keywords:**")
        keywords_text = ", ".join(trend["keywords"][:10])
        st.markdown(f'<p style="color: #555; font-size: 13px; margin: 4px 0 16px 0;">{keywords_text}</p>', unsafe_allow_html=True)

    # Hashtags
    if trend.get("hashtags") and len(trend["hashtags"]) > 0:
        st.markdown("**#️⃣ Hashtags:**")
        hashtags_html = '<div style="margin: 8px 0; display: flex; flex-wrap: wrap; gap: 8px;">'
        for tag in trend["hashtags"][:8]:
            # Ensure hashtag starts with #
            display_tag = tag if tag.startswith("#") else f"#{tag}"
            hashtags_html += f'<span style="background: #fff0f5; padding: 6px 12px; border-radius: 12px; font-size: 12px; color: #d946a6; font-weight: 500;">{display_tag}</span>'
        hashtags_html += '</div>'
        st.markdown(hashtags_html, unsafe_allow_html=True)


def render_trends_view() -> None:
    render_header("Sephora Trend Discovery")
    trends = st.session_state["all_trends"]

    # Show auto-load status
    if st.session_state.get("backend_connected") and st.session_state.get("auto_loaded"):
        backend_count = len([t for t in trends if "Backend AI Discovery" in t.get("sources", [])])
        if backend_count > 0:
            st.info(f"✨ Auto-loaded {backend_count} trends from backend API | Total: {len(trends)} trends")

    # Category tabs using pills layout
    st.markdown("### Filter by Category")
    tab_cols = st.columns([1, 1, 1, 1, 1, 1, 1, 1, 1, 1])

    if "selected_category" not in st.session_state:
        st.session_state["selected_category"] = "All"

    for idx, cat in enumerate(CATEGORIES):
        with tab_cols[idx]:
            if st.button(cat, key=f"cat_{cat}", use_container_width=True):
                st.session_state["selected_category"] = cat

    selected_category = st.session_state["selected_category"]

    # Filter trends by category
    if selected_category == "All":
        filtered = trends
    else:
        filtered = [trend for trend in trends if trend.get("category") == selected_category]

    # Sort by virality score
    sorted_trends = sorted(filtered, key=lambda t: t.get("viralityScore", 0), reverse=True)

    # Header
    st.markdown("---")
    st.markdown(f"### {selected_category} Trends")
    st.markdown(f"<p style='color: #888; margin-bottom: 20px;'>{len(sorted_trends)} trends found</p>", unsafe_allow_html=True)

    # Render trends in 2-column grid
    if len(sorted_trends) == 0:
        st.info(f"No trends found in the {selected_category} category. Try discovering new trends!")
    else:
        num_trends = len(sorted_trends)
        rows = (num_trends + 1) // 2  # Calculate number of rows needed for 2 columns

        idx = 0
        for row in range(rows):
            cols = st.columns(2)
            for col_idx in range(2):
                if idx < num_trends:
                    with cols[col_idx]:
                        render_trend_card(sorted_trends[idx])
                        st.markdown("")  # Add spacing
                    idx += 1


def handle_search(query: str) -> None:
    query_lower = query.strip().lower()
    if not query_lower:
        st.warning("Please enter a trend name or description.")
        return

    st.session_state["pending_query"] = query
    st.session_state["web_search_loading"] = False

    # First, search in local trends
    match = next(
        (trend for trend in st.session_state["all_trends"] if trend["name"].lower() == query_lower),
        None,
    )

    if match:
        st.session_state["search_result"] = match
        st.success(f"✅ Found existing trend: {match['name']}")
    else:
        # Try backend search if connected
        if st.session_state.get("backend_connected"):
            backend_results = search_trends_backend(query)
            if backend_results and len(backend_results) > 0:
                # Map first result to frontend format
                mapped_trend = map_backend_trend_to_frontend(backend_results[0])
                st.session_state["search_result"] = mapped_trend
                st.success(f"✅ Found trend in backend database: {mapped_trend['name']}")
            else:
                st.session_state["search_result"] = None
                st.info("💡 Trend not found. Click 'Discover New Trends with AI' to search for this trend using AI.")
        else:
            st.session_state["search_result"] = None
            st.info("💡 Trend not found in local database. Connect to backend to use AI discovery.")


def handle_web_search() -> None:
    """Call backend AI to discover new trends"""
    query = st.session_state.get("pending_query")
    if not query:
        st.warning("Please enter a trend query.")
        return

    st.session_state["web_search_loading"] = True

    # Generate session ID for this discovery request
    session_id = str(uuid.uuid4())
    user_id = st.session_state["user_id"]

    # Show progress
    with st.spinner(f"🔍 Discovering trends for '{query}' using AI multi-agent system... This may take 2-3 minutes..."):
        backend_response = discover_trends_backend(query, user_id, session_id)

    st.session_state["web_search_loading"] = False

    if backend_response:
        # Map backend response to frontend trends
        new_trends = map_backend_response_to_trends(backend_response)

        if new_trends:
            # Add new trends to the beginning of the list
            for trend in reversed(new_trends):
                st.session_state["all_trends"].insert(0, trend)

            # Show summary
            st.success(f"✅ Discovered {len(new_trends)} new trends for '{query}'!")

            # Show report summary if available
            if backend_response.get("reportSummary"):
                with st.expander("📄 View AI Discovery Summary"):
                    st.info(backend_response["reportSummary"])

            # Set first trend as search result
            st.session_state["search_result"] = new_trends[0]

            # Show breakdown by category
            with st.expander("📊 View Discovery Breakdown"):
                st.write(f"**Total Trends Found:** {backend_response.get('totalTrendsFound', len(new_trends))}")
                st.write(f"**Discovery Date:** {backend_response.get('discoveryDate', 'N/A')}")
                st.write(f"**Session ID:** `{session_id}`")

                # Count trends by category
                category_counts = {}
                for trend in new_trends:
                    category = trend.get("category", "Unknown")
                    category_counts[category] = category_counts.get(category, 0) + 1

                st.write("**Trends by Category:**")
                for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
                    st.write(f"- {category}: {count}")
        else:
            st.warning("⚠️ No trends were discovered. Please try a different query.")
    else:
        st.error("❌ Failed to discover trends. Please check if the backend is running and try again.")


def render_discover_view() -> None:
    render_header("Trend Discovery")

    # Backend connection status
    if not st.session_state.get("backend_checked"):
        with st.spinner("Checking backend connection..."):
            st.session_state["backend_connected"] = check_backend_health()
            st.session_state["backend_checked"] = True

    # Connection status banner
    col1, col2 = st.columns([3, 1])
    with col1:
        if st.session_state.get("backend_connected"):
            st.success("✅ Connected to AI Backend")
        else:
            st.warning(f"⚠️ Backend not connected. To enable AI discovery, start the FastAPI backend at {get_api_url()}")
    with col2:
        if st.button("🔄 Reconnect", use_container_width=True):
            st.session_state["backend_checked"] = False
            st.rerun()

    st.markdown("---")

    st.write(
        "Search for emerging beauty trends or discover what's next in the industry using AI-powered research."
    )

    query = st.text_input(
        "Enter Trend Query",
        st.session_state.get("pending_query", ""),
        placeholder="e.g., 'clean beauty trends', 'Korean skincare', 'sustainable makeup'"
    )

    col1, col2 = st.columns([1, 1])
    with col1:
        search_clicked = st.button("🔍 Search Existing Trends", use_container_width=True)
    with col2:
        discover_clicked = st.button(
            "✨ Discover New Trends with AI",
            use_container_width=True,
            disabled=not st.session_state.get("backend_connected"),
            help="Requires backend connection" if not st.session_state.get("backend_connected") else "Use AI to discover trends"
        )

    if search_clicked and query:
        handle_search(query)

    if discover_clicked and query:
        handle_web_search()

    # Example queries
    st.markdown("---")
    st.markdown("**💡 Example Queries:**")
    examples = [
        "clean beauty trends 2024",
        "Korean skincare innovations",
        "sustainable makeup",
        "men's grooming",
        "hair slugging",
        "dopamine makeup"
    ]

    example_cols = st.columns(3)
    for idx, example in enumerate(examples):
        with example_cols[idx % 3]:
            if st.button(f"🔍 {example}", key=f"example_{idx}", use_container_width=True):
                st.session_state["pending_query"] = example
                st.rerun()

    # Show loading state
    if st.session_state.get("web_search_loading"):
        st.markdown("---")
        st.info("🤖 AI agents are researching trends across TikTok, Instagram, YouTube, Reddit, Vogue, Allure, and more...")

    # Show search result
    result = st.session_state.get("search_result")
    if result:
        st.markdown("---")
        st.subheader("🎯 Search Result")
        render_trend_card(result)


def render_settings_sidebar() -> None:
    """Render settings in sidebar"""
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⚙️ Settings")

    # Backend URL configuration
    current_url = st.session_state.get("api_base_url", API_BASE_URL)
    new_url = st.sidebar.text_input(
        "Backend URL",
        value=current_url,
        help="FastAPI backend URL"
    )

    if new_url != current_url:
        st.session_state["api_base_url"] = new_url
        st.session_state["backend_checked"] = False
        st.rerun()

    # Load backend trends button
    if st.session_state.get("backend_connected"):
        if st.sidebar.button("📥 Load Recent Trends from Backend"):
            with st.spinner("Loading trends from backend..."):
                backend_trends = load_recent_trends_backend(limit=100)
                if backend_trends:
                    mapped_trends = [map_backend_trend_to_frontend(t) for t in backend_trends]
                    # Merge with existing trends (avoid duplicates by name)
                    existing_names = {t["name"] for t in st.session_state["all_trends"]}
                    new_trends = [t for t in mapped_trends if t["name"] not in existing_names]
                    st.session_state["all_trends"].extend(new_trends)
                    st.sidebar.success(f"✅ Loaded {len(new_trends)} new trends!")
                else:
                    st.sidebar.info("No additional trends found in backend.")

    # Clear local trends
    if st.sidebar.button("🗑️ Clear All Trends"):
        st.session_state["all_trends"] = list(BASE_TRENDS)
        st.sidebar.success("✅ Trends cleared!")

    # Stats
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Dashboard Stats")
    st.sidebar.metric("Total Trends", len(st.session_state["all_trends"]))

    # Count by category
    category_counts = {}
    for trend in st.session_state["all_trends"]:
        cat = trend.get("category", "Unknown")
        category_counts[cat] = category_counts.get(cat, 0) + 1

    st.sidebar.write("**By Category:**")
    for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
        st.sidebar.write(f"• {cat}: {count}")


def main() -> None:
    st.set_page_config(
        page_title="Sephora Trends Dashboard",
        page_icon="✨",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    init_state()

    # Sephora branding in sidebar
    st.sidebar.markdown("""
        <div style="text-align: left; padding: 10px 0 20px 0;">
            <h1 style="font-size: 32px; font-weight: 700; color: #000; margin: 0; font-family: sans-serif;">SEPHORA</h1>
            <p style="font-size: 12px; color: #666; margin: 4px 0 0 0;">Trend Discovery Platform</p>
        </div>
    """, unsafe_allow_html=True)

    view = st.sidebar.radio(
        "Navigation",
        ("Sephora Trend Discovery", "Trend Discovery"),
        index=0
    )

    # Settings sidebar
    render_settings_sidebar()

    # Render selected view
    if view == "Sephora Trend Discovery":
        render_trends_view()
    else:
        render_discover_view()


if __name__ == "__main__":
    main()
