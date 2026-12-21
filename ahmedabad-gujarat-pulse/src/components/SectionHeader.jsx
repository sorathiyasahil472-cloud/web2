import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

export default function SectionHeader({
  title,
  kicker,
  viewAllTo,
  viewAllLabel,
  accent = 'dark',
}) {
  const { t } = useLanguage();
  const ruleColor = accent === 'red' ? 'border-pulse-red' : 'border-gray-900';

  return (
    <div className={`mb-6 border-t-2 ${ruleColor} pt-3`}>
      <div className="flex flex-wrap items-end justify-between gap-2">
        <div>
          {kicker && (
            <p className="text-[11px] font-bold uppercase tracking-[0.14em] text-pulse-red">
              {kicker}
            </p>
          )}
          <h2 className="font-editorial text-2xl font-bold tracking-tight text-gray-950 sm:text-[26px]">
            {title}
          </h2>
        </div>

        {viewAllTo && (
          <Link
            to={viewAllTo}
            className="inline-flex items-center gap-1 text-xs font-bold uppercase tracking-wider text-gray-700 transition-colors hover:text-pulse-red"
          >
            <span>{viewAllLabel || t('viewAll')}</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        )}
      </div>
    </div>
  );
}
