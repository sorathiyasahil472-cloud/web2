import { useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { EventCard } from '../components/LifestyleCards';
import NewsCard from '../components/NewsCard';
import SectionHeader from '../components/SectionHeader';
import { useNews } from '../context/NewsContext';

const EVENT_TYPES = ['All', 'Music', 'Cultural', 'Workshop', 'Exhibition', 'Community'];

export default function EventsPage() {
  const { events, articles } = useNews();
  const [searchParams, setSearchParams] = useSearchParams();
  const [selectedType, setSelectedType] = useState(
    searchParams.get('type') || 'All'
  );

  useEffect(() => {
    setSelectedType(searchParams.get('type') || 'All');
  }, [searchParams]);

  const filteredEvents = useMemo(() => {
    if (selectedType === 'All') return events;
    return events.filter(
      (e) => e.type.toLowerCase() === selectedType.toLowerCase()
    );
  }, [events, selectedType]);

  const eventArticles = articles.filter((a) => a.category === 'Events');

  const handleSelect = (type) => {
    setSelectedType(type);
    if (type === 'All') setSearchParams({});
    else setSearchParams({ type });
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      <div className="border-b-2 border-gray-900 pb-6">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-pulse-red">
          Calendar • Culture • Nightlife
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950 sm:text-4xl">
          Events &amp; Entertainment Across Gujarat
        </h1>
        <p className="mt-2 max-w-2xl text-sm text-gray-600">
          Upcoming concerts, college festivals, design exhibitions, weekend
          workshops, and community meetups in Ahmedabad, Surat, and Vadodara.
        </p>

        <div className="mt-5 flex flex-wrap gap-2">
          {EVENT_TYPES.map((type) => (
            <button
              key={type}
              type="button"
              onClick={() => handleSelect(type)}
              className={`border px-3 py-1 text-xs font-semibold transition-colors ${
                selectedType.toLowerCase() === type.toLowerCase()
                  ? 'border-pulse-red bg-pulse-red text-white'
                  : 'border-gray-300 bg-white text-gray-700 hover:border-gray-900'
              }`}
            >
              {type}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-8 grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
        {filteredEvents.map((evt) => (
          <EventCard key={evt.id} event={evt} />
        ))}
      </div>

      {eventArticles.length > 0 && (
        <section className="mt-12">
          <SectionHeader
            kicker="Editorial Features"
            title="Cultural & Festival Coverage"
          />
          <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
            {eventArticles.map((article) => (
              <NewsCard key={article.id} article={article} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
