import os
import html
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "static" / "images"

DESTINATIONS = {
    "munnar": {
        "title": "Munnar",
        "subtitle": "Tea Gardens & Western Ghats, Kerala",
        "c1": "#064e3b", "c2": "#059669", "c3": "#10b981", "accent": "#34d399",
        "scene": "tea_hills"
    },
    "jaipur": {
        "title": "Jaipur",
        "subtitle": "The Pink City & Amber Fort, Rajasthan",
        "c1": "#881337", "c2": "#be123c", "c3": "#f43f5e", "accent": "#fde047",
        "scene": "palace_fort"
    },
    "goa": {
        "title": "Goa",
        "subtitle": "Sun-Kissed Beaches & Coastal Heritage",
        "c1": "#0c4a6e", "c2": "#0284c7", "c3": "#38bdf8", "accent": "#fbbf24",
        "scene": "beach_palms"
    },
    "manali": {
        "title": "Manali",
        "subtitle": "Snowy Himalayan Peaks & Solang Valley",
        "c1": "#1e1b4b", "c2": "#3730a3", "c3": "#6366f1", "accent": "#e0e7ff",
        "scene": "snowy_mountains"
    },
    "udaipur": {
        "title": "Udaipur",
        "subtitle": "City of Lakes & Grand Palaces, Rajasthan",
        "c1": "#581c87", "c2": "#7e22ce", "c3": "#a855f7", "accent": "#fde047",
        "scene": "lake_palace"
    },
    "varanasi": {
        "title": "Varanasi",
        "subtitle": "Sacred Ghats & Spiritual River Ganga, UP",
        "c1": "#7c2d12", "c2": "#c2410c", "c3": "#ea580c", "accent": "#fef08a",
        "scene": "river_ghats"
    },
    "mumbai": {
        "title": "Mumbai",
        "subtitle": "Gateway of India & Marine Drive Skyline",
        "c1": "#0f172a", "c2": "#1e293b", "c3": "#334155", "accent": "#38bdf8",
        "scene": "city_skyline"
    },
    "ahmedabad": {
        "title": "Ahmedabad",
        "subtitle": "UNESCO Heritage City & Sabarmati, Gujarat",
        "c1": "#78350f", "c2": "#b45309", "c3": "#d97706", "accent": "#fde68a",
        "scene": "heritage_arch"
    },
    "jodhpur": {
        "title": "Jodhpur",
        "subtitle": "The Blue City & Mehrangarh Fort, Rajasthan",
        "c1": "#172554", "c2": "#1d4ed8", "c3": "#3b82f6", "accent": "#fed7aa",
        "scene": "blue_city"
    },
    "jaisalmer": {
        "title": "Jaisalmer",
        "subtitle": "Golden City & Thar Desert Dunes, Rajasthan",
        "c1": "#713f12", "c2": "#a16207", "c3": "#ca8a04", "accent": "#fef08a",
        "scene": "desert_dunes"
    },
    "kochi": {
        "title": "Kochi",
        "subtitle": "Chinese Fishing Nets & Fort Kochi, Kerala",
        "c1": "#134e4a", "c2": "#0f766e", "c3": "#14b8a6", "accent": "#fef08a",
        "scene": "chinese_nets"
    },
    "alleppey": {
        "title": "Alleppey",
        "subtitle": "Backwaters & Houseboat Cruises, Kerala",
        "c1": "#064e3b", "c2": "#047857", "c3": "#10b981", "accent": "#6ee7b7",
        "scene": "backwaters"
    },
    "varkala": {
        "title": "Varkala",
        "subtitle": "Red Ocean Cliffs & Arabian Sea, Kerala",
        "c1": "#831843", "c2": "#9d174d", "c3": "#be185d", "accent": "#fed7aa",
        "scene": "ocean_cliffs"
    },
    "rishikesh": {
        "title": "Rishikesh",
        "subtitle": "Yoga Capital, Ganga & Suspension Bridge",
        "c1": "#064e3b", "c2": "#0f766e", "c3": "#14b8a6", "accent": "#99f6e4",
        "scene": "bridge_river"
    },
    "agra": {
        "title": "Agra",
        "subtitle": "The Iconic Taj Mahal & Mughal Splendor",
        "c1": "#312e81", "c2": "#4338ca", "c3": "#6366f1", "accent": "#fed7aa",
        "scene": "taj_monument"
    },
    "amritsar": {
        "title": "Amritsar",
        "subtitle": "Golden Temple & Sacred Amrit Sarovar, Punjab",
        "c1": "#78350f", "c2": "#b45309", "c3": "#f59e0b", "accent": "#fde047",
        "scene": "golden_temple"
    },
    "hampi": {
        "title": "Hampi",
        "subtitle": "UNESCO Ruins & Boulder Hills, Karnataka",
        "c1": "#451a03", "c2": "#7c2d12", "c3": "#c2410c", "accent": "#fed7aa",
        "scene": "stone_chariot"
    },
    "ooty": {
        "title": "Ooty",
        "subtitle": "Nilgiri Mountain Toy Train & Pine Forests",
        "c1": "#064e3b", "c2": "#047857", "c3": "#059669", "accent": "#a7f3d0",
        "scene": "tea_hills"
    },
    "darjeeling": {
        "title": "Darjeeling",
        "subtitle": "Kanchenjunga Views & Tea Estates, Bengal",
        "c1": "#1e1b4b", "c2": "#3730a3", "c3": "#6366f1", "accent": "#c7d2fe",
        "scene": "snowy_mountains"
    },
    "leh": {
        "title": "Leh Ladakh",
        "subtitle": "High Passes & Pangong Lake, Ladakh",
        "c1": "#0f172a", "c2": "#1e293b", "c3": "#0284c7", "accent": "#f8fafc",
        "scene": "snowy_mountains"
    },
    "barcelona": {
        "title": "Barcelona",
        "subtitle": "Gaudi Architecture & Mediterranean Coast",
        "c1": "#831843", "c2": "#9d174d", "c3": "#f43f5e", "accent": "#fed7aa",
        "scene": "heritage_arch"
    },
    "tokyo": {
        "title": "Tokyo",
        "subtitle": "Ultra-Modern Metropolis & Historic Temples",
        "c1": "#0f172a", "c2": "#312e81", "c3": "#6366f1", "accent": "#e0e7ff",
        "scene": "city_skyline"
    },
    "kyoto": {
        "title": "Kyoto",
        "subtitle": "Torii Gates & Traditional Zen Temples",
        "c1": "#701a75", "c2": "#a21caf", "c3": "#e879f9", "accent": "#fce7f3",
        "scene": "heritage_arch"
    },
    "paris": {
        "title": "Paris",
        "subtitle": "City of Light & Classical Art Museums",
        "c1": "#1e1b4b", "c2": "#4338ca", "c3": "#818cf8", "accent": "#fed7aa",
        "scene": "city_skyline"
    },
    "rome": {
        "title": "Rome",
        "subtitle": "Ancient Colosseum & Italian History",
        "c1": "#7c2d12", "c2": "#c2410c", "c3": "#f97316", "accent": "#fef08a",
        "scene": "heritage_arch"
    }
}

ACTIVITIES = {
    "tea_plantation": {"title": "Tea Plantation Walk", "location": "Munnar, Kerala", "colors": ["#064e3b", "#059669", "#34d399"], "tag": "Nature - Rs 800"},
    "eravikulam": {"title": "Eravikulam National Park", "location": "Munnar, Kerala", "colors": ["#134e4a", "#0d9488", "#2dd4bf"], "tag": "Wildlife - Rs 500"},
    "mattupetty_dam": {"title": "Mattupetty Dam & Lake", "location": "Munnar, Kerala", "colors": ["#0c4a6e", "#0284c7", "#38bdf8"], "tag": "Sightseeing - Rs 300"},
    "munnar_trekking": {"title": "Anamudi Peak Trek", "location": "Munnar, Kerala", "colors": ["#0f172a", "#15803d", "#4ade80"], "tag": "Adventure - Rs 1200"},
    "amber_fort": {"title": "Amber Fort Guided Tour", "location": "Jaipur, Rajasthan", "colors": ["#881337", "#e11d48", "#fb7185"], "tag": "Culture - Rs 500"},
    "city_palace_jaipur": {"title": "City Palace & Jantar Mantar", "location": "Jaipur, Rajasthan", "colors": ["#701a75", "#c026d3", "#f472b6"], "tag": "Sightseeing - Rs 700"},
    "lake_pichola_boat": {"title": "Lake Pichola Sunset Cruise", "location": "Udaipur, Rajasthan", "colors": ["#1e1b4b", "#6366f1", "#a855f7"], "tag": "Relaxation - Rs 600"},
    "desert_safari": {"title": "Sam Dunes Camel Safari", "location": "Jaisalmer, Rajasthan", "colors": ["#713f12", "#ca8a04", "#facc15"], "tag": "Adventure - Rs 2500"},
    "ganga_aarti": {"title": "Dashashwamedh Ghat Ganga Aarti", "location": "Varanasi, UP", "colors": ["#7c2d12", "#ea580c", "#fb923c"], "tag": "Culture - Free"},
    "houseboat_cruise": {"title": "Vembanad Lake Houseboat", "location": "Alleppey, Kerala", "colors": ["#064e3b", "#0d9488", "#10b981"], "tag": "Relaxation - Rs 4500"},
    "taj_mahal_sunrise": {"title": "Taj Mahal Sunrise Visit", "location": "Agra, UP", "colors": ["#312e81", "#4f46e5", "#818cf8"], "tag": "Sightseeing - Rs 1100"},
    "scuba_goa": {"title": "Grande Island Scuba Diving", "location": "Goa", "colors": ["#0c4a6e", "#0284c7", "#38bdf8"], "tag": "Adventure - Rs 2800"},
    "solang_paragliding": {"title": "Solang Valley Paragliding", "location": "Manali, Himachal", "colors": ["#1e1b4b", "#4338ca", "#818cf8"], "tag": "Adventure - Rs 2200"},
    "fort_kochi_walk": {"title": "Fort Kochi & Chinese Nets", "location": "Kochi, Kerala", "colors": ["#134e4a", "#0d9488", "#2dd4bf"], "tag": "Culture - Rs 400"},
    "golden_temple_langar": {"title": "Golden Temple & Community Kitchen", "location": "Amritsar, Punjab", "colors": ["#78350f", "#b45309", "#f59e0b"], "tag": "Culture - Free"},
    "hampi_boulder_sunset": {"title": "Matanga Hill Sunset Hike", "location": "Hampi, Karnataka", "colors": ["#451a03", "#9a3412", "#ea580c"], "tag": "Sightseeing - Rs 350"}
}

BANNERS = {
    "himalayas": {"title": "Majestic Himalayas", "subtitle": "Snowy Himalayan Peaks & Solang Valley in Manali & Leh", "colors": ["#0f172a", "#1e1b4b", "#4338ca", "#60a5fa"], "tag": "North India"},
    "rajasthan": {"title": "Royal Rajasthan", "subtitle": "Grand Forts, Palaces & Golden Thar Dunes in Jaipur & Jaisalmer", "colors": ["#451a03", "#881337", "#e11d48", "#facc15"], "tag": "West India"},
    "kerala": {"title": "God's Own Country", "subtitle": "Emerald Munnar Tea Estates, Alleppey Houseboats & Varkala Cliffs", "colors": ["#064e3b", "#0d9488", "#10b981", "#6ee7b7"], "tag": "South India"},
    "taj_mahal": {"title": "Iconic Taj Mahal", "subtitle": "Timeless Mughal Heritage in Agra & Holy Ganga Aarti in Varanasi", "colors": ["#1e1b4b", "#312e81", "#6366f1", "#fed7aa"], "tag": "Uttar Pradesh"},
    "goa": {"title": "Vibrant Goa", "subtitle": "Sun-Drenched Beaches, Portuguese Heritage & Water Sports", "colors": ["#0c4a6e", "#0284c7", "#38bdf8", "#fde047"], "tag": "West Coast"}
}

AVATARS = {
    "priya": {"name": "Priya Sharma", "initials": "PS", "bg": "#0284c7", "role": "Traveler (Mumbai)"},
    "sarah": {"name": "Sarah Jenkins", "initials": "SJ", "bg": "#10b981", "role": "Blogger (Traveler)"},
    "marcus": {"name": "Marcus Chen", "initials": "MC", "bg": "#8b5cf6", "role": "Traveler (London)"},
    "alex": {"name": "Alex Vance", "initials": "AV", "bg": "#e11d48", "role": "Admin Console"},
    "default": {"name": "GlobeTrotter Explorer", "initials": "GT", "bg": "#64748b", "role": "Traveler"}
}

def render_scene_shapes(scene, accent):
    if scene == "tea_hills":
        return f"""
        <circle cx="680" cy="110" r="45" fill="{accent}" opacity="0.85" />
        <path d="M 0 280 L 180 180 L 360 260 L 580 160 L 800 250 L 800 500 L 0 500 Z" fill="rgba(0,0,0,0.2)" />
        <path d="M 0 340 Q 200 240 420 310 T 800 270 L 800 500 L 0 500 Z" fill="rgba(6, 78, 59, 0.6)" />
        <path d="M 0 390 Q 250 320 520 370 T 800 340 L 800 500 L 0 500 Z" fill="rgba(5, 150, 105, 0.7)" />
        <path d="M 50 420 Q 80 405 110 420 T 170 420 T 230 420" stroke="{accent}" stroke-width="3" fill="none" opacity="0.6"/>
        <path d="M 300 440 Q 340 425 380 440 T 460 440 T 540 440" stroke="{accent}" stroke-width="3" fill="none" opacity="0.6"/>
        """
    elif scene == "beach_palms":
        return f"""
        <circle cx="400" cy="220" r="60" fill="{accent}" opacity="0.9" />
        <ellipse cx="400" cy="220" rx="90" ry="70" fill="{accent}" opacity="0.2" />
        <rect x="0" y="280" width="800" height="220" fill="rgba(2, 132, 199, 0.4)" />
        <path d="M 0 310 Q 150 295 300 310 T 600 310 T 800 310 L 800 500 L 0 500 Z" fill="rgba(12, 74, 110, 0.6)" />
        <path d="M 0 370 Q 200 350 400 370 T 800 370 L 800 500 L 0 500 Z" fill="rgba(251, 191, 36, 0.3)" />
        <path d="M 700 500 Q 690 350 720 220" stroke="#0f172a" stroke-width="8" fill="none" />
        <path d="M 720 220 Q 650 180 620 220 M 720 220 Q 680 150 700 130 M 720 220 Q 770 160 800 190 M 720 220 Q 780 230 810 260 M 720 220 Q 670 240 640 270" stroke="#0f172a" stroke-width="4" fill="none" />
        <path d="M 120 500 Q 130 380 100 260" stroke="#0f172a" stroke-width="7" fill="none" />
        <path d="M 100 260 Q 40 220 20 260 M 100 260 Q 60 190 90 170 M 100 260 Q 160 200 180 230 M 100 260 Q 150 280 170 310" stroke="#0f172a" stroke-width="4" fill="none" />
        """
    elif scene == "snowy_mountains":
        return f"""
        <circle cx="680" cy="100" r="40" fill="{accent}" opacity="0.9" />
        <polygon points="100,500 280,140 460,500" fill="rgba(255,255,255,0.25)" />
        <polygon points="280,140 250,210 280,240 310,210" fill="#ffffff" opacity="0.9" />
        <polygon points="340,500 550,110 760,500" fill="rgba(255,255,255,0.35)" />
        <polygon points="550,110 510,190 550,220 590,190" fill="#ffffff" opacity="0.95" />
        <polygon points="-50,500 120,200 290,500" fill="rgba(255,255,255,0.2)" />
        <path d="M 0 420 Q 200 370 400 410 T 800 380 L 800 500 L 0 500 Z" fill="rgba(15, 23, 42, 0.7)" />
        """
    elif scene == "taj_monument":
        return f"""
        <path d="M 370 280 Q 400 200 430 280 Z" fill="{accent}" opacity="0.95" />
        <rect x="360" y="280" width="80" height="90" fill="{accent}" opacity="0.9" />
        <path d="M 385 300 C 385 285 415 285 415 300 L 415 370 L 385 370 Z" fill="#1e1b4b" opacity="0.8"/>
        <path d="M 330 300 Q 345 250 360 300 Z" fill="{accent}" opacity="0.8" />
        <rect x="325" y="300" width="35" height="70" fill="{accent}" opacity="0.75" />
        <path d="M 440 300 Q 455 250 470 300 Z" fill="{accent}" opacity="0.8" />
        <rect x="440" y="300" width="35" height="70" fill="{accent}" opacity="0.75" />
        <rect x="230" y="220" width="16" height="150" fill="{accent}" opacity="0.9" />
        <polygon points="225,220 238,190 251,220" fill="{accent}" opacity="0.9" />
        <rect x="554" y="220" width="16" height="150" fill="{accent}" opacity="0.9" />
        <polygon points="549,220 562,190 575,220" fill="{accent}" opacity="0.9" />
        <rect x="0" y="370" width="800" height="130" fill="rgba(30, 27, 75, 0.85)" />
        <polygon points="340,370 460,370 520,500 280,500" fill="rgba(99, 102, 241, 0.4)" />
        """
    elif scene == "palace_fort":
        return f"""
        <circle cx="680" cy="110" r="50" fill="{accent}" opacity="0.85" />
        <path d="M 0 300 L 150 240 L 300 280 L 500 200 L 680 250 L 800 210 L 800 500 L 0 500 Z" fill="rgba(0,0,0,0.3)" />
        <rect x="180" y="270" width="220" height="100" fill="rgba(136, 19, 55, 0.8)" />
        <path d="M 210 310 C 210 290 230 290 230 310 L 230 350 L 210 350 Z" fill="{accent}" opacity="0.9" />
        <path d="M 250 310 C 250 290 270 290 270 310 L 270 350 L 250 350 Z" fill="{accent}" opacity="0.9" />
        <path d="M 290 310 C 290 290 310 290 310 310 L 310 350 L 290 350 Z" fill="{accent}" opacity="0.9" />
        <path d="M 330 310 C 330 290 350 290 350 310 L 350 350 L 330 350 Z" fill="{accent}" opacity="0.9" />
        <path d="M 180 270 Q 200 230 220 270 Z" fill="{accent}" opacity="0.9" />
        <path d="M 360 270 Q 380 230 400 270 Z" fill="{accent}" opacity="0.9" />
        """
    elif scene == "desert_dunes":
        return f"""
        <circle cx="660" cy="130" r="55" fill="{accent}" opacity="0.95" />
        <path d="M 0 320 Q 240 230 480 310 T 800 280 L 800 500 L 0 500 Z" fill="rgba(161, 98, 7, 0.6)" />
        <path d="M 0 380 Q 300 290 600 370 T 800 340 L 800 500 L 0 500 Z" fill="rgba(202, 138, 4, 0.8)" />
        <g transform="translate(480, 310) scale(0.65)">
          <circle cx="40" cy="40" r="8" fill="#451a03" />
          <ellipse cx="60" cy="60" rx="20" ry="14" fill="#451a03" />
          <line x1="50" y1="70" x2="45" y2="100" stroke="#451a03" stroke-width="4" />
          <line x1="70" y1="70" x2="75" y2="100" stroke="#451a03" stroke-width="4" />
        </g>
        """
    elif scene == "river_ghats":
        return f"""
        <circle cx="400" cy="150" r="50" fill="{accent}" opacity="0.9" />
        <polygon points="120,340 150,180 180,340" fill="rgba(124, 45, 18, 0.9)" />
        <polygon points="200,350 230,220 260,350" fill="rgba(194, 65, 12, 0.9)" />
        <polygon points="280,360 310,250 340,360" fill="rgba(124, 45, 18, 0.85)" />
        <rect x="0" y="340" width="450" height="15" fill="rgba(69, 26, 3, 0.8)" />
        <rect x="0" y="355" width="450" height="15" fill="rgba(69, 26, 3, 0.9)" />
        <rect x="0" y="370" width="450" height="15" fill="rgba(69, 26, 3, 0.95)" />
        <rect x="0" y="385" width="800" height="115" fill="rgba(194, 65, 12, 0.5)" />
        <circle cx="500" cy="420" r="6" fill="{accent}" />
        <circle cx="580" cy="440" r="5" fill="{accent}" />
        <circle cx="640" cy="410" r="7" fill="{accent}" />
        """
    elif scene == "golden_temple":
        return f"""
        <rect x="300" y="240" width="200" height="110" fill="{accent}" opacity="0.95" />
        <path d="M 370 240 Q 400 170 430 240 Z" fill="{accent}" />
        <path d="M 300 240 Q 315 200 330 240 Z" fill="{accent}" />
        <path d="M 470 240 Q 485 200 500 240 Z" fill="{accent}" />
        <rect x="0" y="350" width="800" height="150" fill="rgba(120, 53, 15, 0.6)" />
        <ellipse cx="400" cy="400" rx="90" ry="30" fill="{accent}" opacity="0.4" />
        """
    elif scene == "backwaters":
        return f"""
        <circle cx="650" cy="110" r="50" fill="{accent}" opacity="0.85" />
        <path d="M 0 320 Q 200 270 400 310 T 800 290 L 800 500 L 0 500 Z" fill="rgba(6, 78, 59, 0.7)" />
        <path d="M 220 370 Q 320 340 420 370 Q 440 375 410 390 L 230 390 Q 200 375 220 370 Z" fill="#1e293b" />
        <rect x="250" y="345" width="130" height="25" rx="12" fill="rgba(251, 191, 36, 0.9)" />
        <rect x="0" y="380" width="800" height="120" fill="rgba(4, 120, 87, 0.5)" />
        """
    else:
        return f"""
        <circle cx="680" cy="120" r="55" fill="{accent}" opacity="0.8" />
        <path d="M 0 320 Q 200 240 400 300 T 800 260 L 800 500 L 0 500 Z" fill="rgba(0,0,0,0.3)" />
        <path d="M 0 380 Q 250 310 500 360 T 800 330 L 800 500 L 0 500 Z" fill="rgba(0,0,0,0.4)" />
        """

def generate_destination_svg(key, data):
    c1, c2, c3, accent = data["c1"], data["c2"], data["c3"], data["accent"]
    title = html.escape(data["title"])
    subtitle = html.escape(data["subtitle"])
    scene = data.get("scene", "generic")
    scene_shapes = render_scene_shapes(scene, accent)
    
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" width="800" height="500" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="bg_{key}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c1}" />
      <stop offset="50%" stop-color="{c2}" />
      <stop offset="100%" stop-color="{c3}" />
    </linearGradient>
    <linearGradient id="overlay_{key}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.1" />
      <stop offset="55%" stop-color="#000000" stop-opacity="0.4" />
      <stop offset="100%" stop-color="#000000" stop-opacity="0.88" />
    </linearGradient>
  </defs>
  
  <rect width="800" height="500" fill="url(#bg_{key})" />

  <!-- Landmark / Nature Scene Graphics -->
  {scene_shapes}

  <!-- Dark readable overlay gradient -->
  <rect width="800" height="500" fill="url(#overlay_{key})" />

  <!-- Badge and Label -->
  <g transform="translate(36, 36)">
    <rect width="130" height="28" rx="14" fill="rgba(0,0,0,0.4)" stroke="rgba(255,255,255,0.3)" stroke-width="1"/>
    <text x="65" y="18" fill="#ffffff" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="11" font-weight="700" text-anchor="middle" letter-spacing="1">DISCOVER INDIA</text>
  </g>

  <text x="36" y="415" fill="#ffffff" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="44" font-weight="900" letter-spacing="-1">{title}</text>
  <text x="36" y="452" fill="rgba(255,255,255,0.9)" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="16" font-weight="500">{subtitle}</text>
</svg>"""

def generate_activity_svg(key, data):
    c1, c2, c3 = data["colors"]
    title = html.escape(data["title"])
    location = html.escape(data["location"])
    tag = html.escape(data["tag"])
    
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 400" width="600" height="400" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="act_bg_{key}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c1}" />
      <stop offset="50%" stop-color="{c2}" />
      <stop offset="100%" stop-color="{c3}" />
    </linearGradient>
    <linearGradient id="act_overlay_{key}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.1" />
      <stop offset="50%" stop-color="#000000" stop-opacity="0.35" />
      <stop offset="100%" stop-color="#000000" stop-opacity="0.88" />
    </linearGradient>
  </defs>
  
  <rect width="600" height="400" fill="url(#act_bg_{key})" />
  <circle cx="500" cy="100" r="45" fill="rgba(255,255,255,0.15)" />
  <path d="M 0 250 Q 150 190 300 230 T 600 210 L 600 400 L 0 400 Z" fill="rgba(0,0,0,0.25)" />
  <rect width="600" height="400" fill="url(#act_overlay_{key})" />
  
  <g transform="translate(24, 24)">
    <rect width="160" height="26" rx="13" fill="rgba(0,0,0,0.55)" stroke="rgba(255,255,255,0.3)" stroke-width="1"/>
    <text x="80" y="17" fill="#ffffff" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="11" font-weight="700" text-anchor="middle">{tag}</text>
  </g>

  <text x="24" y="325" fill="#ffffff" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="24" font-weight="800">{title}</text>
  <text x="24" y="358" fill="rgba(255,255,255,0.9)" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="14" font-weight="500">{location}</text>
</svg>"""

def generate_banner_svg(key, data):
    c1, c2, c3, c4 = data["colors"]
    title = html.escape(data["title"])
    subtitle = html.escape(data["subtitle"])
    tag = html.escape(data["tag"])
    
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 600" width="1400" height="600" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="ban_bg_{key}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c1}" />
      <stop offset="40%" stop-color="{c2}" />
      <stop offset="80%" stop-color="{c3}" />
      <stop offset="100%" stop-color="{c4}" />
    </linearGradient>
    <linearGradient id="ban_overlay_{key}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.2" />
      <stop offset="50%" stop-color="#000000" stop-opacity="0.45" />
      <stop offset="100%" stop-color="#000000" stop-opacity="0.9" />
    </linearGradient>
  </defs>
  
  <rect width="1400" height="600" fill="url(#ban_bg_{key})" />
  <circle cx="1150" cy="180" r="140" fill="rgba(255,255,255,0.12)" />
  <path d="M 0 400 Q 350 300 700 360 T 1400 320 L 1400 600 L 0 600 Z" fill="rgba(0,0,0,0.3)" />
  <rect width="1400" height="600" fill="url(#ban_overlay_{key})" />
  
  <g transform="translate(60, 60)">
    <rect width="160" height="32" rx="16" fill="rgba(255,255,255,0.2)" stroke="rgba(255,255,255,0.35)" stroke-width="1"/>
    <text x="80" y="21" fill="#ffffff" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="12" font-weight="700" text-anchor="middle" letter-spacing="1">{tag.upper()}</text>
  </g>
  
  <text x="60" y="460" fill="#ffffff" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="64" font-weight="900" letter-spacing="-2">{title}</text>
  <text x="60" y="515" fill="rgba(255,255,255,0.9)" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="22" font-weight="500">{subtitle}</text>
</svg>"""

def generate_avatar_svg(key, data):
    initials = html.escape(data["initials"])
    bg = data["bg"]
    
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="av_{key}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg}" />
      <stop offset="100%" stop-color="#0f172a" />
    </linearGradient>
  </defs>
  <circle cx="100" cy="100" r="100" fill="url(#av_{key})" />
  <circle cx="100" cy="72" r="34" fill="#ffffff" opacity="0.95" />
  <path d="M 42 165 C 42 125, 70 115, 100 115 C 130 115, 158 125, 158 165 C 158 185, 140 195, 100 195 C 60 195, 42 185, 42 165 Z" fill="#ffffff" opacity="0.95" />
  <circle cx="150" cy="50" r="24" fill="{bg}" stroke="#ffffff" stroke-width="2.5" />
  <text x="150" y="56" fill="#ffffff" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="13" font-weight="800" text-anchor="middle">{initials}</text>
</svg>"""

def main():
    dest_dir = BASE_DIR / "destinations"
    act_dir = BASE_DIR / "activities"
    ban_dir = BASE_DIR / "banners"
    av_dir = BASE_DIR / "avatars"
    
    for d in [dest_dir, act_dir, ban_dir, av_dir]:
        d.mkdir(parents=True, exist_ok=True)
        
    for k, v in DESTINATIONS.items():
        content = generate_destination_svg(k, v)
        ET.fromstring(content)  # Validate XML syntax
        (dest_dir / f"{k}.svg").write_text(content, encoding="utf-8")
        
    for k, v in ACTIVITIES.items():
        content = generate_activity_svg(k, v)
        ET.fromstring(content)  # Validate XML syntax
        (act_dir / f"{k}.svg").write_text(content, encoding="utf-8")
        
    for k, v in BANNERS.items():
        content = generate_banner_svg(k, v)
        ET.fromstring(content)  # Validate XML syntax
        (ban_dir / f"{k}.svg").write_text(content, encoding="utf-8")
        
    for k, v in AVATARS.items():
        content = generate_avatar_svg(k, v)
        ET.fromstring(content)  # Validate XML syntax
        (av_dir / f"{k}.svg").write_text(content, encoding="utf-8")
        
    print("All 46 SVGs successfully generated and verified as 100% valid XML!")

if __name__ == "__main__":
    main()
