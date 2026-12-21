import { Link } from 'react-router-dom';
import { Radio } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { useNews } from '../context/NewsContext';

export default function BreakingNewsTicker() {
  const { t } = useLanguage();
  const { breakingNews } = useNews();

  if (!breakingNews || breakingNews.length === 0) return null;

  // Duplicate list for seamless marquee loop
  const tickerItems = [...breakingNews, ...breakingNews];

  return (
    <div className="border-b border-red-800 bg-pulse-red text-white">
      <div className="mx-auto flex max-w-7xl items-center px-4 py-2 sm:px-6">
        <div className="mr-3 flex shrink-0 items-center gap-1.5 border-r border-red-400/60 pr-3">
          <Radio className="h-3.5 w-3.5 animate-pulse text-white" />
          <span className="text-[11px] font-bold uppercase tracking-wider">
            {t('breakingNews')}
          </span>
        </div>

        <div className="ticker-mask relative flex-1 overflow-hidden">
          <div className="ticker-track flex w-max animate-ticker items-center gap-8 whitespace-nowrap">
            {tickerItems.map((story, idx) => (
              <Link
                key={`${story.id}-${idx}`}
                to={`/article/${story.slug}`}
                className="inline-flex items-center gap-2 text-xs font-medium text-white/95 hover:underline sm:text-[13px]"
              >
                <span className="rounded bg-white/15 px-1.5 py-0.5 text-[10px] font-bold uppercase">
                  {story.city}
                </span>
                <span>{story.localizedHeadline}</span>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
