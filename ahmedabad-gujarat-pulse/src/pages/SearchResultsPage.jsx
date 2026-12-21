import { useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { RotateCcw, Search } from 'lucide-react';
import NewsCard from '../components/NewsCard';
import { ARTICLE_CATEGORIES, GUJARAT_CITIES } from '../data/navigation';
import { useLanguage } from '../context/LanguageContext';
import { useNews } from '../context/NewsContext';

export default function SearchResultsPage() {
  const { t } = useLanguage();
  const { filterArticles } = useNews();
  const [searchParams, setSearchParams] = useSearchParams();

  const [query, setQuery] = useState(searchParams.get('q') || '');
  const [category, setCategory] = useState(searchParams.get('category') || '');
  const [city, setCity] = useState(searchParams.get('city') || '');
  const [articleLanguage, setArticleLanguage] = useState(
    searchParams.get('lang') || ''
  );
  const [sort, setSort] = useState(searchParams.get('sort') || 'latest');

  useEffect(() => {
    setQuery(searchParams.get('q') || '');
    setCategory(searchParams.get('category') || '');
    setCity(searchParams.get('city') || '');
    setArticleLanguage(searchParams.get('lang') || '');
    setSort(searchParams.get('sort') || 'latest');
  }, [searchParams]);

  const updateParams = (overrides) => {
    const next = {
      q: query,
      category,
      city,
      lang: articleLanguage,
      sort,
      ...overrides,
    };
    const cleaned = {};
    Object.entries(next).forEach(([k, v]) => {
      if (v && !(k === 'sort' && v === 'latest')) cleaned[k] = v;
    });
    setSearchParams(cleaned);
  };

  const results = useMemo(
    () =>
      filterArticles({
        query,
        category,
        city,
        articleLanguage,
        sort,
      }),
    [filterArticles, query, category, city, articleLanguage, sort]
  );

  const handleReset = () => {
    setQuery('');
    setCategory('');
    setCity('');
    setArticleLanguage('');
    setSort('latest');
    setSearchParams({});
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      <div className="border-b-2 border-gray-900 pb-6">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-pulse-red">
          Newsroom Archive &amp; Discovery
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950 sm:text-4xl">
          Search &amp; Filter Gujarat Stories
        </h1>

        {/* Filter Controls */}
        <div className="mt-6 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6">
          <div className="relative lg:col-span-2">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
            <input
              type="search"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                updateParams({ q: e.target.value });
              }}
              placeholder={t('searchPlaceholder')}
              className="w-full border border-gray-300 bg-white py-2 pl-9 pr-3 text-xs text-gray-900 focus:border-gray-900 focus:outline-none"
            />
          </div>

          <select
            value={category}
            onChange={(e) => {
              setCategory(e.target.value);
              updateParams({ category: e.target.value });
            }}
            aria-label="Filter by category"
            className="border border-gray-300 bg-white px-3 py-2 text-xs font-medium text-gray-800 focus:border-gray-900 focus:outline-none"
          >
            <option value="">{t('filters.allCategories')}</option>
            {ARTICLE_CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>

          <select
            value={city}
            onChange={(e) => {
              setCity(e.target.value);
              updateParams({ city: e.target.value });
            }}
            aria-label="Filter by city"
            className="border border-gray-300 bg-white px-3 py-2 text-xs font-medium text-gray-800 focus:border-gray-900 focus:outline-none"
          >
            <option value="">{t('filters.allCities')}</option>
            {GUJARAT_CITIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>

          <select
            value={articleLanguage}
            onChange={(e) => {
              setArticleLanguage(e.target.value);
              updateParams({ lang: e.target.value });
            }}
            aria-label="Filter by article original edition"
            className="border border-gray-300 bg-white px-3 py-2 text-xs font-medium text-gray-800 focus:border-gray-900 focus:outline-none"
          >
            <option value="">{t('filters.allLanguages')}</option>
            <option value="en">English Edition</option>
            <option value="gu">Gujarati Edition</option>
            <option value="hinglish">Hinglish Edition</option>
          </select>

          <select
            value={sort}
            onChange={(e) => {
              setSort(e.target.value);
              updateParams({ sort: e.target.value });
            }}
            aria-label="Sort articles"
            className="border border-gray-300 bg-white px-3 py-2 text-xs font-medium text-gray-800 focus:border-gray-900 focus:outline-none"
          >
            <option value="latest">{t('filters.sortLatest')}</option>
            <option value="oldest">{t('filters.sortOldest')}</option>
          </select>
        </div>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-xs text-gray-600">
          <p>
            Showing <strong className="text-gray-950">{results.length}</strong>{' '}
            {t('filters.resultsCount')}
          </p>
          <button
            type="button"
            onClick={handleReset}
            className="inline-flex items-center gap-1 font-semibold text-gray-700 hover:text-pulse-red"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            {t('filters.reset')}
          </button>
        </div>
      </div>

      {results.length > 0 ? (
        <div className="mt-8 grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {results.map((article) => (
            <NewsCard key={article.id} article={article} />
          ))}
        </div>
      ) : (
        <div className="mt-10 border border-gray-200 bg-gray-50 p-10 text-center">
          <h2 className="font-editorial text-2xl font-bold text-gray-950">
            {t('filters.noResultsTitle')}
          </h2>
          <p className="mt-2 text-sm text-gray-600">
            {t('filters.noResultsDesc')}
          </p>
          <button
            type="button"
            onClick={handleReset}
            className="mt-5 bg-gray-950 px-5 py-2.5 text-xs font-bold uppercase tracking-wider text-white hover:bg-pulse-red"
          >
            {t('filters.reset')}
          </button>
        </div>
      )}
    </div>
  );
}
