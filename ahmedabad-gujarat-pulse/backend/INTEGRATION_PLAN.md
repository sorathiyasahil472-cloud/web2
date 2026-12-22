# Ahmedabad & Gujarat Pulse — Architecture, ER Diagram & Integration Plan

## 1. Frontend Audit & API Mapping (`src/`)

| Frontend Module | Existing Behavior | Backend `/api/v1` Endpoints |
|---|---|---|
| `NewsContext.jsx` / `newsService.js` | Loads articles, events, cafés, student updates, civic widgets | `GET /articles`, `GET /events`, `GET /businesses`, `GET /traffic/civic-widgets` |
| `ArticleDetailsPage.jsx` | Reads story by `slug`/`id`, displays localized headline/summary/content, tags, related stories | `GET /articles/by-slug/{slug}` (records `article_views`), `GET /articles/{id}/related` |
| `CategoryFeedPage.jsx` & desk pages | Filters by `category`, `subTopic`, `city` | `GET /articles?category=...&sub_topic=...&city=...` |
| `SearchResultsPage.jsx` | Full-text query + category + city + language + sort (`latest`/`oldest`) | `GET /articles?q=...&category=...&city=...&language=...&sort=...` |
| `EventsPage.jsx` | Filters events by `type` (`Music`, `Cultural`, `Workshop`, `Exhibition`, `Community`) and `city` | `GET /events?event_type=...&city=...` |
| `FoodCafesPage.jsx` | Lists cafés & dining businesses | `GET /businesses?category=Cafe` |
| `AuthContext.jsx` & `LoginPage`/`RegistrationPage`/`UserProfilePage` | Local demo session & profile edits | `POST /auth/login`, `POST /auth/register`, `POST /auth/refresh`, `POST /auth/logout`, `GET /users/me`, `PATCH /users/me` |
| `SavedArticlesPage.jsx` & `NewsCard.jsx` | Bookmarks stored in `localStorage` | `GET /bookmarks`, `POST /bookmarks`, `DELETE /bookmarks/{article_id}` |
| `CivicWidgets.jsx` | Ahmedabad weather, traffic corridors, Metro/BRTS status | `GET /weather/ahmedabad`, `GET /traffic`, `GET /traffic/civic-widgets` |
| `NewsletterSection.jsx` | Newsletter subscription form | `POST /newsletter/subscribe` |

## 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    roles ||--o{ users : "assigns"
    users ||--o{ articles : "authors"
    users ||--o{ bookmarks : "saves"
    users ||--o{ notifications : "receives"
    users ||--o{ media : "uploads"
    users ||--o{ article_views : "views"

    categories ||--o{ categories : "parent_id"
    categories ||--o{ articles : "classifies"
    categories ||--o{ events : "categorizes"

    locations ||--o{ articles : "locates"
    locations ||--o{ events : "hosts"

    articles ||--o{ article_translations : "translates (en/gu/hinglish)"
    articles ||--o{ article_tags : "tagged_with"
    tags ||--o{ article_tags : "applied_to"
    articles ||--o{ bookmarks : "bookmarked_in"
    articles ||--o{ article_views : "tracked_by"

    roles {
        uuid id PK
        string role_name UK
        string description
    }
    users {
        uuid id PK
        string full_name
        string email UK
        string password_hash
        uuid role_id FK
        boolean is_active
    }
    articles {
        uuid id PK
        string title
        string slug UK
        text short_description
        text content
        uuid category_id FK
        uuid location_id FK
        uuid author_id FK
        string status
        string language
        boolean is_breaking
        boolean is_featured
        datetime published_at
    }
    article_translations {
        uuid id PK
        uuid article_id FK
        string language_code
        string title
        text short_description
        jsonb content_paragraphs
    }
    categories {
        uuid id PK
        string name
        string slug UK
        uuid parent_id FK
    }
    locations {
        uuid id PK
        string city_name
        string district
        string state
        string country
    }
    events {
        uuid id PK
        string title
        uuid location_id FK
        uuid category_id FK
        date event_date
        string status
    }
    businesses {
        uuid id PK
        string business_name
        string category
        string city
        string status
    }
    advertisements {
        uuid id PK
        string title
        string placement
        string status
    }
```

## 3. Multilingual Translation Design
Core article attributes (`slug`, `category_id`, `location_id`, `author_id`, `featured_image`, `status`, `is_breaking`, `is_featured`, `published_at`) live once in `articles`, while `article_translations` stores `(article_id, language_code)` rows for `en`, `gu`, and `hinglish`. API responses always return `headline: { en, gu, hinglish }`, `summary: { en, gu, hinglish }`, `content` (localized paragraphs), plus `localizedHeadline` and `localizedSummary` for the requested `lang`, falling back gracefully to `en` if a translation is missing.
