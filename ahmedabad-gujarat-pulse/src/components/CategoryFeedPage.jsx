import { useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import NewsCard from './NewsCard';
import SectionHeader from './SectionHeader';
import { useNews } from '../context/NewsContext';

/**
 * Shared editorial desk page layout supporting topic/city chip filtering.
 */
export default function CategoryFeedPage({
  title,
  kicker,
  description,
  category,
  filterOptions = [],
  filterType = 'subTopic', // 'subTopic' | 'city'
  extraSection = null,
}) {
  const { articles } = useNews();
  const [searchParams, setSearchParams] = useSearchParams();
  const initialFilter =
    searchParams.get('topic') || searchParams.get('city') || 'all';
  const [activeFilter, setActiveFilter] = useState(initialFilter);

  useEffect(() => {
    setActiveFilter(
      searchParams.get('topic') || searchParams.get('city') || 'all'
    );
  }, [searchParams, category]);

  const deskArticles = useMemo(() => {
    let list = articles;
    if (category) {
      list = list.filter(
        (a) => a.category.toLowerCase() === category.toLowerCase()
      );
    }
    if (activeFilter !== 'all') {
      list = list.filter((a) => {
        const val = filterType === 'city' ? a.city : a.subTopic;
        return (val || '').toLowerCase() === activeFilter.toLowerCase();
      });
    }
    return list;
  }, [articles, category, activeFilter, filterType]);

  const handleSelectFilter = (val) => {
    setActiveFilter(val);
    if (val === 'all') {
      setSearchParams({});
    } else {
      setSearchParams({ [filterType === 'city' ? 'city' : 'topic']: val });
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      <div className="border-b-2 border-gray-900 pb-6">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-pulse-red">
          {kicker}
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950 sm:text-4xl">
          {title}
        </h1>
        <p className="mt-2 max-w-2xl text-sm text-gray-600">{description}</p>

        {filterOptions.length > 0 && (
          <div className="mt-5 flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => handleSelectFilter('all')}
              className={`border px-3 py-1 text-xs font-semibold transition-colors ${
                activeFilter === 'all'
                  ? 'border-gray-950 bg-gray-950 text-white'
                  : 'border-gray-300 bg-white text-gray-700 hover:border-gray-900'
              }`}
            >
              All Coverage
            </button>
            {filterOptions.map((opt) => (
              <button
                key={opt.value}
                type="button"
                onClick={() => handleSelectFilter(opt.value)}
                className={`border px-3 py-1 text-xs font-semibold transition-colors ${
                  activeFilter.toLowerCase() === opt.value.toLowerCase()
                    ? 'border-pulse-red bg-pulse-red text-white'
                    : 'border-gray-300 bg-white text-gray-700 hover:border-gray-900'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        )}
      </div>

      {deskArticles.length > 0 ? (
        <div className="mt-8 grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {deskArticles.map((article) => (
            <NewsCard key={article.id} article={article} />
          ))}
        </div>
      ) : (
        <div className="mt-8 border border-gray-200 bg-gray-50 p-8 text-center">
          <p className="font-editorial text-xl font-bold text-gray-900">
            No stories under this filter yet
          </p>
          <p className="mt-1 text-xs text-gray-600">
            Try resetting the filter or explore all Gujarat coverage.
          </p>
          <button
            type="button"
            onClick={() => handleSelectFilter('all')}
            className="mt-4 bg-gray-950 px-4 py-2 text-xs font-semibold text-white hover:bg-pulse-red"
          >
            Show All {title}
          </button>
        </div>
      )}

      {extraSection && <div className="mt-12">{extraSection}</div>}

      <div className="mt-12 border-t border-gray-200 pt-8">
        <SectionHeader
          title="Explore All News & Archives"
          kicker="Full Directory"
          viewAllTo="/search"
          viewAllLabel="Open Advanced Search"
        />
        <div className="flex flex-wrap gap-2 text-xs">
          {[
            { label: 'Ahmedabad', to: '/ahmedabad' },
            { label: 'Gujarat', to: '/gujarat' },
            { label: 'Technology', to: '/technology' },
            { label: 'Startups', to: '/startups' },
            { label: 'Events', to: '/events' },
            { label: 'Food & Cafés', to: '/food-cafes' },
            { label: 'Education', to: '/education' },
            { label: 'Student Life', to: '/student-life' },
            { label: 'Business', to: '/business' },
          ].map((link) => (
            <Link
              key={link.to}
              to={link.to}
              className="border border-gray-300 px-3 py-1.5 font-medium text-gray-700 hover:border-gray-900 hover:text-pulse-red"
            >
              {link.label}
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
