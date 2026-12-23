import { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  Bookmark,
  Check,
  Clock,
  Copy,
  MapPin,
  MessageCircle,
  Share2,
} from 'lucide-react';
import NewsCard from '../components/NewsCard';
import SectionHeader from '../components/SectionHeader';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { useNews } from '../context/NewsContext';
import { formatEditorialDate } from '../utils/dateFormatter';
import { handleImageError } from '../utils/imageFallback';
import { newsService } from '../services/newsService';
import { USE_MOCK_DATA } from '../services/apiClient';

export default function ArticleDetailsPage() {
  const { slug } = useParams();
  const { articles } = useNews();
  const { t, language } = useLanguage();
  const { isBookmarked, toggleBookmark } = useAuth();
  const [copied, setCopied] = useState(false);
  const [remoteArticle, setRemoteArticle] = useState(null);

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [slug]);

  useEffect(() => {
    let active = true;
    async function fetchDetail() {
      if (USE_MOCK_DATA || !slug) return;
      try {
        const fetched = await newsService.getArticleBySlugOrId(slug, language);
        if (active && fetched) setRemoteArticle(fetched);
      } catch {
        // Fallback to context article if direct fetch fails
      }
    }
    fetchDetail();
    return () => {
      active = false;
    };
  }, [slug, language]);

  const article = useMemo(
    () => remoteArticle || articles.find((a) => a.slug === slug || a.id === slug),
    [remoteArticle, articles, slug]
  );

  if (!article) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center sm:px-6">
        <p className="text-xs font-bold uppercase tracking-wider text-pulse-red">
          404 • Editorial Archive
        </p>
        <h1 className="mt-2 font-editorial text-3xl font-bold text-gray-950">
          Story not found
        </h1>
        <p className="mt-2 text-sm text-gray-600">
          This dispatch may have moved or is not in the current local edition.
        </p>
        <Link
          to="/"
          className="mt-6 inline-flex items-center gap-2 bg-gray-950 px-5 py-2.5 text-xs font-bold uppercase tracking-wider text-white hover:bg-pulse-red"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Front Page
        </Link>
      </div>
    );
  }

  const saved = isBookmarked(article.id);
  const shareUrl = typeof window !== 'undefined' ? window.location.href : '';
  const whatsappHref = `https://wa.me/?text=${encodeURIComponent(
    `${article.localizedHeadline} — ${shareUrl}`
  )}`;
  const twitterHref = `https://twitter.com/intent/tweet?text=${encodeURIComponent(
    article.localizedHeadline
  )}&url=${encodeURIComponent(shareUrl)}`;

  const handleCopyLink = async () => {
    try {
      await navigator.clipboard.writeText(shareUrl);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  const relatedArticles = articles
    .filter(
      (a) =>
        a.id !== article.id &&
        (a.category === article.category || a.city === article.city)
    )
    .slice(0, 3);

  const moreLocalNews = articles
    .filter((a) => a.id !== article.id && !relatedArticles.some((r) => r.id === a.id))
    .slice(0, 4);

  return (
    <article className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      <div className="mx-auto max-w-3xl">
        {/* Breadcrumb */}
        <div className="mb-4 flex flex-wrap items-center gap-2 text-xs text-gray-500">
          <Link to="/" className="hover:text-pulse-red">
            Home
          </Link>
          <span>/</span>
          <Link
            to={`/search?category=${encodeURIComponent(article.category)}`}
            className="font-semibold text-pulse-red hover:underline"
          >
            {article.category}
          </Link>
          <span>/</span>
          <span className="inline-flex items-center gap-1 text-gray-700">
            <MapPin className="h-3 w-3" />
            {article.city}
          </span>
        </div>

        {/* Headline & Summary */}
        <h1 className="font-editorial text-3xl font-bold leading-tight text-gray-950 sm:text-4xl lg:text-[42px]">
          {article.localizedHeadline}
        </h1>
        <p className="mt-4 text-base leading-relaxed text-gray-600 sm:text-lg">
          {article.localizedSummary}
        </p>

        {/* Author, Dates & Actions Bar */}
        <div className="mt-6 flex flex-col justify-between gap-4 border-y border-gray-200 py-4 sm:flex-row sm:items-center">
          <div>
            <p className="text-sm font-bold text-gray-950">
              {article.author.name}{' '}
              <span className="font-normal text-gray-500">
                — {article.author.role} ({article.author.desk})
              </span>
            </p>
            <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-gray-500">
              <span>
                {t('published')}: {formatEditorialDate(article.publishedAt, true)}
              </span>
              <span>•</span>
              <span>
                {t('updated')}: {formatEditorialDate(article.updatedAt, true)}
              </span>
              <span>•</span>
              <span className="inline-flex items-center gap-1 font-medium text-gray-700">
                <Clock className="h-3.5 w-3.5" />
                {article.readingTime} {t('minRead')}
              </span>
            </div>
          </div>

          {/* Share & Bookmark */}
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => toggleBookmark(article.id)}
              className={`inline-flex items-center gap-1.5 border px-3 py-1.5 text-xs font-semibold transition-colors ${
                saved
                  ? 'border-pulse-red bg-red-50 text-pulse-red'
                  : 'border-gray-300 bg-white text-gray-800 hover:border-gray-900'
              }`}
            >
              <Bookmark className={`h-3.5 w-3.5 ${saved ? 'fill-current' : ''}`} />
              <span>{saved ? t('bookmarked') : t('bookmark')}</span>
            </button>

            <a
              href={whatsappHref}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 border border-emerald-600 bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700"
            >
              <MessageCircle className="h-3.5 w-3.5" />
              <span>WhatsApp</span>
            </a>

            <a
              href={twitterHref}
              target="_blank"
              rel="noreferrer"
              aria-label="Share on X"
              className="inline-flex items-center gap-1 border border-gray-300 px-2.5 py-1.5 text-xs font-semibold text-gray-700 hover:border-gray-900"
            >
              <Share2 className="h-3.5 w-3.5" />
              <span>X</span>
            </a>

            <button
              type="button"
              onClick={handleCopyLink}
              className="inline-flex items-center gap-1 border border-gray-300 px-2.5 py-1.5 text-xs font-semibold text-gray-700 hover:border-gray-900"
            >
              {copied ? (
                <>
                  <Check className="h-3.5 w-3.5 text-emerald-600" />
                  <span>{t('linkCopied')}</span>
                </>
              ) : (
                <>
                  <Copy className="h-3.5 w-3.5" />
                  <span>{t('copyLink')}</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Featured Image */}
        <figure className="my-6">
          <img
            src={article.image}
            alt={article.localizedHeadline}
            onError={(e) =>
              handleImageError(e, article.localizedHeadline, article.category)
            }
            className="aspect-[16/9] w-full bg-gray-100 object-cover"
          />
          {article.imageCaption && (
            <figcaption className="mt-2 border-l-2 border-pulse-red pl-3 text-xs text-gray-500">
              {article.imageCaption}
            </figcaption>
          )}
        </figure>

        {/* Article Body */}
        <div className="space-y-5 text-[16px] leading-[1.8] text-gray-800">
          {article.content.map((paragraph, index) => (
            <p
              key={index}
              className={
                index === 0
                  ? 'first-letter:float-left first-letter:mr-2.5 first-letter:font-editorial first-letter:text-5xl first-letter:font-bold first-letter:leading-none first-letter:text-gray-950'
                  : ''
              }
            >
              {paragraph}
            </p>
          ))}
        </div>

        {/* Tags */}
        {article.tags && article.tags.length > 0 && (
          <div className="mt-8 flex flex-wrap items-center gap-2 border-t border-gray-200 pt-5">
            <span className="text-xs font-bold uppercase tracking-wider text-gray-500">
              Topics:
            </span>
            {article.tags.map((tag) => (
              <Link
                key={tag}
                to={`/search?q=${encodeURIComponent(tag)}`}
                className="border border-gray-300 bg-gray-50 px-2.5 py-1 text-xs font-medium text-gray-700 hover:border-gray-900 hover:text-pulse-red"
              >
                #{tag}
              </Link>
            ))}
          </div>
        )}

        {/* Source Attribution */}
        {(article.sourceName || article.sourceUrl) && (
          <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border border-gray-200 bg-gray-50 p-4 text-xs text-gray-700">
            <div>
              <span className="font-bold uppercase tracking-wider text-gray-900">
                Source Attribution:{' '}
              </span>
              <span>{article.sourceName || 'Syndicated Partner'}</span>
            </div>
            {article.sourceUrl && (
              <a
                href={article.sourceUrl}
                target="_blank"
                rel="noreferrer noopener"
                className="font-bold text-pulse-red hover:underline"
              >
                Read Original Source →
              </a>
            )}
          </div>
        )}
      </div>

      {/* Related Articles */}
      {relatedArticles.length > 0 && (
        <section className="mt-14">
          <SectionHeader
            kicker="Same Desk & Region"
            title={t('relatedArticles')}
          />
          <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
            {relatedArticles.map((item) => (
              <NewsCard key={item.id} article={item} />
            ))}
          </div>
        </section>
      )}

      {/* More Local News */}
      {moreLocalNews.length > 0 && (
        <section className="mt-12">
          <SectionHeader
            kicker="Across Gujarat"
            title={t('moreLocalNews')}
            viewAllTo="/search"
          />
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            {moreLocalNews.map((item) => (
              <NewsCard key={item.id} article={item} variant="horizontal" />
            ))}
          </div>
        </section>
      )}
    </article>
  );
}
