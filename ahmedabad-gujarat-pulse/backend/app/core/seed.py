"""Idempotent database seeder for Ahmedabad & Gujarat Pulse."""

from datetime import date, datetime, timedelta, timezone
import os
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.advertisement import Advertisement
from app.models.article import Article, ArticleTranslation
from app.models.automation import AutomationSetting, NewsSource
from app.models.business import Business
from app.models.category import Category
from app.models.event import Event
from app.models.location import Location
from app.models.role import Role
from app.models.tag import ArticleTag, Tag
from app.models.user import User

ROLES_DEF = [
    ("Super Admin", "Full system access including role and admin management."),
    ("Admin", "Manage users, categories, events, businesses, and advertisements."),
    ("Editor", "Review, approve, reject, publish, and schedule articles."),
    ("Journalist", "Create articles, edit own drafts, and submit for review."),
    ("Content Manager", "Manage events, businesses, media, and promotions."),
    ("Reader", "Read articles, bookmark stories, and manage profile."),
]

LOCATIONS_DEF = [
    ("Ahmedabad", "Ahmedabad"),
    ("Surat", "Surat"),
    ("Vadodara", "Vadodara"),
    ("Rajkot", "Rajkot"),
    ("Gandhinagar", "Gandhinagar"),
    ("Bhavnagar", "Bhavnagar"),
    ("Anand", "Anand"),
    ("Jamnagar", "Jamnagar"),
]

CATEGORIES_DEF = [
    ("Ahmedabad", "ahmedabad", "AMC, civic governance, transit & neighborhoods"),
    ("Gujarat", "gujarat", "Regional bureaus across Gujarat cities"),
    ("India News", "india-news", "National policy, Supreme Court, railways & ISRO"),
    ("Politics", "politics", "Policy, governance & urban development"),
    ("Technology", "technology", "AI, semiconductors, IT & GCC hubs"),
    ("AI & Artificial Intelligence", "ai-artificial-intelligence", "Generative AI, LLMs, policy & research"),
    ("Startups", "startups", "GIFT City, Prahladnagar & Gujarat founders"),
    ("Education", "education", "Universities, research & fellowships"),
    ("Events", "events", "Concerts, college fests, workshops & exhibitions"),
    ("Food & Cafés", "food-cafes", "Specialty roasteries & heritage street food"),
    ("Student Life", "student-life", "Exams, scholarships & student housing"),
    ("Business", "business", "Industry, exports, maritime & manufacturing"),
    ("Local Business", "local-business", "MSMEs, textile hubs, retail & regional enterprises"),
]

SEED_NEWS_SOURCES = [
    (
        "The Hindu — National",
        "rss",
        "https://www.thehindu.com/news/national/feeder/default.rss",
        "india-news",
        "Ahmedabad",
        45,
        True,
    ),
    (
        "The Hindu — Science & Technology",
        "rss",
        "https://www.thehindu.com/sci-tech/technology/feeder/default.rss",
        "technology",
        "Gandhinagar",
        45,
        True,
    ),
    (
        "Indian Express — Ahmedabad & Cities",
        "rss",
        "https://indianexpress.com/section/cities/ahmedabad/feed/",
        "ahmedabad",
        "Ahmedabad",
        30,
        True,
    ),
    (
        "Economic Times — Startups & Tech",
        "rss",
        "https://economictimes.indiatimes.com/tech/rssfeeds/13357270.cms",
        "startups",
        "Gandhinagar",
        60,
        True,
    ),
    (
        "Press Information Bureau (PIB India)",
        "rss",
        "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
        "gujarat",
        "Gandhinagar",
        60,
        True,
    ),
]

SEED_ARTICLES = [
    {
        "slug": "ahmedabad-metro-phase-2-riverfront-east-west-interchange",
        "category": "Ahmedabad",
        "sub_topic": "infrastructure",
        "city": "Ahmedabad",
        "language": "en",
        "is_breaking": True,
        "is_featured": True,
        "hero_rank": 1,
        "published_at": "2026-12-18T07:30:00+05:30",
        "reading_time": 5,
        "author_name": "Meera Desai",
        "author_role": "Senior Civic Correspondent",
        "author_desk": "Ahmedabad Bureau",
        "image": "https://images.unsplash.com/photo-1587474260584-136574528ed5?auto=format&fit=crop&w=1200&q=80",
        "caption": "Morning commuters along the Sabarmati corridor as phase-wise transit integration accelerates across Ahmedabad.",
        "tags": ["Metro Phase 2", "Sabarmati Riverfront", "AMC", "Transit", "Gandhinagar"],
        "translations": {
            "en": (
                "Sabarmati Riverfront Phase 3 & Metro Corridor Integration Cuts Motera–GIFT City Commute to 28 Minutes",
                "GMRC and Ahmedabad Municipal Corporation unveil synchronized feeder buses, pedestrian skywalks, and unified smart-card ticketing linking Old City stations to Gandhinagar IT hubs.",
                [
                    "Commuters traveling daily between central Ahmedabad and the burgeoning financial district at GIFT City are set to save up to 40 minutes per trip following the rollout of synchronized Metro feeder routes and upgraded pedestrian interchanges along the Sabarmati Riverfront.",
                    "Officials at the Gujarat Metro Rail Corporation (GMRC) confirmed that train frequency during peak morning (8:30 AM – 11:00 AM) and evening (5:30 PM – 8:30 PM) windows has been tightened to every nine minutes on the Motera–Sector 1–GIFT City stretch.",
                    "Alongside rail capacity, the Ahmedabad Municipal Corporation (AMC) has introduced 24 electric mini-feeder buses operating from Old High Court, Paldi, and Vadaj stations directly into Navrangpura university zones and Prahladnagar office parks.",
                ],
            ),
            "gu": (
                "સાબરમતી રિવરફ્રન્ટ ફેઝ-3 અને મેટ્રો કોરિડોર જોડાણથી મોટેરા–ગિફ્ટ સિટીની મુસાફરી 28 મિનિટમાં",
                "GMRC અને AMC દ્વારા ફીડર બસ, સ્કાયવોક અને યુનિફાઇડ સ્માર્ટ કાર્ડ ટિકિટિંગ શરૂ કરી જૂના શહેરને ગાંધીનગર સાથે જોડવામાં આવ્યું.",
                [],
            ),
            "hinglish": (
                "Sabarmati Riverfront Phase 3 aur Metro link se Motera–GIFT City commute sirf 28 minute ka hua",
                "GMRC aur AMC ne feeder buses, pedestrian skywalks aur unified smart-card launch kiya jo Old City ko Gandhinagar se jodta hai.",
                [],
            ),
        },
    },
    {
        "slug": "gift-city-gandhinagar-ai-fintech-regulatory-sandbox-2026",
        "category": "Startups",
        "sub_topic": "fintech",
        "city": "Gandhinagar",
        "language": "en",
        "is_breaking": True,
        "is_featured": True,
        "hero_rank": 2,
        "published_at": "2026-12-18T06:45:00+05:30",
        "reading_time": 4,
        "author_name": "Rohan Parikh",
        "author_role": "Tech & Venture Editor",
        "author_desk": "Gandhinagar Desk",
        "image": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1000&q=80",
        "caption": "Commercial towers inside GIFT City IFSC zone where new AI compliance and cross-border fintech cohorts are based.",
        "tags": ["GIFT City", "Startups", "Fintech", "AI", "Gandhinagar"],
        "translations": {
            "en": (
                "GIFT City Opens Fast-Track AI Fintech Sandbox for 35 Gujarat & Global Early-Stage Startups",
                "Selected cohorts gain cross-border treasury pilots, cloud GPU credits, and direct mentorship from IFSCA policy leads in Gandhinagar.",
                [
                    "The International Financial Services Centres Authority (IFSCA) at GIFT City has announced its largest winter cohort yet, welcoming 35 early-stage fintech and RegTech startups.",
                    "Twelve of the shortlisted teams are founded by alumni from IIM Ahmedabad, DAIICT Gandhinagar, and SVNIT Surat.",
                ],
            ),
            "gu": (
                "ગિફ્ટ સિટીએ ગુજરાત અને વૈશ્વિક 35 સ્ટાર્ટઅપ્સ માટે ફાસ્ટ-ટ્રેક AI ફિનટેક સેન્ડબોક્સ શરૂ કર્યું",
                "પસંદગી પામેલા સ્ટાર્ટઅપ્સને ક્રોસ-બોર્ડર ટ્રેઝરી પાયલોટ, GPU ક્રેડિટ્સ અને IFSCA નિષ્ણાતોનું માર્ગદર્શન મળશે.",
                [],
            ),
            "hinglish": (
                "GIFT City ne 35 Gujarat aur global startups ke liye fast-track AI Fintech Sandbox khola",
                "Selected startups ko cross-border treasury pilots, GPU credits aur IFSCA mentorship milegi.",
                [],
            ),
        },
    },
    {
        "slug": "surat-diamond-bourse-automated-ai-grading-solar-campus",
        "category": "Gujarat",
        "sub_topic": "Surat",
        "city": "Surat",
        "language": "en",
        "is_breaking": False,
        "is_featured": True,
        "hero_rank": 3,
        "published_at": "2026-12-17T18:20:00+05:30",
        "reading_time": 4,
        "author_name": "Kajal Patel",
        "author_role": "South Gujarat Bureau Chief",
        "author_desk": "Surat Bureau",
        "image": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1000&q=80",
        "caption": "Precision optical scanning labs inside Surat’s expanding gem and industrial technology belt.",
        "tags": ["Surat", "Diamond Bourse", "AI", "Exports", "Business"],
        "translations": {
            "en": (
                "Surat Exporters Adopt Indigenous AI Optical Grading Labs Inside Khajod Complex",
                "Mid-sized polishing houses report 30% faster turnaround on export certification as Surat combines traditional craftsmanship with machine vision.",
                [
                    "Inside Surat’s Khajod commercial hub, a wave of domestic optical inspection startups is transforming how rough and polished stones are graded prior to international dispatch.",
                    "Trade associations in Varachha and Mahidharpura say shared lab access has lowered certification costs for younger entrepreneurs.",
                ],
            ),
            "gu": (
                "સુરતના નિકાસકારોએ ખજોદ કોમ્પ્લેક્સમાં સ્વદેશી AI ઓપ્ટિકલ ગ્રેડિંગ લેબ્સ અપનાવ્યા",
                "મધ્યમ કદના યુનિટ્સમાં મશીન વિઝન ટેક્નોલોજીથી નિકાસ પ્રમાણપત્ર પ્રક્રિયામાં 30% ઝડપ નોંધાઈ.",
                [],
            ),
            "hinglish": (
                "Surat exporters ne Khajod complex mein indigenous AI optical grading labs shuru kiye",
                "Machine vision technology se Surat ke mid-sized polishing units mein certification 30% fast hua hai.",
                [],
            ),
        },
    },
    {
        "slug": "amc-sindhu-bhavan-road-pedestrian-plaza-parking-plan",
        "category": "Ahmedabad",
        "sub_topic": "civic",
        "city": "Ahmedabad",
        "language": "gu",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-18T09:15:00+05:30",
        "reading_time": 3,
        "author_name": "Dhruv Trivedi",
        "author_role": "Urban Affairs Reporter",
        "author_desk": "Ahmedabad Bureau",
        "image": "https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=1000&q=80",
        "caption": "Evening café and retail stretch along Sindhu Bhavan Road in west Ahmedabad.",
        "tags": ["Sindhu Bhavan Road", "AMC", "Parking", "Ahmedabad", "Civic"],
        "translations": {
            "en": (
                "AMC Approves Weekend Pedestrian-Only Zones & Multi-Level Smart Parking on Sindhu Bhavan Road",
                "New evening traffic calming between Pakwan Cross Road and Taj Skyline aims to curb double-parking while supporting west Ahmedabad’s café economy.",
                [
                    "Responding to mounting weekend congestion along west Ahmedabad’s busiest dining corridor, the AMC Standing Committee cleared a ₹42-crore streetscape redesign for Sindhu Bhavan Road.",
                    "Two service pockets will convert into vehicle-free evening plazas from Friday 7 PM to Sunday 11 PM, backed by automated parking bays off Bodakdev.",
                ],
            ),
            "gu": (
                "AMC દ્વારા સિંધુ ભવન રોડ પર વીકએન્ડ પેડેસ્ટ્રિયન ઝોન અને મલ્ટિ-લેવલ સ્માર્ટ પાર્કિંગને મંજૂરી",
                "પકવાન ચાર રસ્તાથી તાજ સ્કાયલાઇન સુધી ટ્રાફિક નિયંત્રણ અને વોકેબલ પ્લાઝાથી નાગરિકોને રાહત મળશે.",
                [],
            ),
            "hinglish": (
                "AMC ne Sindhu Bhavan Road par weekend pedestrian zone aur smart parking approve kiya",
                "Pakwan Cross Road se Taj Skyline tak evening pedestrian plaza aur app-based parking slots milenge.",
                [],
            ),
        },
    },
    {
        "slug": "dholera-sanand-semiconductor-fab-engineering-curriculum-gujarat",
        "category": "Technology",
        "sub_topic": "semiconductors",
        "city": "Ahmedabad",
        "language": "en",
        "is_breaking": True,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-17T16:00:00+05:30",
        "reading_time": 5,
        "author_name": "Ananya Joshi",
        "author_role": "Industry & Tech Correspondent",
        "author_desk": "Ahmedabad–Sanand Desk",
        "image": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1000&q=80",
        "caption": "Cleanroom and wafer testing infrastructure expanding across the Sanand–Dholera industrial belt.",
        "tags": ["Sanand", "Dholera", "Semiconductors", "GTU", "Technology"],
        "translations": {
            "en": (
                "Sanand & Dholera Chip Plants Partner With 14 Gujarat Engineering Colleges for Cleanroom Labs",
                "New VLSI and OSAT apprenticeship tracks will train 4,500 Gujarat graduates locally before commercial wafer assembly ramps up in 2027.",
                [
                    "As construction accelerates across semiconductor assembly and testing sites in Sanand GIDC and Dholera SIR, consortium partners have signed curriculum agreements with 14 Gujarat universities.",
                    "Students in Ahmedabad, Vadodara, Rajkot, and Surat will complete mandatory 16-week cleanroom simulations and reliability testing modules.",
                ],
            ),
            "gu": (
                "સાણંદ અને ધોલેરા ચિપ પ્લાન્ટ્સ ક્લીનરૂમ લેબ્સ માટે ગુજરાતની 14 એન્જિનિયરિંગ કોલેજો સાથે જોડાયા",
                "નવા VLSI અને OSAT તાલીમ કાર્યક્રમ હેઠળ 4,500 વિદ્યાર્થીઓને સ્થાનિક સ્તરે રોજગાર તૈયાર કરાશે.",
                [],
            ),
            "hinglish": (
                "Sanand aur Dholera chip plants ne 14 Gujarat engineering colleges ke saath cleanroom labs launch kiye",
                "VLSI aur OSAT tracks se 4,500 Gujarat students ko 2027 se pehle hands-on chip training milegi.",
                [],
            ),
        },
    },
    {
        "slug": "vadodara-savli-halol-ev-components-aerospace-expansion",
        "category": "Business",
        "sub_topic": "manufacturing",
        "city": "Vadodara",
        "language": "en",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-17T14:10:00+05:30",
        "reading_time": 4,
        "author_name": "Siddharth Mehta",
        "author_role": "Business & Economy Writer",
        "author_desk": "Vadodara Bureau",
        "image": "https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&w=1000&q=80",
        "caption": "Precision CNC and composite assembly facilities operating in the Vadodara–Savli industrial zone.",
        "tags": ["Vadodara", "Savli", "EV", "Aerospace", "Business"],
        "translations": {
            "en": (
                "Vadodara–Savli Belt Draws ₹2,800 Crore in New EV Powertrain & Precision Aerospace Orders",
                "Mid-cap engineering suppliers in Makarpura and Savli GIDC pivot from legacy auto parts to high-margin battery enclosures and avionics harnesses.",
                [
                    "Central Gujarat’s manufacturing backbone around Vadodara is experiencing a quiet structural upgrade as Tier-1 engineering firms secure multi-year export contracts.",
                ],
            ),
            "gu": (
                "વડોદરા–સાવલી બેલ્ટમાં EV પાવરટ્રેન અને એરોસ્પેસ ક્ષેત્રે ₹2,800 કરોડના નવા ઓર્ડર",
                "મકરપુરા અને સાવલી GIDC ના ઉદ્યોગો હવે બેટરી એન્ક્લોઝર અને એવિઓનિક્સ હાર્નેસ તરફ વળ્યા.",
                [],
            ),
            "hinglish": (
                "Vadodara–Savli belt mein EV powertrain aur precision aerospace ke ₹2,800 crore ke naye orders aaye",
                "Makarpura aur Savli ke suppliers ab EV battery enclosures aur avionics components export kar rahe hain.",
                [],
            ),
        },
    },
    {
        "slug": "rajkot-metoda-gidc-rooftop-solar-foundry-transition",
        "category": "Gujarat",
        "sub_topic": "Rajkot",
        "city": "Rajkot",
        "language": "gu",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-16T19:00:00+05:30",
        "reading_time": 3,
        "author_name": "Harshil Jadeja",
        "author_role": "Saurashtra Correspondent",
        "author_desk": "Rajkot Bureau",
        "image": "https://images.unsplash.com/photo-1509391366360-2e959784a276?auto=format&fit=crop&w=1000&q=80",
        "caption": "Industrial rooftop solar arrays powering precision engineering units across Saurashtra.",
        "tags": ["Rajkot", "Saurashtra", "Solar", "MSME", "Manufacturing"],
        "translations": {
            "en": (
                "Rajkot’s Metoda & Shapar MSMEs Cut Power Bills 38% With Shared Industrial Solar Microgrids",
                "Over 180 casting and machine-tool units in Saurashtra adopt group captive renewable energy to meet European carbon border norms.",
                [
                    "Engineering clusters in Rajkot’s Metoda and Shapar-Veraval estates have banded together to commission shared solar-plus-storage feeders.",
                ],
            ),
            "gu": (
                "રાજકોટના મેટોડા અને શાપરના MSME ઉદ્યોગોએ શેર્ડ સોલાર માઇક્રોગ્રીડથી વીજ બિલ 38% ઘટાડ્યું",
                "સૌરાષ્ટ્રના 180થી વધુ કાસ્ટિંગ યુનિટ્સે યુરોપિયન નિકાસ ધોરણો માટે ગ્રીન એનર્જી અપનાવી.",
                [],
            ),
            "hinglish": (
                "Rajkot ke Metoda aur Shapar MSMEs ne shared solar microgrids se bijli bill 38% kam kiya",
                "180 se zyada casting units ne European export norms meet karne ke liye green power adopt ki.",
                [],
            ),
        },
    },
    {
        "slug": "gandhinagar-urban-governance-stormwater-mobility-allocation",
        "category": "Politics",
        "sub_topic": "policy",
        "city": "Gandhinagar",
        "language": "en",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-16T15:40:00+05:30",
        "reading_time": 4,
        "author_name": "Nidhi Vyas",
        "author_role": "Political & Policy Editor",
        "author_desk": "Gandhinagar Sachivalaya",
        "image": "https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?auto=format&fit=crop&w=1000&q=80",
        "caption": "Policy briefings from Gandhinagar outline multi-city drainage and electric bus grants for 2027.",
        "tags": ["Politics", "Gandhinagar", "Urban Policy", "Municipal", "Budget"],
        "translations": {
            "en": (
                "Gujarat Urban Development Clears ₹6,400-Crore Climate Drainage & Electric Bus Package for 8 Cities",
                "Ahmedabad, Surat, Vadodara, Rajkot, and Bhavnagar will receive ring-fenced grants for monsoon flood sensors and 900 zero-emission city buses.",
                [
                    "The Gujarat Urban Development Department approved targeted capital disbursements aimed at eliminating chronic monsoon waterlogging across eight municipal corporations.",
                ],
            ),
            "gu": (
                "ગુજરાત શહેરી વિકાસ વિભાગે 8 શહેરો માટે ₹6,400 કરોડના સ્ટોર્મવોટર અને ઇલેક્ટ્રિક બસ પેકેજને મંજૂરી આપી",
                "અમદાવાદ, સુરત, વડોદરા, રાજકોટ અને ભાવનગરને ચોમાસાના ફ્લડ સેન્સર અને 900 ઇ-બસ માટે ફંડ મળશે.",
                [],
            ),
            "hinglish": (
                "Gujarat Urban Development ne 8 cities ke liye ₹6,400 crore ka drainage aur electric bus package clear kiya",
                "Ahmedabad, Surat, Vadodara, Rajkot aur Bhavnagar ko flood sensors aur 900 e-buses milengi.",
                [],
            ),
        },
    },
    {
        "slug": "ahmedabad-prahladnagar-logistics-ai-startup-series-a",
        "category": "Startups",
        "sub_topic": "saas",
        "city": "Ahmedabad",
        "language": "hinglish",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-16T11:30:00+05:30",
        "reading_time": 4,
        "author_name": "Rohan Parikh",
        "author_role": "Tech & Venture Editor",
        "author_desk": "Ahmedabad Startup Desk",
        "image": "https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=1000&q=80",
        "caption": "Engineering and product teams inside a Prahladnagar tech workspace in Ahmedabad.",
        "tags": ["Startups", "Prahladnagar", "SaaS", "Funding", "Ahmedabad"],
        "translations": {
            "en": (
                "Prahladnagar SaaS Startup Kargoflow Raises $11M Series A to Automate Gujarat Port-to-Factory Freight",
                "Founded by former Nirma University graduates, the platform connects Mundra and Hazira container tracking directly to SME factory ERP dashboards.",
                [
                    "A homegrown B2B logistics software venture headquartered off 100 Feet Road in Prahladnagar has closed an $11 million Series A round.",
                ],
            ),
            "gu": (
                "પ્રહલાદનગરના SaaS સ્ટાર્ટઅપ કાર્ગોફ્લોએ પોર્ટ-ટુ-ફેક્ટરી ફ્રેઇટ માટે $11 મિલિયનનું ફંડિંગ મેળવ્યું",
                "નિરમા યુનિવર્સિટીના ભૂતપૂર્વ વિદ્યાર્થીઓનું પ્લેટફોર્મ મુંદ્રા અને હજીરા પોર્ટને ફેક્ટરી ERP સાથે જોડે છે.",
                [],
            ),
            "hinglish": (
                "Prahladnagar ke SaaS startup Kargoflow ne Gujarat freight automation ke liye $11M Series A raise kiya",
                "Nirma University alumni ka yeh platform Mundra aur Hazira ports ko SME factory ERP se jodta hai.",
                [],
            ),
        },
    },
    {
        "slug": "ahmedabad-specialty-coffee-micro-roasteries-sindhu-bhavan-navrangpura",
        "category": "Food & Cafés",
        "sub_topic": "cafes",
        "city": "Ahmedabad",
        "language": "hinglish",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-18T10:20:00+05:30",
        "reading_time": 4,
        "author_name": "Zoya Merchant",
        "author_role": "Culture & Food Critic",
        "author_desk": "Ahmedabad Lifestyle Desk",
        "image": "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=1000&q=80",
        "caption": "Pour-over bars and courtyard seating are drawing late-evening crowds across Navrangpura and SBR.",
        "tags": ["Food & Cafés", "Coffee", "Sindhu Bhavan", "Navrangpura", "Ahmedabad"],
        "translations": {
            "en": (
                "Inside Ahmedabad’s New Micro-Roastery Boom: 7 Must-Visit Courtyard Cafés From Navrangpura to SBR",
                "Single-estate Chikmagalur pour-overs, artisanal khakhra-hummus plates, and quiet co-working corners redefine the city’s evening hangout map.",
                [
                    "Ahmedabad’s café culture has evolved rapidly into serious small-batch roasting, fermented sourdough menus, and architect-designed brick courtyards.",
                ],
            ),
            "gu": (
                "અમદાવાદનો નવો માઇક્રો-રોસ્ટરી ટ્રેન્ડ: નવરંગપુરાથી SBR સુધીના 7 શ્રેષ્ઠ કોર્ટયાર્ડ કાફે",
                "સિંગલ-એસ્ટેટ કોફી, આર્ટિઝનલ નાસ્તા અને શાંત કો-વર્કિંગ કોર્નર્સ શહેરના યુવાનોમાં લોકપ્રિય બન્યા.",
                [],
            ),
            "hinglish": (
                "Ahmedabad ka naya micro-roastery boom: Navrangpura se SBR tak 7 best courtyard cafés",
                "Single-estate pour-overs, fusion snacks aur peaceful co-working spaces ab city ki nayi pehchan hain.",
                [],
            ),
        },
    },
    {
        "slug": "gtu-gujarat-university-winter-exam-timetable-mysy-scholarship-2026",
        "category": "Student Life",
        "sub_topic": "exams",
        "city": "Ahmedabad",
        "language": "hinglish",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-18T08:00:00+05:30",
        "reading_time": 4,
        "author_name": "Pranav Solanki",
        "author_role": "Campus & Education Reporter",
        "author_desk": "University Desk",
        "image": "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=1000&q=80",
        "caption": "Students reviewing exam schedules and scholarship circulars across Navrangpura’s university belt.",
        "tags": ["GTU", "Gujarat University", "Exams", "MYSY", "Student Life"],
        "translations": {
            "en": (
                "GTU & Gujarat University Release Winter Semester Schedules; MYSY Scholarship Renewal Window Extended",
                "Check key hall-ticket download dates, revised practical assessment rules, and hostel verification checklists for first-year and final-year students.",
                [
                    "Students across Ahmedabad, Gandhinagar, and affiliated colleges statewide have an extra 15 days to complete online renewal uploads under MYSY.",
                ],
            ),
            "gu": (
                "GTU અને ગુજરાત યુનિવર્સિટીએ વિન્ટર સેમેસ્ટરનું ટાઇમટેબલ જાહેર કર્યું; MYSY શિષ્યવૃત્તિ રિન્યુઅલ મુદત વધી",
                "હોલ-ટિકિટ ડાઉનલોડ તારીખો, પ્રેક્ટિકલ નિયમો અને હોસ્ટેલ વેરિફિકેશન ચેકલિસ્ટ અહીં જુઓ.",
                [],
            ),
            "hinglish": (
                "GTU aur Gujarat University ke Winter Exam schedules out; MYSY scholarship deadline extend hui",
                "Hall ticket dates, practical guidelines aur hostel verification checklist ek hi jagah dekho.",
                [],
            ),
        },
    },
    {
        "slug": "cept-nid-iima-joint-urban-design-ai-fellowship-ahmedabad",
        "category": "Education",
        "sub_topic": "higher-education",
        "city": "Ahmedabad",
        "language": "en",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-17T10:15:00+05:30",
        "reading_time": 3,
        "author_name": "Pranav Solanki",
        "author_role": "Campus & Education Reporter",
        "author_desk": "Education Desk",
        "image": "https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=1000&q=80",
        "caption": "Interdisciplinary studio sessions bringing urban planners, designers, and policy scholars together.",
        "tags": ["CEPT", "NID", "IIMA", "Education", "Fellowship"],
        "translations": {
            "en": (
                "CEPT, NID & IIM Ahmedabad Launch Joint Urban Climate & Civic Design Studio for 2027 Cohort",
                "Cross-campus fellows will tackle heat-island mitigation, transit signage, and low-cost cooling shelters across Gujarat towns.",
                [
                    "CEPT University, NID, and IIM Ahmedabad are pooling faculty and studio labs for a 12-week cross-disciplinary civic fellowship.",
                ],
            ),
            "gu": (
                "CEPT, NID અને IIM અમદાવાદે 2027 માટે સંયુક્ત અર્બન ક્લાઇમેટ અને સિવિક ડિઝાઇન સ્ટુડિયો શરૂ કર્યો",
                "ફેલોઝ ગુજરાતના શહેરોમાં હીટ-આઇલેન્ડ ઘટાડા અને ટ્રાન્ઝિટ સાઇનેજ પ્રોજેક્ટ્સ પર કામ કરશે.",
                [],
            ),
            "hinglish": (
                "CEPT, NID aur IIM Ahmedabad ne 2027 ke liye joint Urban Climate & Civic Design Studio launch kiya",
                "Students heat-island cooling shelters aur city transit design projects par kaam karenge.",
                [],
            ),
        },
    },
    {
        "slug": "sabarmati-riverfront-winter-indie-music-crafts-festival-ahmedabad",
        "category": "Events",
        "sub_topic": "Music",
        "city": "Ahmedabad",
        "language": "en",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-18T09:45:00+05:30",
        "reading_time": 3,
        "author_name": "Kavya Bhatt",
        "author_role": "Arts & Events Editor",
        "author_desk": "Culture Desk",
        "image": "https://images.unsplash.com/photo-1501281668745-f7f57925c3b4?auto=format&fit=crop&w=1000&q=80",
        "caption": "Open-air evening concerts and artisan pop-ups along the Sabarmati Riverfront Event Centre.",
        "tags": ["Events", "Music", "Riverfront", "Weekend", "Ahmedabad"],
        "translations": {
            "en": (
                "Winter Pulse Weekend: Indie Folk Bands, Kutch Craft Pop-Ups & Poetry Nights Take Over Riverfront",
                "Three days of acoustic sets, Ajrakh block-print workshops, and sunset food stalls kick off Friday evening with free student entry passes.",
                [
                    "Ahmedabad’s winter cultural calendar peaks this weekend as the Sabarmati Riverfront Event Centre hosts 18 regional indie acts and 40 artisan booths.",
                ],
            ),
            "gu": (
                "વિન્ટર પલ્સ વીકએન્ડ: રિવરફ્રન્ટ ખાતે ઇન્ડી ફોક મ્યુઝિક, કચ્છ ક્રાફ્ટ અને પોએટ્રી નાઇટ્સની રમઝટ",
                "ત્રણ દિવસના ફેસ્ટિવલમાં અજરખ વર્કશોપ, એકોસ્ટિક બેન્ડ્સ અને વિદ્યાર્થીઓ માટે ખાસ એન્ટ્રી પાસ.",
                [],
            ),
            "hinglish": (
                "Winter Pulse Weekend: Riverfront par indie bands, Kutch craft stalls aur poetry nights",
                "Teen din ke fest mein acoustic sets, Ajrakh workshops aur students ke liye free entry passes hain.",
                [],
            ),
        },
    },
    {
        "slug": "bhavnagar-alang-green-steel-recycling-certifications-2026",
        "category": "Business",
        "sub_topic": "maritime",
        "city": "Bhavnagar",
        "language": "en",
        "is_breaking": False,
        "is_featured": False,
        "hero_rank": None,
        "published_at": "2026-12-14T16:40:00+05:30",
        "reading_time": 4,
        "author_name": "Harshil Jadeja",
        "author_role": "Saurashtra Correspondent",
        "author_desk": "Bhavnagar Bureau",
        "image": "https://images.unsplash.com/photo-1494412574643-ff11b0a5c1c3?auto=format&fit=crop&w=1000&q=80",
        "caption": "Modernized impermeable dry-dock yards along the Bhavnagar–Alang coastline.",
        "tags": ["Bhavnagar", "Alang", "Green Steel", "Maritime", "Business"],
        "translations": {
            "en": (
                "Bhavnagar’s Alang Yards Cross 105 Hong Kong Convention-Compliant Green Ship-Recycling Plots",
                "Zero-leakage concrete floors and circular steel re-rolling in Sihor position Saurashtra for European maritime dismantling contracts.",
                [
                    "Alang’s transformation into a globally audited circular-steel hub reached a new milestone as three additional yards completed Hong Kong Convention upgrades.",
                ],
            ),
            "gu": (
                "ભાવનગરના અલંગ યાર્ડે 105 હોંગકોંગ કન્વેન્શન પ્રમાણિત ગ્રીન પ્લોટ્સનો આંકડો પાર કર્યો",
                "સિહોર સ્ટીલ રી-રોલિંગ અને ઝીરો-લીકેજ ફ્લોરિંગથી યુરોપિયન કોન્ટ્રાક્ટ્સમાં વધારો થશે.",
                [],
            ),
            "hinglish": (
                "Bhavnagar ke Alang yards mein 105 green ship-recycling plots Hong Kong Convention certified hue",
                "Zero-leakage yards aur circular steel processing se European shipping contracts mil rahe hain.",
                [],
            ),
        },
    },
]

SEED_EVENTS = [
    {
        "title": "Sabarmati Indie Folk & Crafts Night",
        "event_type": "Music",
        "city": "Ahmedabad",
        "venue": "Sabarmati Riverfront Event Centre, Paldi",
        "event_date": date(2026, 12, 20),
        "event_time": "6:30 PM – 10:30 PM",
        "price_label": "₹299 (Free for verified students)",
        "image": "https://images.unsplash.com/photo-1501281668745-f7f57925c3b4?auto=format&fit=crop&w=900&q=80",
        "description": "Acoustic folk-rock sets from Gujarat indie bands alongside Kutch Ajrakh artisans and riverside street kitchens.",
    },
    {
        "title": "IIM Ahmedabad Cultural & Startup Showcase",
        "event_type": "Cultural",
        "city": "Ahmedabad",
        "venue": "Louis Kahn Plaza, Vastrapur",
        "event_date": date(2026, 12, 22),
        "event_time": "10:00 AM – 9:00 PM",
        "price_label": "₹499 Day Pass",
        "image": "https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=900&q=80",
        "description": "Inter-collegiate debates, live band battle, founder fireside chats, and winter theatre performances.",
    },
    {
        "title": "Gujarat AI & Robotics Hands-On Expo",
        "event_type": "Workshop",
        "city": "Ahmedabad",
        "venue": "Gujarat Science City, Sola",
        "event_date": date(2026, 12, 24),
        "event_time": "11:00 AM – 6:00 PM",
        "price_label": "₹150 Entry",
        "image": "https://images.unsplash.com/photo-1485827404703-89b55fcc595e?auto=format&fit=crop&w=900&q=80",
        "description": "Live drone navigation demos, student rover competitions, and weekend workshops for school & college makers.",
    },
    {
        "title": "Surat Sustainable Weaves & Design Conclave",
        "event_type": "Exhibition",
        "city": "Surat",
        "venue": "SIECC, Sarsana, Surat",
        "event_date": date(2026, 12, 27),
        "event_time": "10:30 AM – 7:00 PM",
        "price_label": "Free Registration",
        "image": "https://images.unsplash.com/photo-1558769132-cb1aea458c5e?auto=format&fit=crop&w=900&q=80",
        "description": "Exhibition spotlighting zero-water dyeing tech, circular fabrics, and young fashion graduates from South Gujarat.",
    },
    {
        "title": "Sayaji Baug Morning Sketch & Heritage Walk",
        "event_type": "Community",
        "city": "Vadodara",
        "venue": "Kamati Baug Bandstand, Vadodara",
        "event_date": date(2026, 12, 28),
        "event_time": "7:30 AM – 10:00 AM",
        "price_label": "Free Community Meet",
        "image": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?auto=format&fit=crop&w=900&q=80",
        "description": "Guided architectural sketching walk hosted by local illustrators and MSU fine arts alumni.",
    },
]

SEED_BUSINESSES = [
    {
        "business_name": "Pol & Pour Micro-Roastery",
        "category": "Cafe",
        "neighborhood": "Navrangpura (Near CEPT)",
        "city": "Ahmedabad",
        "specialty": "Chikmagalur Pour-Over & Jaggery Cold Foam",
        "price_for_two": "₹650",
        "rating": "4.8",
        "badge": "Editor’s Pick",
        "address": "14 Heritage Courtyard, Navrangpura, Ahmedabad",
        "image": "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=900&q=80",
        "description": "Quiet red-brick courtyard, fast Wi-Fi, power outlets at every table, open till 11:30 PM.",
    },
    {
        "business_name": "Banyan Table & Bakery",
        "category": "Cafe",
        "neighborhood": "Sindhu Bhavan Road",
        "city": "Ahmedabad",
        "specialty": "Sourdough Tartines & Iced Matcha",
        "price_for_two": "₹950",
        "rating": "4.7",
        "badge": "New Opening",
        "address": "Sindhu Bhavan Road, Bodakdev, Ahmedabad",
        "image": "https://images.unsplash.com/photo-1554118811-1e0d58224f24?auto=format&fit=crop&w=900&q=80",
        "description": "Outdoor neem-shaded patio with fresh morning croissants and zero-sugar cold-pressed juices.",
    },
    {
        "business_name": "Swati & Heritage Night Walk Stop",
        "category": "Restaurant",
        "neighborhood": "Law Garden / Old City",
        "city": "Ahmedabad",
        "specialty": "Live Farsan, Handvo & Saffron Kulfi",
        "price_for_two": "₹450",
        "rating": "4.9",
        "badge": "Local Classic",
        "address": "Panchavati Cross Road, Law Garden, Ahmedabad",
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=900&q=80",
        "description": "Essential late-evening family stop celebrating authentic Gujarati comfort dishes.",
    },
    {
        "business_name": "Tapi Brew House",
        "category": "Cafe",
        "neighborhood": "Piplod, Dumas Road",
        "city": "Surat",
        "specialty": "Single-Origin Espresso & Surti Locho Bites",
        "price_for_two": "₹700",
        "rating": "4.6",
        "badge": "Trending",
        "address": "Piplod Main Road, Dumas Road, Surat",
        "image": "https://images.unsplash.com/photo-1445116572660-236099ec97a0?auto=format&fit=crop&w=900&q=80",
        "description": "Minimalist glasshouse café popular with Surat textile designers and remote founders.",
    },
]


def _slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower().strip()).strip("-")


def seed_database(db: Session) -> None:
    roles = {}
    for role_name, desc in ROLES_DEF:
        role = db.scalar(select(Role).where(Role.role_name == role_name))
        if not role:
            role = Role(role_name=role_name, description=desc)
            db.add(role)
            db.flush()
        roles[role_name] = role

    # Optional Super Admin via env vars
    admin_email = os.getenv("SEED_ADMIN_EMAIL")
    admin_password = os.getenv("SEED_ADMIN_PASSWORD")
    if admin_email and admin_password:
        existing_admin = db.scalar(
            select(User).where(User.email == admin_email.lower().strip())
        )
        if not existing_admin:
            db.add(
                User(
                    full_name="Pulse Super Admin",
                    email=admin_email.lower().strip(),
                    password_hash=hash_password(admin_password),
                    city="Ahmedabad",
                    desk="Central Newsroom",
                    role_id=roles["Super Admin"].id,
                )
            )
            db.flush()

    # Editorial journalist user for seeded articles
    editor_email = "desk@ahmedabadpulse.in"
    desk_author = db.scalar(select(User).where(User.email == editor_email))
    if not desk_author:
        desk_author = User(
            full_name="Pulse Editorial Bureau",
            email=editor_email,
            password_hash=hash_password(os.getenv("SEED_DESK_PASSWORD", "PulseBureau!2026")),
            city="Ahmedabad",
            desk="Ahmedabad Bureau",
            role_id=roles["Editor"].id,
        )
        db.add(desk_author)
        db.flush()

    locations = {}
    for city, district in LOCATIONS_DEF:
        loc = db.scalar(select(Location).where(Location.city_name == city))
        if not loc:
            loc = Location(
                city_name=city, district=district, state="Gujarat", country="India"
            )
            db.add(loc)
            db.flush()
        locations[city] = loc

    categories = {}
    for name, slug, desc in CATEGORIES_DEF:
        cat = db.scalar(select(Category).where(Category.slug == slug))
        if not cat:
            cat = Category(name=name, slug=slug, description=desc, is_active=True)
            db.add(cat)
            db.flush()
        categories[name] = cat

    for art in SEED_ARTICLES:
        if db.scalar(select(Article).where(Article.slug == art["slug"])):
            continue
        en_title, en_summary, en_paras = art["translations"]["en"]
        article = Article(
            title=en_title,
            slug=art["slug"],
            short_description=en_summary,
            content="\n\n".join(en_paras),
            featured_image=art["image"],
            image_caption=art["caption"],
            sub_topic=art["sub_topic"],
            reading_time=art["reading_time"],
            hero_rank=art["hero_rank"],
            author_role_label=art["author_role"],
            author_desk=art["author_desk"],
            category_id=categories[art["category"]].id,
            location_id=locations[art["city"]].id,
            author_id=desk_author.id,
            status="Published",
            language=art["language"],
            is_breaking=art["is_breaking"],
            is_featured=art["is_featured"],
            published_at=datetime.fromisoformat(art["published_at"]),
        )
        db.add(article)
        db.flush()

        for lang_code, (t_title, t_summary, t_paras) in art["translations"].items():
            db.add(
                ArticleTranslation(
                    article_id=article.id,
                    language_code=lang_code,
                    title=t_title,
                    short_description=t_summary,
                    content_paragraphs=t_paras or en_paras,
                )
            )

        for tag_name in art["tags"]:
            t_slug = _slugify(tag_name)
            tag = db.scalar(select(Tag).where(Tag.slug == t_slug))
            if not tag:
                tag = Tag(name=tag_name, slug=t_slug)
                db.add(tag)
                db.flush()
            db.add(ArticleTag(article_id=article.id, tag_id=tag.id))

    for evt in SEED_EVENTS:
        if db.scalar(select(Event).where(Event.title == evt["title"])):
            continue
        db.add(
            Event(
                title=evt["title"],
                description=evt["description"],
                event_type=evt["event_type"],
                location_id=locations[evt["city"]].id,
                venue=evt["venue"],
                event_date=evt["event_date"],
                event_time=evt["event_time"],
                price_label=evt["price_label"],
                image=evt["image"],
                category_id=categories["Events"].id,
                status="Published",
            )
        )

    for biz in SEED_BUSINESSES:
        if db.scalar(
            select(Business).where(Business.business_name == biz["business_name"])
        ):
            continue
        db.add(Business(**biz))

    if not db.scalar(select(Advertisement)):
        db.add(
            Advertisement(
                title="Sabarmati Winter Crafts Showcase",
                advertiser_name="Gujarat Handicrafts Collective",
                image="https://images.unsplash.com/photo-1501281668745-f7f57925c3b4?auto=format&fit=crop&w=900&q=80",
                target_url="https://ahmedabad-gujarat-pulse.netlify.app/events",
                placement="sidebar",
                start_date=date(2026, 12, 1),
                end_date=date(2027, 1, 31),
                status="Active",
            )
        )

    if not db.scalar(select(AutomationSetting).where(AutomationSetting.key == "global")):
        now = datetime.now(timezone.utc)
        db.add(
            AutomationSetting(
                key="global",
                publishing_mode="manual_approval",
                global_fetch_interval_minutes=45,
                ai_summary_enabled=True,
                max_articles_per_fetch=15,
                next_run_at=now + timedelta(minutes=45),
            )
        )

    if not db.scalar(select(NewsSource)):
        cat_by_slug = {c.slug: c for c in categories.values()}
        for name, s_type, url, cat_slug, city_name, interval_mins, trusted in SEED_NEWS_SOURCES:
            db.add(
                NewsSource(
                    name=name,
                    source_type=s_type,
                    feed_url=url,
                    default_category_id=cat_by_slug[cat_slug].id if cat_slug in cat_by_slug else None,
                    default_location_id=locations[city_name].id if city_name in locations else None,
                    fetch_interval_minutes=interval_mins,
                    is_enabled=True,
                    is_trusted_auto_publish=trusted,
                    attribution_label=name,
                    last_status="never",
                )
            )

    db.commit()


if __name__ == "__main__":
    with SessionLocal() as session:
        seed_database(session)
        print("Ahmedabad & Gujarat Pulse database seeded successfully.")
