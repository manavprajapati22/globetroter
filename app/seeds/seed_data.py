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

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        # Check if already seeded
        if db.query(User).count() > 0:
            print("Database already contains data. Skipping seed.")
            return

        print("Seeding GlobeTrotter database with rich initial data...")
        
        # 1. Users
        admin_user = User(
            email="admin@globetrotter.io",
            password_hash=hash_password("admin123"),
            first_name="Alex",
            last_name="Vance",
            phone="+1 (555) 019-2831",
            city="San Francisco",
            country="United States",
            additional_information="GlobeTrotter platform administrator and avid world explorer.",
            profile_photo_url="https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=300&q=80",
            role="admin",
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
            additional_information="Photographer & travel blogger planning my next multi-city adventures!",
            profile_photo_url="https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=300&q=80",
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
            additional_information="Culinary enthusiast, museum lover, and slow traveler.",
            profile_photo_url="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=300&q=80",
            role="user",
            status="active"
        )
        
        db.add_all([admin_user, sarah_user, marcus_user])
        db.flush()
        
        # 2. Global Cities
        cities_data = [
            {
                "name": "Tokyo",
                "country": "Japan",
                "region": "Asia",
                "cost_index": "$$$$",
                "popularity_score": 98,
                "image_url": "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?auto=format&fit=crop&w=1200&q=80",
                "description": "A vibrant blend of ultra-modern skyscrapers, neon-lit streets, historic temples, and world-renowned gastronomy."
            },
            {
                "name": "Kyoto",
                "country": "Japan",
                "region": "Asia",
                "cost_index": "$$$",
                "popularity_score": 94,
                "image_url": "https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=1200&q=80",
                "description": "The cultural heart of Japan, boasting thousands of classical Buddhist temples, gardens, imperial palaces, and geisha traditions."
            },
            {
                "name": "Paris",
                "country": "France",
                "region": "Europe",
                "cost_index": "$$$$",
                "popularity_score": 99,
                "image_url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=1200&q=80",
                "description": "The City of Light, famed for haute couture, world-class art museums, cafe culture, and iconic monuments along the Seine."
            },
            {
                "name": "Rome",
                "country": "Italy",
                "region": "Europe",
                "cost_index": "$$$",
                "popularity_score": 97,
                "image_url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?auto=format&fit=crop&w=1200&q=80",
                "description": "An open-air museum where ancient Colosseum ruins, Renaissance piazzas, and mouthwatering Italian pasta meet."
            },
            {
                "name": "Barcelona",
                "country": "Spain",
                "region": "Europe",
                "cost_index": "$$$",
                "popularity_score": 95,
                "image_url": "https://images.unsplash.com/photo-1583422409516-2895a77efded?auto=format&fit=crop&w=1200&q=80",
                "description": "Gaudí’s surreal architectural masterpieces, Mediterranean beaches, lively tapas bars, and Gothic Quarter charm."
            },
            {
                "name": "London",
                "country": "United Kingdom",
                "region": "Europe",
                "cost_index": "$$$$",
                "popularity_score": 96,
                "image_url": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?auto=format&fit=crop&w=1200&q=80",
                "description": "A historic yet forward-thinking metropolis with royal landmarks, the West End theater scene, and lush Royal Parks."
            },
            {
                "name": "New York City",
                "country": "United States",
                "region": "North America",
                "cost_index": "$$$$",
                "popularity_score": 98,
                "image_url": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?auto=format&fit=crop&w=1200&q=80",
                "description": "The city that never sleeps, featuring Broadway spectacles, Central Park walks, world-class dining, and soaring skyline views."
            },
            {
                "name": "Banff",
                "country": "Canada",
                "region": "North America",
                "cost_index": "$$$",
                "popularity_score": 91,
                "image_url": "https://images.unsplash.com/photo-1503614472-8c93d56e92ce?auto=format&fit=crop&w=1200&q=80",
                "description": "A breathtaking alpine resort town nestled within the Canadian Rockies, famous for turquoise glacial lakes and wildlife."
            },
            {
                "name": "Bali",
                "country": "Indonesia",
                "region": "Asia",
                "cost_index": "$$",
                "popularity_score": 95,
                "image_url": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=1200&q=80",
                "description": "A tropical paradise of emerald rice terraces, cliffside ocean temples, holistic wellness retreats, and vibrant beach clubs."
            },
            {
                "name": "Cape Town",
                "country": "South Africa",
                "region": "Africa",
                "cost_index": "$$",
                "popularity_score": 92,
                "image_url": "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=1200&q=80",
                "description": "Spectacular Table Mountain backdrops, coastal penguin colonies, wine valleys, and colorful Bo-Kaap culture."
            },
            {
                "name": "Cairo",
                "country": "Egypt",
                "region": "Africa",
                "cost_index": "$",
                "popularity_score": 89,
                "image_url": "https://images.unsplash.com/photo-1572252009286-268acec5ca0a?auto=format&fit=crop&w=1200&q=80",
                "description": "The cradle of ancient civilization, home to the Great Pyramids of Giza, the Grand Egyptian Museum, and Khan el-Khalili bazaars."
            },
            {
                "name": "Sydney",
                "country": "Australia",
                "region": "Oceania",
                "cost_index": "$$$$",
                "popularity_score": 94,
                "image_url": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?auto=format&fit=crop&w=1200&q=80",
                "description": "The sun-drenched jewel of the Pacific, famed for its iconic Opera House, Harbour Bridge climbs, and golden Bondi beaches."
            },
            {
                "name": "Reykjavik",
                "country": "Iceland",
                "region": "Europe",
                "cost_index": "$$$$",
                "popularity_score": 90,
                "image_url": "https://images.unsplash.com/photo-1517411032315-54ef2cb783bb?auto=format&fit=crop&w=1200&q=80",
                "description": "Gateway to cascading waterfalls, geysers, thermal lagoons, black sand beaches, and the ethereal Northern Lights."
            },
            {
                "name": "Rio de Janeiro",
                "country": "Brazil",
                "region": "South America",
                "cost_index": "$$",
                "popularity_score": 88,
                "image_url": "https://images.unsplash.com/photo-1483729558449-99ef09a8c325?auto=format&fit=crop&w=1200&q=80",
                "description": "Dramatic granite peaks, Christ the Redeemer, Copacabana sands, and the infectious rhythm of Samba."
            }
        ]
        
        city_instances = {}
        for cdata in cities_data:
            city = City(**cdata)
            db.add(city)
            city_instances[cdata["name"]] = city
            
        db.flush()
        
        # 3. Curated Activities
        activities_data = [
            # Tokyo
            {"city": "Tokyo", "name": "Shinjuku Gyoen National Garden Walk", "category": "Nature", "cost": 5.0, "duration": 90, "image": "https://images.unsplash.com/photo-1528164344705-475426879c0d?auto=format&fit=crop&w=600&q=80", "desc": "Peaceful stroll through traditional Japanese, French formal, and English landscape gardens."},
            {"city": "Tokyo", "name": "Tsukiji Outer Market Food Tour", "category": "Food & Dining", "cost": 45.0, "duration": 120, "image": "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?auto=format&fit=crop&w=600&q=80", "desc": "Taste fresh sushi, tamagoyaki, wagyu beef skewers, and match treats directly from historic stalls."},
            {"city": "Tokyo", "name": "teamLab Planets Digital Art Immersion", "category": "Sightseeing", "cost": 38.0, "duration": 120, "image": "https://images.unsplash.com/photo-1508739773434-c26b3d09e071?auto=format&fit=crop&w=600&q=80", "desc": "Walk barefoot through water, mirror rooms, and light installations in this immersive museum."},
            {"city": "Tokyo", "name": "Shibuya Sky Observation Deck", "category": "Sightseeing", "cost": 22.0, "duration": 60, "image": "https://images.unsplash.com/photo-1542051841857-5f90071e7989?auto=format&fit=crop&w=600&q=80", "desc": "Panoramic 360-degree open-air rooftop views over the bustling Shibuya Crossing and Mt. Fuji."},
            {"city": "Tokyo", "name": "Senso-ji Temple & Asakusa Rickshaw Ride", "category": "Culture", "cost": 30.0, "duration": 90, "image": "https://images.unsplash.com/photo-1490806843957-31f4c9a91c65?auto=format&fit=crop&w=600&q=80", "desc": "Discover Tokyo's oldest temple with incense burners, traditional Nakamise shopping, and rickshaw guides."},
            
            # Kyoto
            {"city": "Kyoto", "name": "Fushimi Inari 10,000 Torii Gates Hike", "category": "Culture", "cost": 0.0, "duration": 150, "image": "https://images.unsplash.com/photo-1478436127897-769e00d0c715?auto=format&fit=crop&w=600&q=80", "desc": "Scenic hike through thousands of vermilion shrine gates winding up the sacred Mount Inari."},
            {"city": "Kyoto", "name": "Arashiyama Bamboo Grove & Monkey Park", "category": "Nature", "cost": 8.0, "duration": 120, "image": "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?auto=format&fit=crop&w=600&q=80", "desc": "Towering green bamboo stalks swaying in the breeze followed by feeding wild macaques on the hill."},
            {"city": "Kyoto", "name": "Authentic Gion Matcha Tea Ceremony", "category": "Culture", "cost": 35.0, "duration": 60, "image": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?auto=format&fit=crop&w=600&q=80", "desc": "Experience mindful zen hospitality and prepare premium powdered green tea with master wagashi sweets."},
            {"city": "Kyoto", "name": "Kinkaku-ji Golden Pavilion Visit", "category": "Sightseeing", "cost": 4.0, "duration": 60, "image": "https://images.unsplash.com/photo-1528360983277-13d401cdc186?auto=format&fit=crop&w=600&q=80", "desc": "Gaze upon the glittering Zen Buddhist temple covered in pure gold leaf reflecting over the Kyoko-chi pond."},

            # Paris
            {"city": "Paris", "name": "Louvre Museum Masterpieces Guided Tour", "category": "Sightseeing", "cost": 65.0, "duration": 180, "image": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?auto=format&fit=crop&w=600&q=80", "desc": "Skip the line to marvel at the Mona Lisa, Venus de Milo, and the Winged Victory of Samothrace."},
            {"city": "Paris", "name": "Seine River Sunset Cruise with Champagne", "category": "Relaxation", "cost": 40.0, "duration": 75, "image": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=600&q=80", "desc": "Glide under Pont Neuf and past the illuminated Eiffel Tower with a chilled glass of French Champagne."},
            {"city": "Paris", "name": "Montmartre Bohemian Artists & Sacre-Coeur Walk", "category": "Culture", "cost": 15.0, "duration": 120, "image": "https://images.unsplash.com/photo-1508050917292-1402283088ef?auto=format&fit=crop&w=600&q=80", "desc": "Explore cobblestone alleys, Place du Tertre portrait painters, and the majestic white basilica overlooking Paris."},
            {"city": "Paris", "name": "French Pastry & Croissant Baking Masterclass", "category": "Food & Dining", "cost": 95.0, "duration": 150, "image": "https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=600&q=80", "desc": "Learn the art of laminating buttery dough and baking authentic flaky French croissants and pains au chocolat."},

            # Rome
            {"city": "Rome", "name": "Colosseum & Roman Forum Gladiator Underground", "category": "Sightseeing", "cost": 55.0, "duration": 180, "image": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?auto=format&fit=crop&w=600&q=80", "desc": "Step onto the arena floor and descend into the subterranean tunnels where gladiators and beasts prepared."},
            {"city": "Rome", "name": "Trastevere Evening Food & Wine Walking Tour", "category": "Food & Dining", "cost": 75.0, "duration": 180, "image": "https://images.unsplash.com/photo-1533777857889-4be7c70b33f7?auto=format&fit=crop&w=600&q=80", "desc": "Sample Roman suppli, creamy cacio e pepe, artisanal charcuterie, and organic Tuscan wines."},
            {"city": "Rome", "name": "Vatican Museums & Sistine Chapel Tour", "category": "Culture", "cost": 60.0, "duration": 180, "image": "https://images.unsplash.com/photo-1543429776-2782fc8e1acd?auto=format&fit=crop&w=600&q=80", "desc": "Admire Michelangelo’s breathtaking ceiling frescos and Raphael’s Rooms inside the Papal Palace."},
            
            # Barcelona
            {"city": "Barcelona", "name": "Sagrada Familia Towers & Basilica Tour", "category": "Sightseeing", "cost": 42.0, "duration": 120, "image": "https://images.unsplash.com/photo-1583422409516-2895a77efded?auto=format&fit=crop&w=600&q=80", "desc": "Experience Antoni Gaudí's magnum opus with kaleidoscopic stained glass light and soaring stone columns."},
            {"city": "Barcelona", "name": "Park Güell Surreal Garden Promenade", "category": "Sightseeing", "cost": 15.0, "duration": 90, "image": "https://images.unsplash.com/photo-1564221710304-0b37c8b9d729?auto=format&fit=crop&w=600&q=80", "desc": "Marvel at the mosaic salamander fountain, serpentine ceramic benches, and panoramic views over the city."},
            {"city": "Barcelona", "name": "La Boqueria Market Tapas & Sangria Crawl", "category": "Food & Dining", "cost": 50.0, "duration": 120, "image": "https://images.unsplash.com/photo-1515443961218-a51367888e4b?auto=format&fit=crop&w=600&q=80", "desc": "Taste fresh Jamón Ibérico, patatas bravas, gambas al ajillo, and refreshing Spanish red sangria."},

            # Bali
            {"city": "Bali", "name": "Ubud Monkey Forest Sanctuary", "category": "Nature", "cost": 6.0, "duration": 90, "image": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=600&q=80", "desc": "Walk under moss-covered stone bridges and ancient banyan trees among hundreds of playful Balinese monkeys."},
            {"city": "Bali", "name": "Mount Batur Sunrise Volcano Trek", "category": "Adventure", "cost": 45.0, "duration": 300, "image": "https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?auto=format&fit=crop&w=600&q=80", "desc": "Hike through volcanic terrain under the starlit sky to catch an unforgettable sunrise above the clouds."},
            {"city": "Bali", "name": "Uluwatu Cliffside Temple & Kecak Fire Dance", "category": "Culture", "cost": 20.0, "duration": 120, "image": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=600&q=80", "desc": "Watch rhythmic chanting and fire dancers against the backdrop of crashing Indian Ocean waves at sunset."}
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
                    currency="USD",
                    estimated_duration_minutes=act["duration"],
                    popularity_score=90
                ))
        db.flush()
        
        # 4. Saved Destinations for Sarah & Marcus
        tokyo_inst = city_instances["Tokyo"]
        kyoto_inst = city_instances["Kyoto"]
        paris_inst = city_instances["Paris"]
        bali_inst = city_instances["Bali"]
        
        db.add_all([
            SavedDestination(user_id=sarah_user.id, city_id=tokyo_inst.id),
            SavedDestination(user_id=sarah_user.id, city_id=kyoto_inst.id),
            SavedDestination(user_id=sarah_user.id, city_id=bali_inst.id),
            SavedDestination(user_id=marcus_user.id, city_id=paris_inst.id),
        ])
        db.flush()
        
        # 5. Pre-built Trip 1: "Grand Japan Discovery" (Tokyo -> Kyoto)
        trip1 = Trip(
            owner_id=sarah_user.id,
            name="Grand Japan Discovery: Tokyo to Kyoto",
            description="A 7-day culinary, cultural, and photography voyage across Japan's most iconic neon streets and historic bamboo temples.",
            cover_photo_url="https://images.unsplash.com/photo-1503899036084-c55cdd92da26?auto=format&fit=crop&w=1200&q=80",
            start_date="2026-09-10",
            end_date="2026-09-16",
            status="upcoming",
            visibility="public",
            currency="USD",
            budget_threshold=3200.0,
            daily_budget_limit=600.0
        )
        db.add(trip1)
        db.flush()
        
        # Stop 1: Tokyo (Sep 10 - Sep 13)
        stop1 = TripStop(
            trip_id=trip1.id,
            city_id=tokyo_inst.id,
            start_date="2026-09-10",
            end_date="2026-09-13",
            position=0,
            notes="Staying in Shinjuku near the train station for easy metro connections."
        )
        # Stop 2: Kyoto (Sep 13 - Sep 16)
        stop2 = TripStop(
            trip_id=trip1.id,
            city_id=kyoto_inst.id,
            start_date="2026-09-13",
            end_date="2026-09-16",
            position=1,
            notes="Staying in a traditional Machiya guesthouse in Gion district."
        )
        db.add_all([stop1, stop2])
        db.flush()
        
        # Activities on Stop 1 (Tokyo)
        act1 = ItineraryActivity(
            stop_id=stop1.id,
            title="Tsukiji Outer Market Food & Street Eats",
            description="Morning breakfast tour tasting authentic sashimi, grilled wagyu, and tamagoyaki.",
            category="Food & Dining",
            date="2026-09-10",
            start_time="09:00",
            end_time="11:30",
            estimated_cost=45.0,
            currency="USD",
            position=0
        )
        act2 = ItineraryActivity(
            stop_id=stop1.id,
            title="teamLab Planets Immersive Digital Art",
            description="Walk barefoot through crystalline infinity rooms and water projections.",
            category="Sightseeing",
            date="2026-09-11",
            start_time="14:00",
            end_time="16:30",
            estimated_cost=38.0,
            currency="USD",
            position=1
        )
        act3 = ItineraryActivity(
            stop_id=stop1.id,
            title="Shibuya Sky Observation Deck at Sunset",
            description="Enjoy panoramic rooftop views overlooking the world's busiest pedestrian crossing.",
            category="Sightseeing",
            date="2026-09-12",
            start_time="17:30",
            end_time="19:00",
            estimated_cost=22.0,
            currency="USD",
            position=2
        )
        
        # Activities on Stop 2 (Kyoto)
        act4 = ItineraryActivity(
            stop_id=stop2.id,
            title="Fushimi Inari Shrine Morning Torii Hike",
            description="Early morning climb through the thousand vermilion torii gates to beat the crowds.",
            category="Culture",
            date="2026-09-14",
            start_time="07:30",
            end_time="10:30",
            estimated_cost=0.0,
            currency="USD",
            position=0
        )
        act5 = ItineraryActivity(
            stop_id=stop2.id,
            title="Gion Matcha Tea Ceremony Experience",
            description="Traditional Japanese tea masters explaining chanoyu etiquette and sweets.",
            category="Culture",
            date="2026-09-15",
            start_time="15:00",
            end_time="16:30",
            estimated_cost=35.0,
            currency="USD",
            position=1
        )
        db.add_all([act1, act2, act3, act4, act5])
        db.flush()
        
        # Cost entries for Trip 1
        costs_trip1 = [
            CostEntry(trip_id=trip1.id, stop_id=stop1.id, category="stay", amount=650.0, currency="USD", date="2026-09-10", description="Hotel Gracery Shinjuku (3 nights)", source="manual"),
            CostEntry(trip_id=trip1.id, stop_id=stop2.id, category="stay", amount=580.0, currency="USD", date="2026-09-13", description="Traditional Kyoto Machiya Ryokan (3 nights)", source="manual"),
            CostEntry(trip_id=trip1.id, category="transport", amount=260.0, currency="USD", date="2026-09-13", description="Shinkansen Bullet Train: Tokyo to Kyoto (Reserved)", source="manual"),
            CostEntry(trip_id=trip1.id, category="transport", amount=85.0, currency="USD", date="2026-09-10", description="Tokyo Metro Pasmo Card & Narita Express", source="manual"),
            CostEntry(trip_id=trip1.id, stop_id=stop1.id, itinerary_activity_id=act1.id, category="activities", amount=45.0, currency="USD", date="2026-09-10", description="Activity: Tsukiji Outer Market Food Tour", source="activity"),
            CostEntry(trip_id=trip1.id, stop_id=stop1.id, itinerary_activity_id=act2.id, category="activities", amount=38.0, currency="USD", date="2026-09-11", description="Activity: teamLab Planets", source="activity"),
            CostEntry(trip_id=trip1.id, stop_id=stop1.id, itinerary_activity_id=act3.id, category="activities", amount=22.0, currency="USD", date="2026-09-12", description="Activity: Shibuya Sky Observation Deck", source="activity"),
            CostEntry(trip_id=trip1.id, stop_id=stop2.id, itinerary_activity_id=act5.id, category="activities", amount=35.0, currency="USD", date="2026-09-15", description="Activity: Gion Matcha Tea Ceremony", source="activity"),
            CostEntry(trip_id=trip1.id, category="meals", amount=120.0, currency="USD", date="2026-09-11", description="Michelin Tonkatsu & Omakase Dinner in Ginza", source="manual"),
            CostEntry(trip_id=trip1.id, category="meals", amount=95.0, currency="USD", date="2026-09-14", description="Kaiseki Multi-course banquet in Kyoto", source="manual")
        ]
        db.add_all(costs_trip1)
        db.flush()
        
        # Share token for Trip 1
        share1 = TripShare(
            trip_id=trip1.id,
            share_token="japan-tokyo-kyoto-autumn-2026",
            is_active=True
        )
        db.add(share1)
        
        # Pre-built Trip 2: "Classic European Romance" (Marcus Chen)
        rome_inst = city_instances["Rome"]
        trip2 = Trip(
            owner_id=marcus_user.id,
            name="Classic European Romance: Paris & Rome",
            description="An exquisite week indulging in French pastries, Louvre art, Colosseum history, and Trastevere trattorias.",
            cover_photo_url="https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=1200&q=80",
            start_date="2026-10-01",
            end_date="2026-10-08",
            status="planning",
            visibility="public",
            currency="USD",
            budget_threshold=2800.0,
            daily_budget_limit=500.0
        )
        db.add(trip2)
        db.flush()
        
        stop_p = TripStop(trip_id=trip2.id, city_id=paris_inst.id, start_date="2026-10-01", end_date="2026-10-05", position=0, notes="Boutique hotel in Saint-Germain-des-Prés.")
        stop_r = TripStop(trip_id=trip2.id, city_id=rome_inst.id, start_date="2026-10-05", end_date="2026-10-08", position=1, notes="Near Piazza Navona.")
        db.add_all([stop_p, stop_r])
        db.flush()
        
        act_p1 = ItineraryActivity(stop_id=stop_p.id, title="Louvre Museum Guided Masterpieces", description="Mona Lisa and sculpture galleries.", category="Sightseeing", date="2026-10-02", start_time="10:00", end_time="13:00", estimated_cost=65.0, currency="USD", position=0)
        act_p2 = ItineraryActivity(stop_id=stop_p.id, title="Seine Sunset Champagne Cruise", description="Evening boat ride along historical bridges.", category="Relaxation", date="2026-10-03", start_time="18:30", end_time="20:00", estimated_cost=40.0, currency="USD", position=1)
        act_r1 = ItineraryActivity(stop_id=stop_r.id, title="Colosseum & Roman Forum Tour", description="Underground arena exploration.", category="Sightseeing", date="2026-10-06", start_time="09:30", end_time="12:30", estimated_cost=55.0, currency="USD", position=0)
        act_r2 = ItineraryActivity(stop_id=stop_r.id, title="Trastevere Food & Wine Walking Tour", description="Authentic pasta, gelato, and Italian wines.", category="Food & Dining", date="2026-10-07", start_time="18:00", end_time="21:00", estimated_cost=75.0, currency="USD", position=1)
        db.add_all([act_p1, act_p2, act_r1, act_r2])
        db.flush()
        
        costs_trip2 = [
            CostEntry(trip_id=trip2.id, stop_id=stop_p.id, category="stay", amount=720.0, currency="USD", date="2026-10-01", description="Paris Saint-Germain Hotel (4 nights)", source="manual"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r.id, category="stay", amount=540.0, currency="USD", date="2026-10-05", description="Rome Boutique Suites (3 nights)", source="manual"),
            CostEntry(trip_id=trip2.id, category="transport", amount=180.0, currency="USD", date="2026-10-05", description="Air France Flight: Paris CDG to Rome FCO", source="manual"),
            CostEntry(trip_id=trip2.id, stop_id=stop_p.id, itinerary_activity_id=act_p1.id, category="activities", amount=65.0, currency="USD", date="2026-10-02", description="Activity: Louvre Museum", source="activity"),
            CostEntry(trip_id=trip2.id, stop_id=stop_p.id, itinerary_activity_id=act_p2.id, category="activities", amount=40.0, currency="USD", date="2026-10-03", description="Activity: Seine Sunset Cruise", source="activity"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r.id, itinerary_activity_id=act_r1.id, category="activities", amount=55.0, currency="USD", date="2026-10-06", description="Activity: Colosseum Tour", source="activity"),
            CostEntry(trip_id=trip2.id, stop_id=stop_r.id, itinerary_activity_id=act_r2.id, category="activities", amount=75.0, currency="USD", date="2026-10-07", description="Activity: Trastevere Food Tour", source="activity"),
            CostEntry(trip_id=trip2.id, category="meals", amount=150.0, currency="USD", date="2026-10-04", description="Bistro Dinner & Fine Wine in Le Marais", source="manual"),
        ]
        db.add_all(costs_trip2)
        db.flush()
        
        share2 = TripShare(
            trip_id=trip2.id,
            share_token="paris-rome-autumn-getaway-2026",
            is_active=True
        )
        db.add(share2)
        
        db.commit()
        print("Database successfully seeded with users, destinations, activities, and rich community trips!")
    except Exception as e:
        db.rollback()
        print(f"Error during seeding: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
