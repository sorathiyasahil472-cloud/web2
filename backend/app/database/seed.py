"""Idempotent database seeder matching THE DRIP VAULT initial catalog & roles."""

from decimal import Decimal
import os
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.database.connection import SessionLocal
from app.models.brand import Brand, BrandCategory
from app.models.features import Coupon, ShippingMethod
from app.models.product import (
    Category,
    Inventory,
    Product,
    ProductImage,
    ProductVariant,
)
from app.models.shopping import Cart, Wishlist
from app.models.user import User, UserRole

SEED_BRANDS = [
    {
        "slug": "amiri",
        "name": "Amiri",
        "monogram": "AMR",
        "origin": "Los Angeles, USA",
        "founded": "2014",
        "tagline": "California rock-and-roll tailoring & distressed couture.",
        "description": "Founded by Mike Amiri in Los Angeles, the house pairs Japanese indigo denim, silk shirting, and hand-finished leatherwork with effortless West Coast luxury.",
        "card_image_url": "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=900&q=80",
        "banner_image_url": "https://images.unsplash.com/photo-1490481651871-ab68de25d43d?auto=format&fit=crop&w=1600&q=80",
        "collections": ["Resort Noir", "Bones Capsule", "Arts District"],
        "featured": True,
    },
    {
        "slug": "chrome-hearts",
        "name": "Chrome Hearts",
        "monogram": "CH†",
        "origin": "Hollywood, USA",
        "founded": "1988",
        "tagline": "Sterling silver hardware, heavy leather & gothic atelier craft.",
        "description": "An independent luxury collective renowned for .925 sterling silver hardware, heavyweight American fleece, and bespoke leather silhouettes.",
        "card_image_url": "https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=900&q=80",
        "banner_image_url": "https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&w=1600&q=80",
        "collections": ["Silver Archive", "Cemetery Leather", "Matty Boy Edit"],
        "featured": True,
    },
    {
        "slug": "rolex",
        "name": "Rolex",
        "monogram": "RLX",
        "origin": "Geneva, Switzerland",
        "founded": "1905",
        "tagline": "Certified Swiss chronometers and timeless Oystersteel icons.",
        "description": "Curated pre-owned and collector-grade Genevan timepieces featuring Oystersteel cases, Cerachrom bezels, and perpetual mechanical calibres.",
        "card_image_url": "https://images.unsplash.com/photo-1523170335258-f5ed11844a49?auto=format&fit=crop&w=900&q=80",
        "banner_image_url": "https://images.unsplash.com/photo-1547996160-81dfa63595aa?auto=format&fit=crop&w=1600&q=80",
        "collections": ["Oyster Perpetual", "Submariner Vault", "Daytona Archive"],
        "featured": True,
    },
    {
        "slug": "nike",
        "name": "Nike",
        "monogram": "NKE",
        "origin": "Beaverton, USA",
        "founded": "1964",
        "tagline": "Archival court silhouettes, technical outerwear & pinnacle drops.",
        "description": "From rare Tier-0 footwear releases to technical storm-fit shells, explore Nike’s most sought-after street and performance icons.",
        "card_image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=900&q=80",
        "banner_image_url": "https://images.unsplash.com/photo-1556906781-9a412961c28c?auto=format&fit=crop&w=1600&q=80",
        "collections": ["Air Max Vault", "ACG Technical", "Lab Essentials"],
        "featured": True,
    },
    {
        "slug": "puma",
        "name": "Puma",
        "monogram": "PMA",
        "origin": "Herzogenaurach, Germany",
        "founded": "1948",
        "tagline": "Motorsport heritage meets contemporary terrace streetwear.",
        "description": "German athletic heritage reinterpreted through elevated suede runners, sleek motorsport jackets, and tonal monochrome track sets.",
        "card_image_url": "https://images.unsplash.com/photo-1608231387042-66d1773070a5?auto=format&fit=crop&w=900&q=80",
        "banner_image_url": "https://images.unsplash.com/photo-1539185441755-769473a23570?auto=format&fit=crop&w=1600&q=80",
        "collections": ["Suede Archive", "Palermo Terrace", "Motorsport Select"],
        "featured": True,
    },
    {
        "slug": "us-polo-assn",
        "name": "US Polo Assn.",
        "monogram": "USPA",
        "origin": "Palm Beach, USA",
        "founded": "1890",
        "tagline": "Heritage club tailoring, Oxford shirting & classic knitwear.",
        "description": "Rooted in classic American sport heritage, offering structured pique polos, heritage chinos, and refined off-duty layering.",
        "card_image_url": "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?auto=format&fit=crop&w=900&q=80",
        "banner_image_url": "https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&w=1600&q=80",
        "collections": ["Heritage Club", "Modern Oxford", "Weekend Linen"],
        "featured": True,
    },
    {
        "slug": "woodland",
        "name": "Woodland",
        "monogram": "WDL",
        "origin": "Quebec / Global",
        "founded": "1992",
        "tagline": "Rugged nubuck footwear & expedition-grade utility outerwear.",
        "description": "Built for harsh terrain and urban utility alike—full-grain leather boots, weather-sealed field parkas, and durable outdoor packs.",
        "card_image_url": "https://images.unsplash.com/photo-1605812860427-4024433a70fd?auto=format&fit=crop&w=900&q=80",
        "banner_image_url": "https://images.unsplash.com/photo-1519681393784-d120267933ba?auto=format&fit=crop&w=1600&q=80",
        "collections": ["Alpine Utility", "Nubuck Heritage", "Field Gear"],
        "featured": True,
    },
    {
        "slug": "shoppers-stop",
        "name": "Shoppers Stop",
        "monogram": "SS•E",
        "origin": "Curated Department Edit",
        "founded": "1991",
        "tagline": "Contemporary wardrobe staples, tailored separates & fine accessories.",
        "description": "An editorial multi-category capsule featuring crisp formal tailoring, structured leather totes, and modern monochrome essentials.",
        "card_image_url": "https://images.unsplash.com/photo-1445205170230-053b83016050?auto=format&fit=crop&w=900&q=80",
        "banner_image_url": "https://images.unsplash.com/photo-1445205170230-053b83016050?auto=format&fit=crop&w=1600&q=80",
        "collections": ["Atelier Tailoring", "Studio Minimal", "Evening Edit"],
        "featured": True,
    },
]

SEED_CATEGORIES = [
    {
        "slug": "streetwear",
        "name": "Streetwear",
        "subtitle": "Heavyweight fleece, denim & graphic ateliers",
        "image_url": "https://images.unsplash.com/photo-1552374196-1ab2a1c593e8?auto=format&fit=crop&w=900&q=80",
    },
    {
        "slug": "footwear",
        "name": "Footwear",
        "subtitle": "Archival runners, court sneakers & leather boots",
        "image_url": "https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=900&q=80",
    },
    {
        "slug": "luxury-watches",
        "name": "Luxury Watches",
        "subtitle": "Swiss chronometers & collector references",
        "image_url": "https://images.unsplash.com/photo-1524592094714-0f0654e20314?auto=format&fit=crop&w=900&q=80",
    },
    {
        "slug": "outerwear",
        "name": "Outerwear",
        "subtitle": "Leather moto jackets, tailored coats & field shells",
        "image_url": "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?auto=format&fit=crop&w=900&q=80",
    },
    {
        "slug": "accessories",
        "name": "Accessories",
        "subtitle": "Sterling silver, leather goods & eyewear",
        "image_url": "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=900&q=80",
    },
    {
        "slug": "tailoring",
        "name": "Tailoring & Shirts",
        "subtitle": "Crisp Oxford shirting, blazers & knitwear",
        "image_url": "https://images.unsplash.com/photo-1617137968427-85924c800a22?auto=format&fit=crop&w=900&q=80",
    },
]

SEED_PRODUCTS = [
    {
        "code": "TDV-AMR-001",
        "name": "Amiri MX1 Distressed Leather-Panel Denim",
        "brand_slug": "amiri",
        "category_slug": "streetwear",
        "description": "Cut in Los Angeles from Japanese stretch cotton denim with hand-abraded knee panels backed in supple lambskin leather and signature silver hardware.",
        "price": 1190,
        "discount": 10,
        "images": [
            "https://images.unsplash.com/photo-1542272604-787c3835535d?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1541099649105-f69ad21f3246?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1475178626620-a4d074967452?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["28", "30", "32", "34", "36"],
        "colors": [{"name": "Washed Onyx", "hex": "#1c1c1e"}, {"name": "Vintage Indigo", "hex": "#34495e"}],
        "stock_per_variant": 8,
        "rating": 4.9,
        "review_count": 42,
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": False,
        "is_best_seller": True,
        "popularity": 98,
        "collection": "Arts District",
        "specifications": [
            {"label": "Material", "value": "98% Japanese Cotton, 2% Elastane; Lambskin Trim"},
            {"label": "Origin", "value": "Made in USA"},
            {"label": "Fit", "value": "Skinny Tailored Taper"},
            {"label": "Care", "value": "Specialist Dry Clean Only"},
        ],
    },
    {
        "code": "TDV-AMR-002",
        "name": "Amiri Bones Applique Varsity Jacket",
        "brand_slug": "amiri",
        "category_slug": "outerwear",
        "description": "Heavyweight virgin wool melton body paired with grained calfskin sleeves, tonal leather bone appliques, and striped rib-knit trim.",
        "price": 2450,
        "discount": 0,
        "images": [
            "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["S", "M", "L", "XL"],
        "colors": [{"name": "Noir / Bone", "hex": "#111111"}, {"name": "Espresso", "hex": "#3b2f2f"}],
        "stock_per_variant": 1,
        "rating": 4.95,
        "review_count": 27,
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": True,
        "is_best_seller": False,
        "popularity": 95,
        "collection": "Bones Capsule",
        "specifications": [
            {"label": "Shell", "value": "100% Virgin Wool; 100% Calfskin Sleeves"},
            {"label": "Lining", "value": "100% Cupro Viscose"},
            {"label": "Closure", "value": "Engraved Snap Placket"},
            {"label": "Origin", "value": "Made in Italy"},
        ],
    },
    {
        "code": "TDV-CH-003",
        "name": "Chrome Hearts Cemetery Cross Heavyweight Hoodie",
        "brand_slug": "chrome-hearts",
        "category_slug": "streetwear",
        "description": "480gsm brushed loopback American cotton hoodie finished with tonal leather cross patches along the back and a .925 sterling silver dagger zip pull.",
        "price": 1380,
        "discount": 0,
        "images": [
            "https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1578662996442-48f60103fc96?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["S", "M", "L", "XL"],
        "colors": [{"name": "Pitch Black", "hex": "#0d0d0d"}, {"name": "Slate Ash", "hex": "#52525b"}],
        "stock_per_variant": 6,
        "rating": 4.9,
        "review_count": 64,
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": False,
        "is_best_seller": True,
        "popularity": 99,
        "collection": "Cemetery Leather",
        "specifications": [
            {"label": "Fabric", "value": "100% Heavyweight USA Cotton (480gsm)"},
            {"label": "Hardware", "value": ".925 Sterling Silver Zipper Pull"},
            {"label": "Fit", "value": "Relaxed Boxy Drop-Shoulder"},
            {"label": "Origin", "value": "Made in Hollywood, USA"},
        ],
    },
    {
        "code": "TDV-CH-004",
        "name": "Chrome Hearts Forever .925 Sterling Ring",
        "brand_slug": "chrome-hearts",
        "category_slug": "accessories",
        "description": "Hand-cast .925 sterling silver spacer band deeply engraved with gothic script and blackened oxidized recesses.",
        "price": 690,
        "discount": 0,
        "images": [
            "https://images.unsplash.com/photo-1605100804763-247f67b3557e?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1611591437281-460bfbe1220a?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["US 7", "US 8", "US 9", "US 10", "US 11"],
        "colors": [{"name": "Oxidized Silver", "hex": "#9ca3af"}],
        "stock_per_variant": 5,
        "rating": 4.85,
        "review_count": 51,
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": True,
        "is_best_seller": True,
        "popularity": 92,
        "collection": "Silver Archive",
        "specifications": [
            {"label": "Metal", "value": ".925 Sterling Silver"},
            {"label": "Width", "value": "6mm Spacer Profile"},
            {"label": "Packaging", "value": "Suede Travel Pouch Included"},
            {"label": "Origin", "value": "Handcrafted in Los Angeles"},
        ],
    },
    {
        "code": "TDV-RLX-005",
        "name": "Rolex Submariner Date 41mm Oystersteel",
        "brand_slug": "rolex",
        "category_slug": "luxury-watches",
        "description": "Collector-grade 41mm Oystersteel diver with black Cerachrom bezel insert, Chromalight hour markers, and Calibre 3235 automatic movement.",
        "price": 14850,
        "discount": 0,
        "images": [
            "https://images.unsplash.com/photo-1523170335258-f5ed11844a49?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1547996160-81dfa63595aa?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1522312346375-d1a52e2b99b3?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["41mm"],
        "colors": [{"name": "Oystersteel / Black", "hex": "#1f2937"}],
        "stock_per_variant": 3,
        "rating": 5.0,
        "review_count": 19,
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": False,
        "is_best_seller": True,
        "popularity": 97,
        "collection": "Submariner Vault",
        "specifications": [
            {"label": "Case", "value": "41mm Oystersteel, Monobloc Middle Case"},
            {"label": "Movement", "value": "Perpetual, Mechanical, Self-Winding Calibre 3235"},
            {"label": "Power Reserve", "value": "Approximately 70 Hours"},
            {"label": "Water Resistance", "value": "300 Metres / 1,000 Feet"},
        ],
    },
    {
        "code": "TDV-RLX-006",
        "name": "Rolex Datejust 36 Fluted Bezel Jubilee",
        "brand_slug": "rolex",
        "category_slug": "luxury-watches",
        "description": "Iconic 36mm dress chronometer pairing an 18ct white gold fluted bezel with a silver sunburst dial and five-piece Jubilee bracelet.",
        "price": 11200,
        "discount": 5,
        "images": [
            "https://images.unsplash.com/photo-1524592094714-0f0654e20314?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1587836374828-4dbafa94cf0e?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["36mm"],
        "colors": [{"name": "Silver Sunburst", "hex": "#d1d5db"}, {"name": "Slate Dial", "hex": "#374151"}],
        "stock_per_variant": 4,
        "rating": 4.9,
        "review_count": 23,
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": True,
        "is_best_seller": False,
        "popularity": 88,
        "collection": "Oyster Perpetual",
        "specifications": [
            {"label": "Case", "value": "36mm Oystersteel & White Gold"},
            {"label": "Crystal", "value": "Scratch-Resistant Sapphire, Cyclops Lens"},
            {"label": "Bracelet", "value": "Jubilee Five-Piece Links"},
            {"label": "Certification", "value": "Superlative Chronometer (COSC)"},
        ],
    },
    {
        "code": "TDV-NKE-007",
        "name": "Nike Air Max 1 ’86 Big Bubble Obsidian",
        "brand_slug": "nike",
        "category_slug": "footwear",
        "description": "Archival Tinker Hatfield runner rebuilt to original 1986 tooling specifications with breathable mesh, nubuck overlays, and exposed Max Air heel unit.",
        "price": 175,
        "discount": 15,
        "images": [
            "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1600185365926-3a2ce3cdb9eb?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["US 8", "US 9", "US 10", "US 11", "US 12"],
        "colors": [{"name": "Crimson / Black", "hex": "#991b1b"}, {"name": "Obsidian / Sail", "hex": "#1e293b"}],
        "stock_per_variant": 12,
        "rating": 4.8,
        "review_count": 112,
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": True,
        "is_best_seller": True,
        "popularity": 96,
        "collection": "Air Max Vault",
        "specifications": [
            {"label": "Upper", "value": "Engineered Mesh & Synthetic Nubuck"},
            {"label": "Midsole", "value": "Polyurethane Foam with Visible Max Air"},
            {"label": "Outsole", "value": "Waffle Rubber Traction"},
            {"label": "SKU", "value": "DQ3989-100"},
        ],
    },
    {
        "code": "TDV-NKE-008",
        "name": "Nike ACG Storm-FIT Cascade Shell Jacket",
        "brand_slug": "nike",
        "category_slug": "outerwear",
        "description": "Three-layer windproof and waterproof technical shell with taped seams, storm-hood drawcords, and articulated alpine sleeves.",
        "price": 360,
        "discount": 10,
        "images": [
            "https://images.unsplash.com/photo-1544022613-e87ca75a784a?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1551488831-00ddcb6c6bd3?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["S", "M", "L", "XL"],
        "colors": [{"name": "Anthracite", "hex": "#27272a"}, {"name": "Stone Khaki", "hex": "#a8a29e"}],
        "stock_per_variant": 8,
        "rating": 4.75,
        "review_count": 38,
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": True,
        "is_best_seller": False,
        "popularity": 85,
        "collection": "ACG Technical",
        "specifications": [
            {"label": "Technology", "value": "3-Layer Nike Storm-FIT ADV"},
            {"label": "Seams", "value": "Fully Sealed Waterproof Construction"},
            {"label": "Pockets", "value": "Dual AquaGuard Zip Chest Pockets"},
            {"label": "Fit", "value": "Relaxed Layering Cut"},
        ],
    },
    {
        "code": "TDV-PMA-009",
        "name": "Puma Palermo Vintage Suede Terrace Sneaker",
        "brand_slug": "puma",
        "category_slug": "footwear",
        "description": "1980s Italian stadium staple crafted in velvety suede with foil-stamped leather branding, T-toe construction, and a classic gum cupsole.",
        "price": 110,
        "discount": 10,
        "images": [
            "https://images.unsplash.com/photo-1608231387042-66d1773070a5?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["US 7", "US 8", "US 9", "US 10", "US 11"],
        "colors": [{"name": "Chalk / Gum", "hex": "#e5e5e5"}, {"name": "Core Black", "hex": "#171717"}],
        "stock_per_variant": 10,
        "rating": 4.7,
        "review_count": 79,
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": False,
        "is_best_seller": True,
        "popularity": 91,
        "collection": "Palermo Terrace",
        "specifications": [
            {"label": "Upper", "value": "Brushed Cow Suede & Leather Formstrip"},
            {"label": "Sole", "value": "Textured Gum Rubber Cupsole"},
            {"label": "Lining", "value": "Breathable Synthetic Mesh"},
            {"label": "Origin", "value": "Imported"},
        ],
    },
    {
        "code": "TDV-PMA-010",
        "name": "Puma Motorsport T7 Ribbed Track Jacket",
        "brand_slug": "puma",
        "category_slug": "streetwear",
        "description": "Structured double-knit track top featuring signature 7cm shoulder panel inserts, stand collar, and matte gunmetal zip closure.",
        "price": 145,
        "discount": 20,
        "images": [
            "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1503341504253-dff4815485f1?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["S", "M", "L", "XL"],
        "colors": [{"name": "Jet Black", "hex": "#111111"}, {"name": "Ivory", "hex": "#f5f5f4"}],
        "stock_per_variant": 9,
        "rating": 4.65,
        "review_count": 44,
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": True,
        "is_best_seller": False,
        "popularity": 82,
        "collection": "Motorsport Select",
        "specifications": [
            {"label": "Material", "value": "66% Cotton, 34% Recycled Polyester"},
            {"label": "Collar", "value": "Mock Neck Ribbed Construction"},
            {"label": "Pockets", "value": "Dual Concealed Zip Pockets"},
            {"label": "Fit", "value": "Tailored Athletic"},
        ],
    },
    {
        "code": "TDV-USPA-011",
        "name": "US Polo Assn. Tailored Oxford Button-Down Shirt",
        "brand_slug": "us-polo-assn",
        "category_slug": "tailoring",
        "description": "Garment-washed pinpoint Oxford cotton shirt cut with a clean box pleat, mother-of-pearl buttons, and tonal embroidered crest.",
        "price": 95,
        "discount": 15,
        "images": [
            "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["S", "M", "L", "XL", "XXL"],
        "colors": [
            {"name": "Crisp White", "hex": "#fafafa"},
            {"name": "Powder Blue", "hex": "#93c5fd"},
            {"name": "Midnight Navy", "hex": "#1e293b"},
        ],
        "stock_per_variant": 14,
        "rating": 4.6,
        "review_count": 86,
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": False,
        "is_best_seller": True,
        "popularity": 84,
        "collection": "Modern Oxford",
        "specifications": [
            {"label": "Fabric", "value": "100% Combed Pinpoint Oxford Cotton"},
            {"label": "Collar", "value": "Button-Down Point Collar"},
            {"label": "Fit", "value": "Modern Tailored Fit"},
            {"label": "Care", "value": "Machine Wash Cold"},
        ],
    },
    {
        "code": "TDV-USPA-012",
        "name": "US Polo Assn. Mercerized Pique Knit Polo",
        "brand_slug": "us-polo-assn",
        "category_slug": "tailoring",
        "description": "Breathable long-staple mercerized cotton pique polo with flat-knit collar and minimalist tonal crest embroidery.",
        "price": 78,
        "discount": 0,
        "images": [
            "https://images.unsplash.com/photo-1586363104862-3a5e2ab60d99?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1620799140408-edc6dcb6d633?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["S", "M", "L", "XL"],
        "colors": [{"name": "Obsidian", "hex": "#18181b"}, {"name": "Sandstone", "hex": "#d6d3d1"}],
        "stock_per_variant": 12,
        "rating": 4.55,
        "review_count": 53,
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": True,
        "is_best_seller": False,
        "popularity": 78,
        "collection": "Heritage Club",
        "specifications": [
            {"label": "Fabric", "value": "100% Mercerized Cotton Pique"},
            {"label": "Placket", "value": "Two-Button Concealed Placket"},
            {"label": "Hem", "value": "Side-Vented Tennis Tail"},
            {"label": "Fit", "value": "Classic Regular Fit"},
        ],
    },
    {
        "code": "TDV-WDL-013",
        "name": "Woodland Heritage Nubuck Lug-Sole Boot",
        "brand_slug": "woodland",
        "category_slug": "footwear",
        "description": "Full-grain oiled nubuck leather ankle boot engineered with Goodyear-welted durability, padded collar, and deep-lugged vulcanized outsole.",
        "price": 215,
        "discount": 12,
        "images": [
            "https://images.unsplash.com/photo-1605812860427-4024433a70fd?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1520639888713-7851133b1ed0?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["US 8", "US 9", "US 10", "US 11", "US 12"],
        "colors": [{"name": "Camel Nubuck", "hex": "#926239"}, {"name": "Charcoal Suede", "hex": "#3f3f46"}],
        "stock_per_variant": 7,
        "rating": 4.8,
        "review_count": 94,
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": False,
        "is_best_seller": True,
        "popularity": 90,
        "collection": "Nubuck Heritage",
        "specifications": [
            {"label": "Upper", "value": "Water-Resistant Oiled Nubuck Leather"},
            {"label": "Outsole", "value": "High-Abrasion Lugged Rubber"},
            {"label": "Hardware", "value": "Rust-Proof Brass Speed Hooks"},
            {"label": "Insole", "value": "Cushioned EVA Anatomical Footbed"},
        ],
    },
    {
        "code": "TDV-WDL-014",
        "name": "Woodland Expedition Waxed Canvas Field Parka",
        "brand_slug": "woodland",
        "category_slug": "outerwear",
        "description": "Weatherproof waxed cotton canvas field jacket outfitted with four gusseted utility pockets, storm flap, and quilted thermal liner.",
        "price": 295,
        "discount": 0,
        "images": [
            "https://images.unsplash.com/photo-1539533018447-63fcce2678e3?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1548883354-94bcfe321cbb?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["M", "L", "XL"],
        "colors": [{"name": "Olive Earth", "hex": "#4d5d42"}, {"name": "Deep Charcoal", "hex": "#262626"}],
        "stock_per_variant": 6,
        "rating": 4.7,
        "review_count": 31,
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": True,
        "is_best_seller": False,
        "popularity": 80,
        "collection": "Alpine Utility",
        "specifications": [
            {"label": "Shell", "value": "12oz Waxed Ripstop Cotton Canvas"},
            {"label": "Insulation", "value": "Recycled Thermal Quilted Lining"},
            {"label": "Storage", "value": "4 Exterior + 2 Interior Security Pockets"},
            {"label": "Fit", "value": "Relaxed Utility Cut"},
        ],
    },
    {
        "code": "TDV-SS-015",
        "name": "Shoppers Stop Atelier Wool Double-Breasted Blazer",
        "brand_slug": "shoppers-stop",
        "category_slug": "tailoring",
        "description": "Sharp peak-lapel double-breasted blazer tailored in Super 110s Italian worsted wool with horn buttons and half-canvas structure.",
        "price": 340,
        "discount": 20,
        "images": [
            "https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1617137968427-85924c800a22?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["S", "M", "L", "XL"],
        "colors": [{"name": "Jet Noir", "hex": "#141414"}, {"name": "Taupe Heather", "hex": "#a8a29e"}],
        "stock_per_variant": 8,
        "rating": 4.75,
        "review_count": 47,
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": True,
        "is_best_seller": False,
        "popularity": 87,
        "collection": "Atelier Tailoring",
        "specifications": [
            {"label": "Fabric", "value": "100% Super 110s Worsted Wool"},
            {"label": "Construction", "value": "Half-Canvas Tailored Shoulder"},
            {"label": "Lining", "value": "Breathable Bemberg Cupro"},
            {"label": "Care", "value": "Dry Clean Only"},
        ],
    },
    {
        "code": "TDV-SS-016",
        "name": "Shoppers Stop Structured Pebble Leather Tote",
        "brand_slug": "shoppers-stop",
        "category_slug": "accessories",
        "description": "Architectural everyday carryall crafted from full-grain pebbled leather with reinforced top handles, magnetic closure, and padded 15-inch laptop sleeve.",
        "price": 260,
        "discount": 10,
        "images": [
            "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=900&q=80",
        ],
        "sizes": ["One Size"],
        "colors": [{"name": "Matte Black", "hex": "#111111"}, {"name": "Warm Cognac", "hex": "#8b5a2b"}],
        "stock_per_variant": 10,
        "rating": 4.8,
        "review_count": 58,
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": False,
        "is_best_seller": True,
        "popularity": 89,
        "collection": "Studio Minimal",
        "specifications": [
            {"label": "Material", "value": "100% Full-Grain Pebbled Calfskin"},
            {"label": "Dimensions", "value": "40cm × 32cm × 14cm"},
            {"label": "Interior", "value": "Padded Laptop Compartment & Zip Pocket"},
            {"label": "Hardware", "value": "Brushed Gunmetal Feet & Clasps"},
        ],
    },
]


def _slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower().strip()).strip("-")


def seed_database(db: Session) -> None:
    """Seed RBAC roles, 8 luxury brands, 6 categories, 16 products, shipping methods, and default coupon."""
    role_defs = [
        ("Customer", "Standard shopper with cart, wishlist, and order access."),
        ("Admin", "Store administrator managing catalog, orders, and customers."),
        ("Super Admin", "Full platform administrator including role management."),
    ]
    roles = {}
    for role_name, desc in role_defs:
        role = db.scalar(select(UserRole).where(UserRole.name == role_name))
        if not role:
            role = UserRole(name=role_name, description=desc)
            db.add(role)
            db.flush()
        roles[role_name] = role

    # Optional seeded admin when configured via environment variables
    admin_email = os.getenv("SEED_ADMIN_EMAIL")
    admin_password = os.getenv("SEED_ADMIN_PASSWORD")
    if admin_email and admin_password:
        existing_admin = db.scalar(
            select(User).where(User.email == admin_email.lower().strip())
        )
        if not existing_admin:
            admin_user = User(
                role_id=roles["Super Admin"].id,
                name="Vault Super Admin",
                email=admin_email.lower().strip(),
                phone="+1 (212) 555-0100",
                password_hash=hash_password(admin_password),
                tier="Vault Executive",
            )
            db.add(admin_user)
            db.flush()
            db.add(Cart(user_id=admin_user.id))
            db.add(Wishlist(user_id=admin_user.id))

    brands_by_slug = {}
    for b in SEED_BRANDS:
        brand = db.scalar(select(Brand).where(Brand.slug == b["slug"]))
        if not brand:
            brand = Brand(**b)
            db.add(brand)
            db.flush()
        brands_by_slug[b["slug"]] = brand

    categories_by_slug = {}
    for c in SEED_CATEGORIES:
        cat = db.scalar(select(Category).where(Category.slug == c["slug"]))
        if not cat:
            cat = Category(**c)
            db.add(cat)
            db.flush()
        categories_by_slug[c["slug"]] = cat

    for p in SEED_PRODUCTS:
        if db.scalar(select(Product).where(Product.code == p["code"])):
            continue
        brand = brands_by_slug[p["brand_slug"]]
        category = categories_by_slug[p["category_slug"]]
        regular_price = Decimal(str(p["price"]))
        discount_pct = int(p["discount"])
        discount_price = (
            regular_price * (Decimal("100") - Decimal(discount_pct)) / Decimal("100")
        ).quantize(Decimal("0.01"))

        product = Product(
            code=p["code"],
            slug=_slugify(f"{p['name']}-{p['code']}"),
            sku=p["code"],
            name=p["name"],
            brand_id=brand.id,
            category_id=category.id,
            description=p["description"],
            regular_price=regular_price,
            discount_price=discount_price,
            discount_percent=discount_pct,
            status="active",
            is_featured=p["is_featured"],
            is_trending=p["is_trending"],
            is_new_arrival=p["is_new_arrival"],
            is_best_seller=p["is_best_seller"],
            popularity=p["popularity"],
            rating=Decimal(str(p["rating"])),
            review_count=p["review_count"],
            collection_name=p["collection"],
            specifications=p["specifications"],
        )
        db.add(product)
        db.flush()

        for idx, img_url in enumerate(p["images"]):
            db.add(
                ProductImage(
                    product_id=product.id,
                    image_url=img_url,
                    alt_text=p["name"],
                    sort_order=idx,
                    is_primary=(idx == 0),
                )
            )

        for size in p["sizes"]:
            for color in p["colors"]:
                sku_part = _slugify(f"{size}-{color['name']}").upper()
                variant = ProductVariant(
                    product_id=product.id,
                    sku=f"{p['code']}-{sku_part}",
                    size=size,
                    color_name=color["name"],
                    color_hex=color["hex"],
                    is_active=True,
                )
                db.add(variant)
                db.flush()
                db.add(
                    Inventory(
                        variant_id=variant.id,
                        quantity=p["stock_per_variant"],
                        reserved_quantity=0,
                    )
                )

        if not db.scalar(
            select(BrandCategory).where(
                BrandCategory.brand_id == brand.id,
                BrandCategory.category_id == category.id,
            )
        ):
            db.add(BrandCategory(brand_id=brand.id, category_id=category.id))

    for sm in [
        {
            "code": "express",
            "name": "Express Insured Courier",
            "description": "Complimentary on orders over $300",
            "cost": Decimal("25.00"),
            "free_threshold": Decimal("300.00"),
            "estimated_days": "2-3 business days",
        },
        {
            "code": "standard",
            "name": "Standard Ground Dispatch",
            "description": "Insured ground delivery",
            "cost": Decimal("15.00"),
            "free_threshold": Decimal("300.00"),
            "estimated_days": "4-6 business days",
        },
    ]:
        if not db.scalar(select(ShippingMethod).where(ShippingMethod.code == sm["code"])):
            db.add(ShippingMethod(**sm))

    if not db.scalar(select(Coupon).where(Coupon.code == "VAULT10")):
        db.add(
            Coupon(
                code="VAULT10",
                description="10% privilege discount on orders over $200",
                discount_type="percentage",
                discount_value=Decimal("10.00"),
                min_order_amount=Decimal("200.00"),
                is_active=True,
            )
        )

    db.commit()


if __name__ == "__main__":
    with SessionLocal() as session:
        seed_database(session)
        print("Database seeded successfully.")
