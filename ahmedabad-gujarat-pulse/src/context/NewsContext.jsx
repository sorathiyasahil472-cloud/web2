import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { getLocalizedArticle } from '../data/articles';
import { newsService } from '../services/newsService';
import { useLanguage } from './LanguageContext';

const NewsContext = createContext(null);
const POLL_INTERVAL_MS = 60000;
const PAGE_SIZE = 24;

export function NewsProvider({ children }) {
  const { language } = useLanguage();
  const [articles, setArticles] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalArticles, setTotalArticles] = useState(0);
  const [events, setEvents] = useState([]);
  const [cafes, setCafes] = useState([]);
  const [studentUpdates, setStudentUpdates] = useState([]);
  const [civicWidgets, setCivicWidgets] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState('');

  const fetchLatestEdition = useCallback(
    async ({ silent = false } = {}) => {
      if (!silent) {
        setLoading(true);
        setError('');
      }
      try {
        const [artPage, evts, cafeList, stuList, widgets] = await Promise.all([
          newsService.getArticlesPaged({ lang: language, page: 1, page_size: PAGE_SIZE }),
          newsService.getEvents(),
          newsService.getCafes(),
          newsService.getStudentUpdates(),
          newsService.getCivicWidgets(),
        ]);
        setArticles((prev) => {
          if (silent && page > 1) {
            const seen = new Set(artPage.items.map((a) => a.id));
            const rest = prev.filter((a) => !seen.has(a.id));
            return [...artPage.items, ...rest];
          }
          return artPage.items;
        });
        if (!silent || page === 1) {
          setPage(artPage.page || 1);
        }
        setTotalPages(artPage.total_pages || 1);
        setTotalArticles(artPage.total || artPage.items.length);
        setEvents(evts);
        setCafes(cafeList);
        setStudentUpdates(stuList);
        setCivicWidgets(widgets);
      } catch (err) {
        if (!silent) setError(err?.message || 'Unable to load newsroom data.');
      } finally {
        if (!silent) setLoading(false);
      }
    },
    [language, page]
  );

  useEffect(() => {
    fetchLatestEdition({ silent: false });
  }, [language]); // eslint-disable-line react-hooks/exhaustive-deps

  // Automatic background refresh every 60s & when user returns to tab
  useEffect(() => {
    const timer = setInterval(() => {
      if (typeof document === 'undefined' || document.visibilityState === 'visible') {
        fetchLatestEdition({ silent: true });
      }
    }, POLL_INTERVAL_MS);

    const handleVisibility = () => {
      if (document.visibilityState === 'visible') {
        fetchLatestEdition({ silent: true });
      }
    };
    document.addEventListener('visibilitychange', handleVisibility);
    return () => {
      clearInterval(timer);
      document.removeEventListener('visibilitychange', handleVisibility);
    };
  }, [fetchLatestEdition]);

  const loadMoreArticles = useCallback(async () => {
    if (loadingMore || page >= totalPages) return;
    setLoadingMore(true);
    try {
      const nextPage = page + 1;
      const artPage = await newsService.getArticlesPaged({
        lang: language,
        page: nextPage,
        page_size: PAGE_SIZE,
      });
      setArticles((prev) => {
        const seen = new Set(prev.map((a) => a.id));
        return [...prev, ...artPage.items.filter((a) => !seen.has(a.id))];
      });
      setPage(nextPage);
      setTotalPages(artPage.total_pages || totalPages);
      setTotalArticles(artPage.total || totalArticles);
    } finally {
      setLoadingMore(false);
    }
  }, [language, loadingMore, page, totalArticles, totalPages]);

  const localizedArticles = useMemo(
    () =>
      [...articles]
        .sort((a, b) => new Date(b.publishedAt) - new Date(a.publishedAt))
        .map((a) => getLocalizedArticle(a, language)),
    [articles, language]
  );

  const breakingNews = useMemo(
    () => localizedArticles.filter((a) => a.isBreaking),
    [localizedArticles]
  );

  const heroStories = useMemo(() => {
    const featured = localizedArticles
      .filter((a) => a.isFeaturedHero)
      .sort((a, b) => (a.heroRank || 99) - (b.heroRank || 99));
    return featured.length >= 3 ? featured.slice(0, 3) : localizedArticles.slice(0, 3);
  }, [localizedArticles]);

  const filterArticles = ({
    query = '',
    category = '',
    city = '',
    articleLanguage = '',
    sort = 'latest',
  } = {}) => {
    const q = query.trim().toLowerCase();
    let list = localizedArticles.filter((item) => {
      if (category && item.category.toLowerCase() !== category.toLowerCase()) {
        return false;
      }
      if (city && item.city.toLowerCase() !== city.toLowerCase()) {
        return false;
      }
      if (articleLanguage && item.language !== articleLanguage) {
        return false;
      }
      if (q) {
        const haystack = [
          item.localizedHeadline,
          item.localizedSummary,
          item.headline?.en,
          item.city,
          item.category,
          item.sourceName,
          ...(item.tags || []),
        ]
          .filter(Boolean)
          .join(' ')
          .toLowerCase();
        if (!haystack.includes(q)) return false;
      }
      return true;
    });

    list = [...list].sort((a, b) => {
      const diff = new Date(b.publishedAt) - new Date(a.publishedAt);
      return sort === 'oldest' ? -diff : diff;
    });
    return list;
  };

  return (
    <NewsContext.Provider
      value={{
        articles: localizedArticles,
        breakingNews,
        heroStories,
        events,
        cafes,
        studentUpdates,
        civicWidgets,
        loading,
        loadingMore,
        hasMore: page < totalPages,
        totalArticles,
        error,
        refreshNews: () => fetchLatestEdition({ silent: true }),
        loadMoreArticles,
        filterArticles,
      }}
    >
      {children}
    </NewsContext.Provider>
  );
}

export function useNews() {
  const ctx = useContext(NewsContext);
  if (!ctx) {
    throw new Error('useNews must be used within a NewsProvider');
  }
  return ctx;
}
