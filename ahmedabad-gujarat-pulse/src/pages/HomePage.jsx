import { useState } from 'react';
import { Link } from 'react-router-dom';
import CivicWidgets from '../components/CivicWidgets';
import HeroSection from '../components/HeroSection';
import {
  CafeCard,
  EventCard,
  StudentUpdateCard,
} from '../components/LifestyleCards';
import NewsCard from '../components/NewsCard';
import NewsletterSection from '../components/NewsletterSection';
import SectionHeader from '../components/SectionHeader';
import { useLanguage } from '../context/LanguageContext';
import { useNews } from '../context/NewsContext';

export default function HomePage() {
  const { t } = useLanguage();
  const {
    articles,
    heroStories,
    events,
    cafes,
    studentUpdates,
    civicWidgets,
    loading,
    loadingMore,
    hasMore,
    loadMoreArticles,
  } = useNews();
  const [latestLimit, setLatestLimit] = useState(6);

  if (loading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-16 text-center text-sm text-gray-500 sm:px-6">
        Loading Ahmedabad &amp; Gujarat Pulse edition...
      </div>
    );
  }

  const latestNews = articles.slice(0, latestLimit);
  const canShowMore = latestLimit < articles.length || hasMore;
  const handleLoadMore = async () => {
    if (latestLimit + 6 > articles.length && hasMore) {
      await loadMoreArticles();
    }
    setLatestLimit((n) => n + 6);
  };
  const ahmedabadNews = articles.filter((a) => a.city === 'Ahmedabad').slice(0, 3);
  const gujaratNews = articles
    .filter((a) => a.city !== 'Ahmedabad')
    .slice(0, 4);
  const techStartups = articles
    .filter(
      (a) =>
        a.category === 'Technology' ||
        a.category === 'Startups' ||
        a.category === 'AI & Artificial Intelligence'
    )
    .slice(0, 3);

  return (
    <div>
      <div className="mx-auto max-w-7xl space-y-12 px-4 py-8 sm:px-6">
        {/* Editorial Hero */}
        <HeroSection stories={heroStories} />

        {/* Civic Widgets (Weather, Traffic, Transit — clearly labeled Demo) */}
        <CivicWidgets data={civicWidgets} />

        {/* Latest News */}
        <section>
          <SectionHeader
            kicker="Newsroom Wire"
            title={t('sections.latestNews')}
            viewAllTo="/search"
          />
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {latestNews.map((article) => (
              <NewsCard key={article.id} article={article} />
            ))}
          </div>
          {canShowMore && (
            <div className="mt-6 flex justify-center">
              <button
                type="button"
                onClick={handleLoadMore}
                disabled={loadingMore}
                className="border border-gray-900 bg-white px-6 py-2.5 text-xs font-bold uppercase tracking-wider text-gray-950 transition-colors hover:bg-gray-950 hover:text-white disabled:opacity-60"
              >
                {loadingMore ? 'Loading More Stories...' : 'Load More Stories'}
              </button>
            </div>
          )}
        </section>

        {/* Ahmedabad Local & Gujarat Regional Split */}
        <div className="grid grid-cols-1 gap-10 lg:grid-cols-12">
          <section className="lg:col-span-6">
            <SectionHeader
              kicker="AMC • Civic • Infrastructure"
              title={t('sections.ahmedabadLocal')}
              viewAllTo="/ahmedabad"
              accent="red"
            />
            <div className="space-y-5">
              {ahmedabadNews.map((article) => (
                <NewsCard
                  key={article.id}
                  article={article}
                  variant="horizontal"
                />
              ))}
            </div>
          </section>

          <section className="lg:col-span-6">
            <SectionHeader
              kicker="Surat • Vadodara • Rajkot • Gandhinagar • Anand"
              title={t('sections.gujaratCities')}
              viewAllTo="/gujarat"
            />
            <div className="space-y-5">
              {gujaratNews.map((article) => (
                <NewsCard
                  key={article.id}
                  article={article}
                  variant="horizontal"
                />
              ))}
            </div>
          </section>
        </div>

        {/* Technology & Startups */}
        <section>
          <SectionHeader
            kicker="GIFT City • Prahladnagar • Dholera"
            title={t('sections.techStartups')}
            viewAllTo="/startups"
          />
          <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
            {techStartups.map((article) => (
              <NewsCard key={article.id} article={article} />
            ))}
          </div>
        </section>

        {/* Events & Entertainment */}
        <section>
          <SectionHeader
            kicker="Concerts • College Fests • Workshops"
            title={t('sections.eventsEntertainment')}
            viewAllTo="/events"
            accent="red"
          />
          <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
            {events.slice(0, 3).map((evt) => (
              <EventCard key={evt.id} event={evt} />
            ))}
          </div>
        </section>

        {/* Food & Cafés */}
        <section>
          <SectionHeader
            kicker="SBR • Navrangpura • Manek Chowk"
            title={t('sections.foodCafes')}
            viewAllTo="/food-cafes"
          />
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-4">
            {cafes.slice(0, 4).map((cafe) => (
              <CafeCard key={cafe.id} cafe={cafe} />
            ))}
          </div>
        </section>

        {/* Student Life */}
        <section>
          <SectionHeader
            kicker="Exams • Scholarships • PG & Hostels"
            title={t('sections.studentLife')}
            viewAllTo="/student-life"
          />
          <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-4">
            {studentUpdates.map((item) => (
              <StudentUpdateCard key={item.id} item={item} />
            ))}
          </div>
          <div className="mt-5 flex justify-end">
            <Link
              to="/education"
              className="text-xs font-bold uppercase tracking-wider text-pulse-red hover:underline"
            >
              Visit Education Desk →
            </Link>
          </div>
        </section>
      </div>

      {/* Newsletter Banner */}
      <NewsletterSection />
    </div>
  );
}
