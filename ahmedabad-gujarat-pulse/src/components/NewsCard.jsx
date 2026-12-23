import { Link } from 'react-router-dom';
import { Bookmark, Clock, MapPin } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { formatEditorialDate } from '../utils/dateFormatter';
import { handleImageError } from '../utils/imageFallback';

export default function NewsCard({ article, variant = 'default' }) {
  const { t } = useLanguage();
  const { isBookmarked, toggleBookmark } = useAuth();
  const saved = isBookmarked(article.id);

  if (variant === 'horizontal') {
    return (
      <article className="group flex flex-col gap-4 border-b border-gray-200 pb-5 sm:flex-row">
        <Link
          to={`/article/${article.slug}`}
          className="block w-full shrink-0 overflow-hidden bg-gray-100 sm:w-44"
        >
          <img
            src={article.image}
            alt={article.localizedHeadline}
            onError={(e) =>
              handleImageError(e, article.localizedHeadline, article.category)
            }
            className="aspect-[16/10] h-full w-full object-cover transition-transform duration-300 group-hover:scale-[1.03]"
            loading="lazy"
          />
        </Link>

        <div className="flex flex-1 flex-col justify-between">
          <div>
            <div className="flex items-center justify-between gap-2 text-[11px] font-bold uppercase tracking-wider">
              <div className="flex items-center gap-2">
                <span className="text-pulse-red">{article.category}</span>
                <span className="text-gray-300">•</span>
                <span className="inline-flex items-center gap-0.5 text-gray-500">
                  <MapPin className="h-3 w-3" />
                  {article.city}
                </span>
              </div>
              <button
                type="button"
                onClick={() => toggleBookmark(article.id)}
                aria-label={saved ? t('bookmarked') : t('bookmark')}
                className={`p-1 transition-colors ${
                  saved ? 'text-pulse-red' : 'text-gray-400 hover:text-gray-800'
                }`}
              >
                <Bookmark className={`h-3.5 w-3.5 ${saved ? 'fill-current' : ''}`} />
              </button>
            </div>

            <Link to={`/article/${article.slug}`}>
              <h3 className="mt-1.5 font-editorial text-lg font-bold leading-snug text-gray-950 transition-colors group-hover:text-pulse-red">
                {article.localizedHeadline}
              </h3>
            </Link>
            <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-gray-600">
              {article.localizedSummary}
            </p>
          </div>

          <div className="mt-3 flex items-center justify-between text-[11px] text-gray-500">
            <span>{formatEditorialDate(article.publishedAt)}</span>
            <span className="inline-flex items-center gap-1">
              <Clock className="h-3 w-3" />
              {article.readingTime} {t('minRead')}
            </span>
          </div>
        </div>
      </article>
    );
  }

  return (
    <article className="group flex h-full flex-col border border-gray-200 bg-white transition-shadow hover:shadow-md">
      <Link
        to={`/article/${article.slug}`}
        className="relative block overflow-hidden bg-gray-100"
      >
        <img
          src={article.image}
          alt={article.localizedHeadline}
          onError={(e) =>
            handleImageError(e, article.localizedHeadline, article.category)
          }
          className="aspect-[16/10] w-full object-cover transition-transform duration-300 group-hover:scale-[1.03]"
          loading="lazy"
        />
        <span className="absolute left-3 top-3 bg-gray-950/90 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-white">
          {article.category}
        </span>
      </Link>

      <div className="flex flex-1 flex-col justify-between p-4">
        <div>
          <div className="flex items-center justify-between gap-2 text-[11px] text-gray-500">
            <span className="inline-flex items-center gap-1 font-medium text-gray-700">
              <MapPin className="h-3 w-3 text-pulse-red" />
              {article.city}
            </span>
            <span>{formatEditorialDate(article.publishedAt)}</span>
          </div>

          <Link to={`/article/${article.slug}`}>
            <h3 className="mt-2 font-editorial text-lg font-bold leading-snug text-gray-950 transition-colors group-hover:text-pulse-red">
              {article.localizedHeadline}
            </h3>
          </Link>

          <p className="mt-2 line-clamp-3 text-xs leading-relaxed text-gray-600">
            {article.localizedSummary}
          </p>
          {article.sourceName && (
            <p className="mt-1.5 text-[11px] font-medium text-gray-500">
              Source: {article.sourceName}
            </p>
          )}
        </div>

        <div className="mt-4 flex items-center justify-between border-t border-gray-100 pt-3">
          <Link
            to={`/article/${article.slug}`}
            className="text-xs font-bold text-gray-900 transition-colors hover:text-pulse-red"
          >
            {t('readMore')} →
          </Link>
          <div className="flex items-center gap-2">
            <span className="text-[11px] text-gray-400">
              {article.readingTime} {t('minRead')}
            </span>
            <button
              type="button"
              onClick={() => toggleBookmark(article.id)}
              aria-label={saved ? t('bookmarked') : t('bookmark')}
              className={`rounded p-1 transition-colors ${
                saved
                  ? 'bg-red-50 text-pulse-red'
                  : 'text-gray-400 hover:bg-gray-100 hover:text-gray-800'
              }`}
            >
              <Bookmark className={`h-3.5 w-3.5 ${saved ? 'fill-current' : ''}`} />
            </button>
          </div>
        </div>
      </div>
    </article>
  );
}
