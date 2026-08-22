from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.database import engine, SessionLocal, Base
from app.models.user import User
from app.models.city import City, SavedDestination
from app.models.activity import Activity
from app.models.trip import Trip, TripStop
from app.models.itinerary import ItineraryActivity
from app.models.cost import CostEntry
from app.models.share import TripShare, generate_share_token
from app.services.auth_service import hash_password

def seed_database(force_reseed: bool = False):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        # Check if already seeded with Indian destinations
        existing_munnar = db.query(City).filter(City.name == "Munnar").first()
        if existing_munnar and not force_reseed:
            print("Database already contains rich Indian travel data. Skipping seed.")
            return

        # If old data exists, clear to reseed with authentic Indian travel data
        if db.query(User).count() > 0:
            print("Refreshing database with authentic Indian travel destinations and itineraries...")
            db.query(CostEntry).delete()
            db.query(ItineraryActivity).delete()
            db.query(TripShare).delete()
            db.query(TripStop).delete()
            db.query(Trip).delete()
            db.query(SavedDestination).delete()
            db.query(Activity).delete()
            db.query(City).delete()
            db.query(User).delete()
            db.commit()

        print("Seeding GlobeTrotter database with rich Indian travel data...")
        
        # 1. Users (Realistic / professional avatars & profiles)
        priya_user = User(
            email="priya@globetrotter.io",
            password_hash=hash_password("traveler123"),
            first_name="Priya",
            last_name="Sharma",
            phone="+91 98200 12345",
            city="Mumbai",
            country="India",
            additional_information="Passionate Indian travel explorer, photographer, and weekend road-tripper.",
            profile_photo_url="/static/images/avatars/priya.svg",
            role="user",
            status="active"
        )

        sarah_user = User(
            email="sarah@globetrotter.io",
            password_hash=hash_password("traveler123"),
            first_name="Sarah",
            last_name="Jenkins",
            phone="+1 (555) 432-8765",
            city="New York",
            country="United States",
            additional_information="Travel blogger exploring multi-city itineraries and heritage architecture in India!",
            profile_photo_url="/static/images/avatars/sarah.svg",
            role="user",
            status="active"
        )
        
        marcus_user = User(
            email="marcus@globetrotter.io",
            password_hash=hash_password("traveler123"),
            first_name="Marcus",
            last_name="Chen",
            phone="+44 20 7946 0912",
            city="London",
            country="United Kingdom",
            additional_information="Culinary enthusiast sampling regional street food and royal recipes across India.",
            profile_photo_url="/static/images/avatars/marcus.svg",
            role="user",
            status="active"
        )

        admin_user = User(
            email="admin@globetrotter.io",
            password_hash=hash_password("admin123"),
            first_name="Alex",
            last_name="Vance",
            phone="+1 (555) 019-2831",
            city="San Francisco",
            country="United States",
            additional_information="GlobeTrotter platform administrator and avid world explorer.",
            profile_photo_url="/static/images/avatars/alex.svg",
            role="admin",
            status="active"
        )
        
        db.add_all([priya_user, sarah_user, marcus_user, admin_user])
        db.flush()
        
        # 2. Rich Indian Destinations (Cities)
        cities_data = [
            {
                "name": "Munnar",
                "country": "India",
                "state": "Kerala",
                "region": "South India",
                "cost_index": "₹₹",
                "popularity_score": 96,
                "rating": 4.8,
                "best_time": "September – May",
                "average_budget": "₹3,500/day",
                "category": "Nature & Hill Station",
                "image_url": "/static/images/destinations/munnar.svg",
                "description": "Sprawling green tea plantations, misty rolling hills, waterfalls, and cool mountain air in the Western Ghats."
            },
            {
                "name": "Jaipur",
                "country": "India",
                "state": "Rajasthan",
                "region": "North India",
                "cost_index": "₹₹",
                "popularity_score": 98,
                "rating": 4.9,
                "best_time": "October – March",
                "average_budget": "₹4,000/day",
                "category": "Heritage & Royalty",
                "image_url": "/static/images/destinations/jaipur.svg",
                "description": "The legendary Pink City with grand royal palaces, hilltop Amber Fort, vibrant bazaars, and rich Rajasthani culture."
            },
            {
                "name": "Goa",
                "country": "India",
                "state": "Goa",
                "region": "West India",
                "cost_index": "₹₹₹",
                "popularity_score": 97,
                "rating": 4.8,
                "best_time": "November – April",
                "average_budget": "₹4,500/day",
                "category": "Beaches & Nightlife",
                "image_url": "/static/images/destinations/goa.svg",
                "description": "Golden sandy coastlines, Portuguese colonial churches, water sports, spice plantations, and lively beach shacks."
            },
            {
                "name": "Manali",
                "country": "India",
                "state": "Himachal Pradesh",
                "region": "North India",
                "cost_index": "₹₹",
                "popularity_score": 95,
                "rating": 4.7,
                "best_time": "October – June",
                "average_budget": "₹3,800/day",
                "category": "Adventure & Snow",
                "image_url": "/static/images/destinations/manali.svg",
                "description": "Scenic Himalayan resort town famous for snow-capped peaks, paragliding in Solang Valley, and Rohtang Pass."
            },
            {
                "name": "Udaipur",
                "country": "India",
                "state": "Rajasthan",
                "region": "West India",
                "cost_index": "₹₹₹",
                "popularity_score": 96,
                "rating": 4.9,
                "best_time": "September – March",
                "average_budget": "₹4,200/day",
                "category": "Lakes & Palaces",
                "image_url": "/static/images/destinations/udaipur.svg",
                "description": "The romantic City of Lakes with glittering Lake Pichola, ornate marble palaces, and sunset boat cruises."
            },
            {
                "name": "Varanasi",
                "country": "India",
                "state": "Uttar Pradesh",
                "region": "North India",
                "cost_index": "₹",
                "popularity_score": 95,
                "rating": 4.8,
                "best_time": "October – March",
                "average_budget": "₹2,500/day",
                "category": "Spiritual & Heritage",
                "image_url": "/static/images/destinations/varanasi.svg",
                "description": "One of the world's oldest living cities, known for sacred Ganga river ghats, evening Ganga Aarti, and silk weaving."
            },
            {
                "name": "Mumbai",
                "country": "India",
                "state": "Maharashtra",
                "region": "West India",
                "cost_index": "₹₹₹",
                "popularity_score": 94,
                "rating": 4.7,
                "best_time": "November – March",
                "average_budget": "₹5,000/day",
                "category": "Metropolis & Coastal",
                "image_url": "/static/images/destinations/mumbai.svg",
                "description": "The vibrant City of Dreams featuring the Gateway of India, Marine Drive promenade, Bollywood, and eclectic street food."
            },
            {
                "name": "Ahmedabad",
                "country": "India",
                "state": "Gujarat",
                "region": "West India",
                "cost_index": "₹₹",
                "popularity_score": 91,
                "rating": 4.6,
                "best_time": "October – March",
                "average_budget": "₹3,200/day",
                "category": "Heritage & Gastronomy",
                "image_url": "/static/images/destinations/ahmedabad.svg",
                "description": "India's first UNESCO World Heritage City, celebrated for pols architecture, Sabarmati Ashram, and Gujarati thalis."
            },
            {
                "name": "Jodhpur",
                "country": "India",
                "state": "Rajasthan",
                "region": "North India",
                "cost_index": "₹₹",
                "popularity_score": 93,
                "rating": 4.7,
                "best_time": "October – March",
                "average_budget": "₹3,500/day",
                "category": "Forts & Heritage",
                "image_url": "/static/images/destinations/jodhpur.svg",
                "description": "The Blue City dominated by the mighty Mehrangarh Fort towering over indigo-painted houses and desert gates."
            },
            {
                "name": "Jaisalmer",
                "country": "India",
                "state": "Rajasthan",
                "region": "North India",
                "cost_index": "₹₹",
                "popularity_score": 94,
                "rating": 4.8,
                "best_time": "October – March",
                "average_budget": "₹3,800/day",
                "category": "Desert & Fort",
                "image_url": "/static/images/destinations/jaisalmer.svg",
                "description": "The Golden City rising from the Thar Desert with living sandstone fort, camel safaris, and stargazing desert camps."
            },
            {
                "name": "Kochi",
                "country": "India",
                "state": "Kerala",
                "region": "South India",
                "cost_index": "₹₹",
                "popularity_score": 93,
                "rating": 4.7,
                "best_time": "September – April",
                "average_budget": "₹3,500/day",
                "category": "Coastal & Heritage",
                "image_url": "/static/images/destinations/kochi.svg",
                "description": "Historic port town where Portuguese, Dutch, and British history blends with iconic Chinese fishing nets and spice markets."
            },
            {
                "name": "Alleppey",
                "country": "India",
                "state": "Kerala",
                "region": "South India",
                "cost_index": "₹₹₹",
                "popularity_score": 97,
                "rating": 4.9,
                "best_time": "September – March",
                "average_budget": "₹4,800/day",
                "category": "Backwaters & Cruises",
                "image_url": "/static/images/destinations/alleppey.svg",
                "description": "Venice of the East, famous for tranquil palm-fringed canals, lagoon houseboats, and village backwater life."
            },
            {
                "name": "Varkala",
                "country": "India",
                "state": "Kerala",
                "region": "South India",
                "cost_index": "₹₹",
                "popularity_score": 92,
                "rating": 4.7,
                "best_time": "October – April",
                "average_budget": "₹3,200/day",
                "category": "Cliffs & Beaches",
                "image_url": "/static/images/destinations/varkala.svg",
                "description": "Unique red sandstone cliffs overlooking the Arabian Sea, cliffside cafes, sunset viewpoints, and Ayurvedic spas."
            },
            {
                "name": "Rishikesh",
                "country": "India",
                "state": "Uttarakhand",
                "region": "North India",
                "cost_index": "₹",
                "popularity_score": 94,
                "rating": 4.8,
                "best_time": "September – June",
                "average_budget": "₹2,800/day",
                "category": "Yoga & River Rafting",
                "image_url": "/static/images/destinations/rishikesh.svg",
                "description": "Yoga Capital on the foothills of the Himalayas, offering white water rafting, suspension bridges, and evening chants."
            },
            {
                "name": "Agra",
                "country": "India",
                "state": "Uttar Pradesh",
                "region": "North India",
                "cost_index": "₹₹",
                "popularity_score": 99,
                "rating": 4.9,
                "best_time": "October – March",
                "average_budget": "₹3,800/day",
                "category": "Monuments & Mughal",
                "image_url": "/static/images/destinations/agra.svg",
                "description": "Home to the immortal marble wonder Taj Mahal, Agra Fort, and rich Mughal culinary treasures."
            },
            {
                "name": "Amritsar",
                "country": "India",
                "state": "Punjab",
                "region": "North India",
                "cost_index": "₹",
                "popularity_score": 95,
                "rating": 4.9,
                "best_time": "October – March",
                "average_budget": "₹2,600/day",
                "category": "Spiritual & Gastronomy",
                "image_url": "/static/images/destinations/amritsar.svg",
                "description": "Spiritual center of Sikhism with the radiant Golden Temple, 24/7 free community langar, and Punjabi cuisine."
            },
            {
                "name": "Hampi",
                "country": "India",
                "state": "Karnataka",
                "region": "South India",
                "cost_index": "₹",
                "popularity_score": 93,
                "rating": 4.8,
                "best_time": "October – February",
                "average_budget": "₹2,700/day",
                "category": "Ancient Ruins & Boulders",
                "image_url": "/static/images/destinations/hampi.svg",
                "description": "UNESCO World Heritage site with surreal boulder-strewn hills, 14th-century Vijayanagara empire temples, and Tungabhadra river."
            },
            {
                "name": "Ooty",
                "country": "India",
                "state": "Tamil Nadu",
                "region": "South India",
                "cost_index": "₹₹",
                "popularity_score": 90,
                "rating": 4.6,
                "best_time": "October – June",
                "average_budget": "₹3,400/day",
                "category": "Hill Station & Lakes",
                "image_url": "/static/images/destinations/ooty.svg",
                "description": "Queen of Hill Stations with Nilgiri Mountain Toy Train, botanical gardens, pine forests, and homemade chocolates."
            },
            {
                "name": "Darjeeling",
                "country": "India",
                "state": "West Bengal",
                "region": "East India",
                "cost_index": "₹₹",
                "popularity_score": 92,
                "rating": 4.8,
                "best_time": "March – May / Oct – Dec",
                "average_budget": "₹3,600/day",
                "category": "Tea & Mountain Views",
                "image_url": "/static/images/destinations/darjeeling.svg",
                "description": "Himalayan jewel boasting sunrise views of Mt. Kanchenjunga, world-famous Darjeeling tea estates, and heritage toy train."
            },
            {
                "name": "Leh",
                "country": "India",
                "state": "Ladakh",
                "region": "North India",
                "cost_index": "₹₹₹",
                "popularity_score": 96,
                "rating": 4.9,
                "best_time": "May – September",
                "average_budget": "₹5,200/day",
                "category": "High Altitude & Monasteries",
                "image_url": "/static/images/destinations/leh.svg",
                "description": "Rugged moonscapes, high Himalayan passes, turquoise Pangong Lake, and centuries-old cliffside Buddhist gompas."
            },
            {
                "name": "Barcelona",
                "country": "Spain",
                "state": "Catalonia",
                "region": "Europe",
                "cost_index": "₹₹₹",
                "popularity_score": 95,
                "rating": 4.8,
                "best_time": "May – October",
                "average_budget": "₹7,500/day",
                "category": "Culture & Architecture",
                "image_url": "/static/images/destinations/barcelona.svg",
                "description": "Gaudí’s surreal architectural masterpieces, Mediterranean beaches, lively tapas bars, and Gothic Quarter charm."
            },
            {
                "name": "Tokyo",
                "country": "Japan",
                "state": "Kanto",
                "region": "Asia",
                "cost_index": "₹₹₹₹",
                "popularity_score": 98,
                "rating": 4.9,
                "best_time": "March – May / Oct – Nov",
                "average_budget": "₹9,000/day",
                "category": "Metropolis & Gastronomy",
                "image_url": "/static/images/destinations/tokyo.svg",
                "description": "A vibrant blend of ultra-modern skyscrapers, neon-lit streets, historic temples, and world-renowned gastronomy."
            },
            {
                "name": "Kyoto",
                "country": "Japan",
                "state": "Kansai",
                "region": "Asia",
                "cost_index": "₹₹₹",
                "popularity_score": 94,
                "rating": 4.8,
                "best_time": "March – May / Oct – Nov",
                "average_budget": "₹7,000/day",
                "category": "Temples & Culture",
                "image_url": "/static/images/destinations/kyoto.svg",
                "description": "The cultural heart of Japan, boasting thousands of classical Buddhist temples, gardens, imperial palaces, and geisha traditions."
            },
            {
                "name": "Paris",
                "country": "France",
                "state": "Île-de-France",
                "region": "Europe",
                "cost_index": "₹₹₹₹",
                "popularity_score": 97,
                "rating": 4.9,
                "best_time": "April – October",
                "average_budget": "₹9,500/day",
                "category": "Art & Romance",
                "image_url": "/static/images/destinations/paris.svg",
                "description": "The City of Light, famed for haute couture, world-class art museums, cafe culture, and iconic monuments along the Seine."
            },
            {
                "name": "Rome",
                "country": "Italy",
                "state": "Lazio",
                "region": "Europe",
                "cost_index": "₹₹₹",
                "popularity_score": 96,
                "rating": 4.8,
                "best_time": "April – October",
                "average_budget": "₹8,000/day",
                "category": "Ancient Ruins & History",
                "image_url": "/static/images/destinations/rome.svg",
                "description": "An open-air museum where ancient Colosseum ruins, Renaissance piazzas, and mouthwatering Italian pasta meet."
            }
        ]
        
        city_instances = {}
        for cdata in cities_data:
            city = City(**cdata)
            db.add(city)
            city_instances[cdata["name"]] = city
            
        db.flush()
        
        # 3. Curated Indian Activities
        activities_data = [
            # Munnar
            {"city": "Munnar", "name": "Tea Plantation Walk & Factory Tasting", "category": "Nature", "cost": 800.0, "duration": 120, "image": "/static/images/activities/tea_plantation.svg", "desc": "Walk through rolling emerald tea bushes and learn how tea leaves are processed with fresh tastings."},
            {"city": "Munnar", "name": "Eravikulam National Park Safari", "category": "Nature", "cost": 500.0, "duration": 180, "image": "/static/images/activities/eravikulam.svg", "desc": "Spot the endangered Nilgiri Tahr mountain goat and view Anamudi Peak across lush rolling grasslands."},
            {"city": "Munnar", "name": "Mattupetty Dam Boating & Speedboat Ride", "category": "Sightseeing", "cost": 300.0, "duration": 90, "image": "/static/images/activities/mattupetty_dam.svg", "desc": "Enjoy tranquil lake views surrounded by tea plantations and hills with optional speedboat excursions."},
            {"city": "Munnar", "name": "Western Ghats Sunrise Trekking", "category": "Adventure", "cost": 1200.0, "duration": 240, "image": "/static/images/activities/munnar_trekking.svg", "desc": "Early morning guided hike through cloud forests to watch the golden sunrise illuminate the mountain valleys."},
            
            # Jaipur
            {"city": "Jaipur", "name": "Amber Fort & Palace Guided Tour", "category": "Culture", "cost": 500.0, "duration": 150, "image": "/static/images/activities/amber_fort.svg", "desc": "Explore Sheesh Mahal mirror palace, grand courtyards, and fortifications overlooking Maota Lake."},
            {"city": "Jaipur", "name": "City Palace & Jantar Mantar Observatory", "category": "Sightseeing", "cost": 700.0, "duration": 120, "image": "/static/images/activities/city_palace_jaipur.svg", "desc": "Marvel at royal Rajput art, museum treasures, and the giant UNESCO stone sundials at Jantar Mantar."},
            {"city": "Jaipur", "name": "Johari Bazaar Street Food & Gem Walk", "category": "Food & Dining", "cost": 650.0, "duration": 120, "image": "/static/images/destinations/jaipur.svg", "desc": "Taste authentic pyaz kachori, lassi, ghewar sweets, and browse vibrant traditional textiles."},
            
            # Udaipur
            {"city": "Udaipur", "name": "Lake Pichola Sunset Boat Cruise", "category": "Relaxation", "cost": 600.0, "duration": 90, "image": "/static/images/activities/lake_pichola_boat.svg", "desc": "Sail past the illuminated Lake Palace and Jag Mandir island palace as twilight reflects on the water."},
            {"city": "Udaipur", "name": "City Palace Complex & Crystal Gallery", "category": "Culture", "cost": 450.0, "duration": 150, "image": "/static/images/destinations/udaipur.svg", "desc": "Rajasthan's largest royal palace complex with peacock mosaics, marble balconies, and lake panoramas."},
            
            # Jodhpur
            {"city": "Jodhpur", "name": "Mehrangarh Fort Audio & Ramparts Tour", "category": "Culture", "cost": 400.0, "duration": 150, "image": "/static/images/destinations/jodhpur.svg", "desc": "Tour the imposing cliff-top fortress with palanquin galleries, royal armor, and panoramic views of the Blue City."},
            {"city": "Jodhpur", "name": "Blue City Heritage Walking Tour", "category": "Sightseeing", "cost": 500.0, "duration": 120, "image": "/static/images/destinations/jodhpur.svg", "desc": "Stroll through narrow indigo-colored lanes, stepwells like Toorji Ka Jhalra, and spice markets."},
            
            # Jaisalmer
            {"city": "Jaisalmer", "name": "Sam Sand Dunes Camel Safari & Camp", "category": "Adventure", "cost": 2500.0, "duration": 360, "image": "/static/images/activities/desert_safari.svg", "desc": "Camel trek into golden Thar Desert dunes followed by Rajasthani folk music, kalbeliya dance, and starlight dinner."},
            {"city": "Jaisalmer", "name": "Jaisalmer Living Fort & Jain Temples", "category": "Culture", "cost": 300.0, "duration": 120, "image": "/static/images/destinations/jaisalmer.svg", "desc": "Walk through the world's largest living desert fort with intricately carved yellow sandstone havelis."},
            
            # Kochi
            {"city": "Kochi", "name": "Fort Kochi & Chinese Fishing Nets Walk", "category": "Culture", "cost": 400.0, "duration": 120, "image": "/static/images/activities/fort_kochi_walk.svg", "desc": "Watch fishermen operate ancient counter-weighted nets, explore St. Francis Church, and art cafes."},
            {"city": "Kochi", "name": "Kathakali Classical Dance & Makeup Demo", "category": "Culture", "cost": 450.0, "duration": 120, "image": "/static/images/destinations/kochi.svg", "desc": "Witness dramatic storytelling with elaborate painted faces, vibrant costumes, and percussion."},
            
            # Alleppey
            {"city": "Alleppey", "name": "Vembanad Lake Houseboat Cruise", "category": "Relaxation", "cost": 4500.0, "duration": 300, "image": "/static/images/activities/houseboat_cruise.svg", "desc": "Glide through tranquil canals in a traditional kettuvallam boat with authentic Kerala meals served on banana leaves."},
            {"city": "Alleppey", "name": "Shikara Canoe Backwater Village Tour", "category": "Nature", "cost": 1000.0, "duration": 150, "image": "/static/images/destinations/alleppey.svg", "desc": "Navigate narrow shallow waterways to see paddy fields below sea level, duck farms, and rural life."},
            
            # Varkala
            {"city": "Varkala", "name": "North Cliff Sunset Walk & Cafe Crawl", "category": "Relaxation", "cost": 0.0, "duration": 120, "image": "/static/images/destinations/varkala.svg", "desc": "Watch spectacular sunsets crashing against red cliffs while enjoying fresh tropical juices."},
            {"city": "Varkala", "name": "Ayurvedic Rejuvenation Massage", "category": "Relaxation", "cost": 1800.0, "duration": 90, "image": "/static/images/destinations/varkala.svg", "desc": "Traditional Kerala herbal oil abhyanga massage and steam bath for complete relaxation."},
            
            # Goa
            {"city": "Goa", "name": "Grande Island Scuba Diving & Dolphin Sight", "category": "Adventure", "cost": 2800.0, "duration": 240, "image": "/static/images/activities/scuba_goa.svg", "desc": "Discover coral reefs, underwater marine life, and enjoy boat cruises with dolphin spotting."},
            {"city": "Goa", "name": "Old Goa UNESCO Basilica & Spice Farm", "category": "Culture", "cost": 900.0, "duration": 180, "image": "/static/images/destinations/goa.svg", "desc": "Visit Bom Jesus Basilica containing St. Francis Xavier's relics and taste organic Goan spices."},
            
            # Manali
            {"city": "Manali", "name": "Solang Valley Paragliding & Zipline", "category": "Adventure", "cost": 2200.0, "duration": 150, "image": "/static/images/activities/solang_paragliding.svg", "desc": "Tandem paraglide high over alpine meadows with panoramic views of snow-clad Himalayan peaks."},
            {"city": "Manali", "name": "Old Manali Cafe & Hadimba Temple Trail", "category": "Culture", "cost": 200.0, "duration": 120, "image": "/static/images/destinations/manali.svg", "desc": "Walk through giant cedar pine forests to the ancient pagoda-style wooden Hadimba Temple."},
            
            # Varanasi
            {"city": "Varanasi", "name": "Dashashwamedh Ghat Evening Ganga Aarti", "category": "Culture", "cost": 0.0, "duration": 90, "image": "/static/images/activities/ganga_aarti.svg", "desc": "Mesmerizing multi-tiered brass lamp ritual performed by priests with conch shells and devotional hymns."},
            {"city": "Varanasi", "name": "Sunrise Boat Ride & Ghats Heritage Walk", "category": "Sightseeing", "cost": 600.0, "duration": 120, "image": "/static/images/destinations/varanasi.svg", "desc": "Morning wooden boat sail as the sunrise bathes the ancient stone riverfront steps in golden hues."},
            
            # Agra
            {"city": "Agra", "name": "Taj Mahal Sunrise Guided Visit", "category": "Sightseeing", "cost": 1100.0, "duration": 150, "image": "/static/images/activities/taj_mahal_sunrise.svg", "desc": "Experience the world wonder in soft morning light before the crowds, exploring gardens and marble inlays."},
            {"city": "Agra", "name": "Agra Fort & Mehtab Bagh Sunset View", "category": "Sightseeing", "cost": 650.0, "duration": 120, "image": "/static/images/destinations/agra.svg", "desc": "Red sandstone fortress of the Mughal emperors with sunset reflection views over the Yamuna River."},
            
            # Amritsar
            {"city": "Amritsar", "name": "Golden Temple & Mega Community Kitchen", "category": "Culture", "cost": 0.0, "duration": 150, "image": "/static/images/activities/golden_temple_langar.svg", "desc": "Visit the Harmandir Sahib gleaming across the holy Sarovar and participate in the world's largest free community kitchen."},
            {"city": "Amritsar", "name": "Wagah Border Beating Retreat Ceremony", "category": "Sightseeing", "cost": 0.0, "duration": 150, "image": "/static/images/destinations/amritsar.svg", "desc": "Thrilling high-energy military drill and flag-lowering ceremony at the India-Pakistan border."},
            
            # Hampi
            {"city": "Hampi", "name": "Matanga Hill Sunrise & Virupaksha Temple", "category": "Sightseeing", "cost": 350.0, "duration": 180, "image": "/static/images/activities/hampi_boulder_sunset.svg", "desc": "Hike to the highest boulder peak for 360-degree views over ancient ruins and banana plantations."},
            
            # Rishikesh
            {"city": "Rishikesh", "name": "Ganges River White Water Rafting", "category": "Adventure", "cost": 1200.0, "duration": 180, "image": "/static/images/destinations/rishikesh.svg", "desc": "Exciting Grade III rapids down the pristine upper Ganga through mountain gorges."}
        ]
        
        for act in activities_data:
            c_inst = city_instances.get(act["city"])
            if c_inst:
                db.add(Activity(
                    city_id=c_inst.id,
                    name=act["name"],
                    category=act["category"],
                    description=act["desc"],
                    image_url=act["image"],
                    estimated_cost=act["cost"],
                    currency="INR",
                    estimated_duration_minutes=act["duration"],
                    popularity_score=92
                ))
        db.flush()
        
        # 4. Saved Destinations for Priya & Sarah
        munnar_inst = city_instances["Munnar"]
        jaipur_inst = city_instances["Jaipur"]
        goa_inst = city_instances["Goa"]
        udaipur_inst = city_instances["Udaipur"]
        varanasi_inst = city_instances["Varanasi"]
        
        db.add_all([
            SavedDestination(user_id=priya_user.id, city_id=munnar_inst.id),
            SavedDestination(user_id=priya_user.id, city_id=udaipur_inst.id),
            SavedDestination(user_id=priya_user.id, city_id=goa_inst.id),
            SavedDestination(user_id=sarah_user.id, city_id=jaipur_inst.id),
            SavedDestination(user_id=sarah_user.id, city_id=varanasi_inst.id),
        ])
        db.flush()
        
        # 5. Pre-built Trip 1: "Kerala Explorer: Kochi to Varkala" (Priya Sharma)
        kochi_inst = city_instances["Kochi"]
        alleppey_inst = city_instances["Alleppey"]
        varkala_inst = city_instances["Varkala"]
        
        trip1 = Trip(
            owner_id=priya_user.id,
            name="Kerala Explorer: Backwaters & Tea Mountains",
            description="A 7-day tranquil voyage through colonial Fort Kochi, emerald Munnar tea hills, Alleppey houseboat lagoons, and Varkala red ocean cliffs.",
            cover_photo_url="/static/images/banners/kerala.svg",
            start_date="2026-09-10",
            end_date="2026-09-16",
            status="upcoming",
            visibility="public",
            currency="INR",
            budget_threshold=32000.0,
            daily_budget_limit=6000.0
        )
        db.add(trip1)
        db.flush()
        
        # Stops for Trip 1
        stop_k1 = TripStop(trip_id=trip1.id, city_id=kochi_inst.id, start_date="2026-09-10", end_date="2026-09-11", position=0, notes="Heritage homestay in Fort Kochi near Princess Street.")
        stop_k2 = TripStop(trip_id=trip1.id, city_id=munnar_inst.id, start_date="2026-09-11", end_date="2026-09-13", position=1, notes="Tea estate resort in Old Munnar.")
        stop_k3 = TripStop(trip_id=trip1.id, city_id=alleppey_inst.id, start_date="2026-09-13", end_date="2026-09-15", position=2, notes="Private 1-bedroom luxury houseboat on Vembanad Lake.")
        stop_k4 = TripStop(trip_id=trip1.id, city_id=varkala_inst.id, start_date="2026-09-15", end_date="2026-09-16", position=3, notes="Cliffside Ayurvedic resort with Arabian sea views.")
        db.add_all([stop_k1, stop_k2, stop_k3, stop_k4])
        db.flush()
        
        # Activities on Trip 1
        act1 = ItineraryActivity(stop_id=stop_k1.id, title="Fort Kochi Heritage & Chinese Nets Walk", description="Explore Portuguese churches and iconic sunset fishing nets.", category="Culture", date="2026-09-10", start_time="16:00", end_time="18:30", estimated_cost=400.0, currency="INR", position=0)
        act2 = ItineraryActivity(stop_id=stop_k2.id, title="Munnar Tea Plantation Walk & Tasting", description="Morning guided hike through scenic tea gardens.", category="Nature", date="2026-09-12", start_time="08:30", end_time="11:30", estimated_cost=800.0, currency="INR", position=0)
        act3 = ItineraryActivity(stop_id=stop_k2.id, title="Eravikulam National Park Safari", description="Spotting Nilgiri Tahr and mountain flora.", category="Nature", date="2026-09-12", start_time="14:00", end_time="17:00", estimated_cost=500.0, currency="INR", position=1)
        act4 = ItineraryActivity(stop_id=stop_k3.id, title="Vembanad Lake Houseboat Cruise", description="Scenic backwaters navigation with fresh Kerala meals.", category="Relaxation", date="2026-09-14", start_time="12:00", end_time="17:00", estimated_cost=4500.0, currency="INR", position=0)
        act5 = ItineraryActivity(stop_id=stop_k4.id, title="Varkala Cliff Sunset & Ayurvedic Spa", description="Evening massage followed by cliffside cafe dinner.", category="Relaxation", date="2026-09-15", start_time="17:00", end_time="19:30", estimated_cost=1800.0, currency="INR", position=0)
        db.add_all([act1, act2, act3, act4, act5])
        db.flush()
        
        # Costs for Trip 1
        costs_trip1 = [
            CostEntry(trip_id=trip1.id, stop_id=stop_k1.id, category="stay", amount=3500.0, currency="INR", date="2026-09-10", description="Fort Kochi Heritage Homestay (1 night)", source="manual"),
            CostEntry(trip_id=trip1.id, stop_id=stop_k2.id, category="stay", amount=7000.0, currency="INR", date="2026-09-11", description="Munnar Tea Valley Resort (2 nights)", source="manual"),
            CostEntry(trip_id=trip1.id, stop_id=stop_k3.id, category="stay", amount=8500.0, currency="INR", date="2026-09-13", description="Alleppey Deluxe Private Houseboat (2 nights)", source="manual"),
            CostEntry(trip_id=trip1.id, stop_id=stop_k4.id, category="stay", amount=3200.0, currency="INR", date="2026-09-15", description="Varkala Cliff Resort (1 night)", source="manual"),
            CostEntry(trip_id=trip1.id, category="transport", amount=4500.0, currency="INR", date="2026-09-10", description="Private AC Cab (Kochi -> Munnar -> Alleppey -> Varkala)", source="manual"),
            CostEntry(trip_id=trip1.id, stop_id=stop_k1.id, itinerary_activity_id=act1.id, category="activities", amount=400.0, currency="INR", date="2026-09-10", description="Activity: Fort Kochi Walk", source="activity"),
            CostEntry(trip_id=trip1.id, stop_id=stop_k2.id, itinerary_activity_id=act2.id, category="activities", amount=800.0, currency="INR", date="2026-09-12", description="Activity: Tea Plantation Walk", source="activity"),
            CostEntry(trip_id=trip1.id, stop_id=stop_k2.id, itinerary_activity_id=act3.id, category="activities", amount=500.0, currency="INR", date="2026-09-12", description="Activity: Eravikulam National Park", source="activity"),
            CostEntry(trip_id=trip1.id, stop_id=stop_k3.id, itinerary_activity_id=act4.id, category="activities", amount=4500.0, currency="INR", date="2026-09-14", description="Activity: Houseboat Cruise", source="activity"),
            CostEntry(trip_id=trip1.id, stop_id=stop_k4.id, itinerary_activity_id=act5.id, category="activities", amount=1800.0, currency="INR", date="2026-09-15", description="Activity: Ayurvedic Spa", source="activity"),
            CostEntry(trip_id=trip1.id, category="meals", amount=3500.0, currency="INR", date="2026-09-11", description="Traditional Kerala Sadhya & Seafood Dining", source="manual"),
        ]
        db.add_all(costs_trip1)
        db.flush()
        
        # Share token for Trip 1
        share1 = TripShare(
            trip_id=trip1.id,
            share_token="kerala-backwaters-munnar-2026",
            is_active=True
        )
        db.add(share1)
        
        # Pre-built Trip 2: "Royal Rajasthan Heritage: Jaipur to Jaisalmer" (Sarah Jenkins)
        jodhpur_inst = city_instances["Jodhpur"]
        jaisalmer_inst = city_instances["Jaisalmer"]
        
        trip2 = Trip(
            owner_id=sarah_user.id,
            name="Royal Rajasthan Heritage: Jaipur to Jaisalmer",
            description="An unforgettable week indulging in Rajput fortresses, Lake Pichola sunset boat rides, the Blue City, and Thar Desert starry night camping.",
            cover_photo_url="/static/images/banners/rajasthan.svg",
            start_date="2026-10-01",
            end_date="2026-10-08",
            status="planning",
            visibility="public",
            currency="INR",
            budget_threshold=35000.0,
            daily_budget_limit=6000.0
        )
        db.add(trip2)
        db.flush()
        
        stop_r1 = TripStop(trip_id=trip2.id, city_id=jaipur_inst.id, start_date="2026-10-01", end_date="2026-10-03", position=0, notes="Heritage Haveli in Jaipur Old City.")
        stop_r2 = TripStop(trip_id=trip2.id, city_id=udaipur_inst.id, start_date="2026-10-03", end_date="2026-10-05", position=1, notes="Lakefront Boutique Hotel near Hanumanghat.")
        stop_r3 = TripStop(trip_id=trip2.id, city_id=jodhpur_inst.id, start_date="2026-10-05", end_date="2026-10-06", position=2, notes="Blue City Guesthouse near Clock Tower.")
        stop_r4 = TripStop(trip_id=trip2.id, city_id=jaisalmer_inst.id, start_date="2026-10-06", end_date="2026-10-08", position=3, notes="Desert Glamping Camp at Sam Sand Dunes.")
        db.add_all([stop_r1, stop_r2, stop_r3, stop_r4])
        db.flush()
        
        act_r1 = ItineraryActivity(stop_id=stop_r1.id, title="Amber Fort & Sheesh Mahal Tour", description="Grand palaces and mirror mosaic artwork.", category="Culture", date="2026-10-02", start_time="09:00", end_time="12:00", estimated_cost=500.0, currency="INR", position=0)
        act_r2 = ItineraryActivity(stop_id=stop_r2.id, title="Lake Pichola Sunset Boat Cruise", description="Magical boat ride past floating palaces.", category="Relaxation", date="2026-10-04", start_time="17:00", end_time="18:30", estimated_cost=600.0, currency="INR", position=0)
        act_r3 = ItineraryActivity(stop_id=stop_r3.id, title="Mehrangarh Fort Audio Guided Tour", description="Explore ramparts and museum galleries.", category="Culture", date="2026-10-05", start_time="14:00", end_time="17:00", estimated_cost=400.0, currency="INR", position=0)
        act_r4 = ItineraryActivity(stop_id=stop_r4.id, title="Sam Dunes Camel Safari & Camp", description="Camel ride over golden dunes, Rajasthani folk dance, and buffet dinner under the stars.", category="Adventure", date="2026-10-07", start_time="16:00", end_time="22:00", estimated_cost=2500.0, currency="INR", position=0)
        db.add_all([act_r1, act_r2, act_r3, act_r4])
        db.flush()
        
        costs_trip2 = [
            CostEntry(trip_id=trip2.id, stop_id=stop_r1.id, category="stay", amount=6000.0, currency="INR", date="2026-10-01", description="Jaipur Heritage Haveli (2 nights)", source="manual"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r2.id, category="stay", amount=7500.0, currency="INR", date="2026-10-03", description="Udaipur Lakefront Hotel (2 nights)", source="manual"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r3.id, category="stay", amount=2800.0, currency="INR", date="2026-10-05", description="Jodhpur Guesthouse (1 night)", source="manual"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r4.id, category="stay", amount=5000.0, currency="INR", date="2026-10-06", description="Jaisalmer Desert Swiss Tents (2 nights)", source="manual"),
            CostEntry(trip_id=trip2.id, category="transport", amount=6500.0, currency="INR", date="2026-10-01", description="Private Rajasthan Chauffeured Vehicle", source="manual"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r1.id, itinerary_activity_id=act_r1.id, category="activities", amount=500.0, currency="INR", date="2026-10-02", description="Activity: Amber Fort", source="activity"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r2.id, itinerary_activity_id=act_r2.id, category="activities", amount=600.0, currency="INR", date="2026-10-04", description="Activity: Lake Pichola Boat Cruise", source="activity"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r3.id, itinerary_activity_id=act_r3.id, category="activities", amount=400.0, currency="INR", date="2026-10-05", description="Activity: Mehrangarh Fort", source="activity"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r4.id, itinerary_activity_id=act_r4.id, category="activities", amount=2500.0, currency="INR", date="2026-10-07", description="Activity: Desert Safari", source="activity"),
            CostEntry(trip_id=trip2.id, category="meals", amount=4500.0, currency="INR", date="2026-10-02", description="Dal Baati Churma & Laal Maas royal feasts", source="manual"),
        ]
        db.add_all(costs_trip2)
        db.flush()
        
        share2 = TripShare(
            trip_id=trip2.id,
            share_token="rajasthan-royal-heritage-2026",
            is_active=True
        )
        db.add(share2)

        # Pre-built Trip for Sarah (Japan Discovery)
        tokyo_inst = city_instances["Tokyo"]
        kyoto_inst = city_instances["Kyoto"]
        trip_japan = Trip(
            owner_id=sarah_user.id,
            name="Grand Japan Discovery: Tokyo to Kyoto",
            description="A 7-day culinary, cultural, and photography voyage across Japan's most iconic neon streets and historic bamboo temples.",
            cover_photo_url="/static/images/destinations/tokyo.svg",
            start_date="2026-09-10",
            end_date="2026-09-16",
            status="upcoming",
            visibility="public",
            currency="USD",
            budget_threshold=3200.0,
            daily_budget_limit=600.0
        )
        db.add(trip_japan)
        db.flush()

        stop_j1 = TripStop(trip_id=trip_japan.id, city_id=tokyo_inst.id, start_date="2026-09-10", end_date="2026-09-13", position=0, notes="Shinjuku district.")
        stop_j2 = TripStop(trip_id=trip_japan.id, city_id=kyoto_inst.id, start_date="2026-09-13", end_date="2026-09-16", position=1, notes="Gion district.")
        db.add_all([stop_j1, stop_j2])
        db.flush()

        act_j1 = ItineraryActivity(stop_id=stop_j1.id, title="Tsukiji Outer Market Food Tour", description="Fresh sashimi and local treats.", category="Food & Dining", date="2026-09-10", start_time="09:00", end_time="11:30", estimated_cost=45.0, currency="USD", position=0)
        db.add(act_j1)
        db.flush()

        cost_j1 = CostEntry(trip_id=trip_japan.id, stop_id=stop_j1.id, category="stay", amount=650.0, currency="USD", date="2026-09-10", description="Hotel Gracery Shinjuku", source="manual")
        db.add(cost_j1)
        db.flush()

        share_j = TripShare(trip_id=trip_japan.id, share_token="japan-tokyo-kyoto-autumn-2026", is_active=True)
        db.add(share_j)

        # Pre-built Trip 3: "Spiritual & Monumental India" (Marcus Chen)
        agra_inst = city_instances["Agra"]
        manali_inst = city_instances["Manali"]
        
        trip3 = Trip(
            owner_id=marcus_user.id,
            name="Spiritual & Monumental North India",
            description="A journey exploring the iconic Taj Mahal, sacred Ganga Aarti in Varanasi, and Himalayan mountain breezes.",
            cover_photo_url="/static/images/banners/taj_mahal.svg",
            start_date="2026-11-05",
            end_date="2026-11-12",
            status="upcoming",
            visibility="public",
            currency="INR",
            budget_threshold=28000.0,
            daily_budget_limit=4500.0
        )
        db.add(trip3)
        db.flush()

        stop_m1 = TripStop(trip_id=trip3.id, city_id=agra_inst.id, start_date="2026-11-05", end_date="2026-11-07", position=0, notes="Near Taj East Gate.")
        stop_m2 = TripStop(trip_id=trip3.id, city_id=varanasi_inst.id, start_date="2026-11-07", end_date="2026-11-10", position=1, notes="Ghatside hotel.")
        stop_m3 = TripStop(trip_id=trip3.id, city_id=manali_inst.id, start_date="2026-11-10", end_date="2026-11-12", position=2, notes="Old Manali cedar cottage.")
        db.add_all([stop_m1, stop_m2, stop_m3])
        db.flush()

        act_m1 = ItineraryActivity(stop_id=stop_m1.id, title="Taj Mahal Sunrise Guided Visit", description="Morning light over the white marble mausoleum.", category="Sightseeing", date="2026-11-06", start_time="06:30", end_time="09:00", estimated_cost=1100.0, currency="INR", position=0)
        act_m2 = ItineraryActivity(stop_id=stop_m2.id, title="Dashashwamedh Ghat Evening Ganga Aarti", description="Spiritual lamp ceremony on the holy river.", category="Culture", date="2026-11-08", start_time="18:30", end_time="20:00", estimated_cost=0.0, currency="INR", position=0)
        act_m3 = ItineraryActivity(stop_id=stop_m3.id, title="Solang Valley Paragliding Experience", description="Soaring over mountain pine trees.", category="Adventure", date="2026-11-11", start_time="10:00", end_time="12:30", estimated_cost=2200.0, currency="INR", position=0)
        db.add_all([act_m1, act_m2, act_m3])
        db.flush()

        costs_trip3 = [
            CostEntry(trip_id=trip3.id, stop_id=stop_m1.id, category="stay", amount=4200.0, currency="INR", date="2026-11-05", description="Agra Boutique Hotel (2 nights)", source="manual"),
            CostEntry(trip_id=trip3.id, stop_id=stop_m2.id, category="stay", amount=4500.0, currency="INR", date="2026-11-07", description="Varanasi Heritage Haveli (3 nights)", source="manual"),
            CostEntry(trip_id=trip3.id, stop_id=stop_m3.id, category="stay", amount=5000.0, currency="INR", date="2026-11-10", description="Manali Pine Wood Chalet (2 nights)", source="manual"),
            CostEntry(trip_id=trip3.id, category="transport", amount=4200.0, currency="INR", date="2026-11-05", description="Vande Bharat Express & Hill Cabs", source="manual"),
            CostEntry(trip_id=trip3.id, stop_id=stop_m1.id, itinerary_activity_id=act_m1.id, category="activities", amount=1100.0, currency="INR", date="2026-11-06", description="Activity: Taj Mahal Sunrise", source="activity"),
            CostEntry(trip_id=trip3.id, stop_id=stop_m3.id, itinerary_activity_id=act_m3.id, category="activities", amount=2200.0, currency="INR", date="2026-11-11", description="Activity: Solang Paragliding", source="activity"),
            CostEntry(trip_id=trip3.id, category="meals", amount=3600.0, currency="INR", date="2026-11-06", description="Petha, Kachoris, Banarasi Chaat, and Mountain Trout", source="manual"),
        ]
        db.add_all(costs_trip3)
        db.flush()

        share3 = TripShare(
            trip_id=trip3.id,
            share_token="north-india-taj-varanasi-2026",
            is_active=True
        )
        db.add(share3)
        
        db.commit()
        print("Database successfully seeded with authentic Indian destinations, activities, and rich community trips!")
    except Exception as e:
        db.rollback()
        print(f"Error during seeding: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database(force_reseed=True)
