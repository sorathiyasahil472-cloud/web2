from typing import Any, Dict, List

from app.models.advertisement import Advertisement
from app.models.article import Article
from app.models.business import Business
from app.models.category import Category
from app.models.event import Event
from app.models.location import Location
from app.models.user import User


def serialize_user(user: User) -> Dict[str, Any]:
    return {
        "id": str(user.id),
        "name": user.full_name,
        "full_name": user.full_name,
        "email": user.email,
        "phone": user.phone or "",
        "profile_image": user.profile_image or "",
        "city": user.city,
        "preferredLanguage": user.preferred_language,
        "preferred_language": user.preferred_language,
        "desk": user.desk or "",
        "role": user.role.role_name if user.role else "Reader",
        "is_active": user.is_active,
        "joinedAt": user.created_at.date().isoformat() if user.created_at else "",
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def serialize_category(cat: Category) -> Dict[str, Any]:
    return {
        "id": str(cat.id),
        "name": cat.name,
        "slug": cat.slug,
        "description": cat.description or "",
        "parent_id": str(cat.parent_id) if cat.parent_id else None,
        "is_active": cat.is_active,
    }


def serialize_location(loc: Location) -> Dict[str, Any]:
    return {
        "id": str(loc.id),
        "city_name": loc.city_name,
        "district": loc.district or "",
        "state": loc.state,
        "country": loc.country,
    }


def serialize_article(article: Article, lang: str = "en") -> Dict[str, Any]:
    translations = {t.language_code: t for t in (article.translations or [])}
    en_tr = translations.get("en")
    gu_tr = translations.get("gu")
    hi_tr = translations.get("hinglish")
    active_tr = translations.get(lang) or en_tr

    default_paragraphs: List[str] = [
        p.strip() for p in (article.content or "").split("\n\n") if p.strip()
    ]
    localized_paragraphs = (
        active_tr.content_paragraphs
        if active_tr and active_tr.content_paragraphs
        else (
            en_tr.content_paragraphs
            if en_tr and en_tr.content_paragraphs
            else default_paragraphs
        )
    )

    headline = {
        "en": en_tr.title if en_tr else article.title,
        "gu": gu_tr.title if gu_tr else (en_tr.title if en_tr else article.title),
        "hinglish": hi_tr.title if hi_tr else (en_tr.title if en_tr else article.title),
    }
    summary = {
        "en": en_tr.short_description if en_tr else article.short_description,
        "gu": (
            gu_tr.short_description
            if gu_tr
            else (en_tr.short_description if en_tr else article.short_description)
        ),
        "hinglish": (
            hi_tr.short_description
            if hi_tr
            else (en_tr.short_description if en_tr else article.short_description)
        ),
    }

    return {
        "id": str(article.id),
        "slug": article.slug,
        "category": article.category.name if article.category else "",
        "categorySlug": article.category.slug if article.category else "",
        "subTopic": article.sub_topic or "",
        "city": article.location.city_name if article.location else "",
        "district": article.location.district if article.location else "",
        "language": article.language,
        "status": article.status,
        "isBreaking": article.is_breaking,
        "isFeaturedHero": article.is_featured,
        "heroRank": article.hero_rank,
        "publishedAt": (
            article.published_at.isoformat()
            if article.published_at
            else (article.created_at.isoformat() if article.created_at else None)
        ),
        "updatedAt": article.updated_at.isoformat() if article.updated_at else None,
        "readingTime": article.reading_time,
        "author": {
            "id": str(article.author_id),
            "name": article.manual_author_name
            or (article.author.full_name if article.author else "Pulse Desk"),
            "role": article.author_role_label
            or (article.author.role.role_name if article.author and article.author.role else "Correspondent"),
            "desk": article.author_desk
            or (article.author.desk if article.author else "Ahmedabad Bureau")
            or "Ahmedabad Bureau",
        },
        "isAutomated": bool(article.is_automated),
        "sourceName": article.source_name or "",
        "sourceUrl": article.source_url or "",
        "publishingMode": article.publishing_mode or "manual",
        "fetchedAt": article.fetched_at.isoformat() if article.fetched_at else None,
        "seoTitle": article.seo_title or "",
        "seoDescription": article.seo_description or "",
        "categoryId": str(article.category_id),
        "locationId": str(article.location_id),
        "image": article.featured_image or "",
        "imageCaption": article.image_caption or "",
        "tags": [tl.tag.name for tl in (article.tag_links or []) if tl.tag],
        "headline": headline,
        "summary": summary,
        "content": localized_paragraphs,
        "localizedHeadline": headline.get(lang) or headline["en"],
        "localizedSummary": summary.get(lang) or summary["en"],
        "translations": {
            code: {
                "title": tr.title,
                "short_description": tr.short_description,
                "content_paragraphs": tr.content_paragraphs,
            }
            for code, tr in translations.items()
        },
    }


def serialize_event(event: Event) -> Dict[str, Any]:
    return {
        "id": str(event.id),
        "title": event.title,
        "description": event.description,
        "type": event.event_type,
        "city": event.location.city_name if event.location else "",
        "location_id": str(event.location_id),
        "venue": event.venue,
        "date": event.event_date.strftime("%b %d, %Y") if event.event_date else "",
        "event_date": event.event_date.isoformat() if event.event_date else None,
        "time": event.event_time,
        "event_time": event.event_time,
        "price": event.price_label,
        "ticket_url": event.ticket_url or "",
        "image": event.image or "",
        "category": event.category.name if event.category else "",
        "category_id": str(event.category_id) if event.category_id else None,
        "status": event.status,
    }


def serialize_business(biz: Business) -> Dict[str, Any]:
    return {
        "id": str(biz.id),
        "name": biz.business_name,
        "business_name": biz.business_name,
        "description": biz.description,
        "note": biz.description,
        "category": biz.category,
        "neighborhood": biz.neighborhood or "",
        "specialty": biz.specialty or "",
        "priceForTwo": biz.price_for_two or "",
        "rating": biz.rating or "4.7",
        "badge": biz.badge or "",
        "address": biz.address,
        "city": biz.city,
        "contact": biz.contact or "",
        "website": biz.website or "",
        "image": biz.image or "",
        "status": biz.status,
    }


def serialize_advertisement(ad: Advertisement) -> Dict[str, Any]:
    return {
        "id": str(ad.id),
        "title": ad.title,
        "advertiser_name": ad.advertiser_name,
        "image": ad.image or "",
        "target_url": ad.target_url,
        "placement": ad.placement,
        "start_date": ad.start_date.isoformat() if ad.start_date else None,
        "end_date": ad.end_date.isoformat() if ad.end_date else None,
        "status": ad.status,
    }
