import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { getLocalizedArticle } from '../data/articles';
import { newsService } from '../services/newsService';
import { useLanguage } from './LanguageContext';

const NewsContext = createContext(null);

export function NewsProvider({ children }) {
  const { language } = useLanguage();
  const [articles, setArticles] = useState([]);
  const [events, setEvents] = useState([]);
  const [cafes, setCafes] = useState([]);
  const [studentUpdates, setStudentUpdates] = useState([]);
  const [civicWidgets, setCivicWidgets] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    async function loadAll() {
      setLoading(true);
      setError('');
      try {
        const [arts, evts, cafeList, stuList, widgets] = await Promise.all([
          newsService.getArticles({ lang: language }),
          newsService.getEvents(),
          newsService.getCafes(),
          newsService.getStudentUpdates(),
          newsService.getCivicWidgets(),
        ]);
        if (!active) return;
        setArticles(arts);
        setEvents(evts);
        setCafes(cafeList);
        setStudentUpdates(stuList);
        setCivicWidgets(widgets);
      } catch (err) {
        if (active) setError(err?.message || 'Unable to load newsroom data.');
      } finally {
        if (active) setLoading(false);
      }
    }
    loadAll();
    return () => {
      active = false;
    };
  }, [language]);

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
        error,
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
