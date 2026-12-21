import { Link } from 'react-router-dom';
import { ArrowRight, Clock, MapPin } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { formatEditorialDate } from '../utils/dateFormatter';
import { handleImageError } from '../utils/imageFallback';

export default function HeroSection({ stories }) {
  const { t } = useLanguage();
  if (!stories || stories.length === 0) return null;

  const [lead, ...secondary] = stories;

  return (
    <section aria-label={t('sections.topStories')} className="border-b border-gray-200 pb-10">
      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        {/* Primary Featured Story */}
        <article className="group lg:col-span-7 lg:border-r lg:border-gray-200 lg:pr-8">
          <Link
            to={`/article/${lead.slug}`}
            className="block overflow-hidden bg-gray-100"
          >
            <img
              src={lead.image}
              alt={lead.localizedHeadline}
              onError={(e) =>
                handleImageError(e, lead.localizedHeadline, lead.category)
              }
              className="aspect-[16/10] w-full object-cover transition-transform duration-500 group-hover:scale-[1.02]"
            />
          </Link>

          <div className="mt-4">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="bg-pulse-red px-2 py-0.5 text-[11px] font-bold uppercase tracking-wider text-white">
                {lead.category}
              </span>
              <span className="inline-flex items-center gap-1 font-semibold text-gray-700">
                <MapPin className="h-3.5 w-3.5 text-pulse-red" />
                {lead.city}
              </span>
              <span className="text-gray-300">•</span>
              <span className="text-gray-500">
                {formatEditorialDate(lead.publishedAt, true)}
              </span>
            </div>

            <Link to={`/article/${lead.slug}`}>
              <h2 className="mt-3 font-editorial text-2xl font-bold leading-tight tracking-tight text-gray-950 transition-colors group-hover:text-pulse-red sm:text-4xl">
                {lead.localizedHeadline}
              </h2>
            </Link>

            <p className="mt-3 text-sm leading-relaxed text-gray-600 sm:text-base">
              {lead.localizedSummary}
            </p>

            <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-gray-100 pt-3">
              <div className="flex items-center gap-3 text-xs text-gray-500">
                <span className="font-semibold text-gray-800">
                  By {lead.author.name}
                </span>
                <span className="inline-flex items-center gap-1">
                  <Clock className="h-3.5 w-3.5" />
                  {lead.readingTime} {t('minRead')}
                </span>
              </div>

              <Link
                to={`/article/${lead.slug}`}
                className="inline-flex items-center gap-1 text-xs font-bold uppercase tracking-wider text-pulse-red hover:underline"
              >
                <span>{t('readMore')}</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            </div>
          </div>
        </article>

        {/* Two Secondary Editorial Stories */}
        <div className="flex flex-col divide-y divide-gray-200 lg:col-span-5">
          {secondary.slice(0, 2).map((story, idx) => (
            <article
              key={story.id}
              className={`group flex flex-col gap-3 ${idx === 0 ? 'pb-6' : 'pt-6'}`}
            >
              <Link
                to={`/article/${story.slug}`}
                className="block overflow-hidden bg-gray-100"
              >
                <img
                  src={story.image}
                  alt={story.localizedHeadline}
                  onError={(e) =>
                    handleImageError(e, story.localizedHeadline, story.category)
                  }
                  className="aspect-[16/9] w-full object-cover transition-transform duration-300 group-hover:scale-[1.02]"
                />
              </Link>

              <div>
                <div className="flex flex-wrap items-center gap-2 text-[11px]">
                  <span className="font-bold uppercase tracking-wider text-pulse-red">
                    {story.category}
                  </span>
                  <span className="text-gray-300">•</span>
                  <span className="font-medium text-gray-700">{story.city}</span>
                  <span className="text-gray-300">•</span>
                  <span className="text-gray-500">
                    {formatEditorialDate(story.publishedAt, true)}
                  </span>
                </div>

                <Link to={`/article/${story.slug}`}>
                  <h3 className="mt-1.5 font-editorial text-xl font-bold leading-snug text-gray-950 transition-colors group-hover:text-pulse-red">
                    {story.localizedHeadline}
                  </h3>
                </Link>

                <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-gray-600">
                  {story.localizedSummary}
                </p>

                <Link
                  to={`/article/${story.slug}`}
                  className="mt-2.5 inline-flex items-center gap-1 text-xs font-bold text-gray-900 hover:text-pulse-red"
                >
                  <span>{t('readMore')}</span>
                  <ArrowRight className="h-3 w-3" />
                </Link>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
