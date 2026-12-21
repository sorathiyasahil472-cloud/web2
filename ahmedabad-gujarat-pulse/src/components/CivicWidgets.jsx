import { Car, CloudSun, Info, TrainFront } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

export default function CivicWidgets({ data }) {
  const { t } = useLanguage();
  if (!data) return null;

  const { weather, traffic, transit, lastSyncedLabel } = data;

  const statusTone = (status) => {
    const s = status.toLowerCase();
    if (s === 'slow') return 'bg-red-50 text-red-700 border-red-200';
    if (s === 'moderate') return 'bg-amber-50 text-amber-800 border-amber-200';
    return 'bg-emerald-50 text-emerald-700 border-emerald-200';
  };

  return (
    <section className="rounded-sm border border-gray-200 bg-pulse-paper p-5 sm:p-6">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-2 border-b border-gray-200 pb-3">
        <div>
          <p className="text-[11px] font-bold uppercase tracking-[0.14em] text-pulse-red">
            {t('sections.civicWidgets')}
          </p>
          <h2 className="font-editorial text-xl font-bold text-gray-950">
            Ahmedabad Utility &amp; Transit Desk
          </h2>
        </div>

        <span className="inline-flex items-center gap-1.5 rounded border border-amber-300 bg-amber-50 px-2.5 py-1 text-[11px] font-semibold text-amber-900">
          <Info className="h-3.5 w-3.5" />
          {t('demoDataBadge')}
        </span>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        {/* Weather Widget */}
        <div className="border border-gray-200 bg-white p-4">
          <div className="flex items-center justify-between">
            <h3 className="font-sans text-xs font-bold uppercase tracking-wider text-gray-700">
              {t('widgets.weatherTitle')}
            </h3>
            <CloudSun className="h-5 w-5 text-amber-500" />
          </div>

          <div className="mt-3 flex items-baseline justify-between">
            <div>
              <span className="font-editorial text-4xl font-bold text-gray-950">
                {weather.temperatureC}°C
              </span>
              <p className="mt-1 text-xs font-medium text-gray-600">
                {weather.condition}
              </p>
            </div>
            <div className="text-right text-xs text-gray-500">
              <p>
                {t('widgets.feelsLike')}: <strong className="text-gray-800">{weather.feelsLikeC}°C</strong>
              </p>
              <p>
                {t('widgets.humidity')}: <strong className="text-gray-800">{weather.humidity}</strong>
              </p>
              <p>
                {t('widgets.aqi')}: <strong className="text-amber-700">{weather.aqi} ({weather.aqiLabel})</strong>
              </p>
            </div>
          </div>
        </div>

        {/* Traffic Widget */}
        <div className="border border-gray-200 bg-white p-4">
          <div className="flex items-center justify-between">
            <h3 className="font-sans text-xs font-bold uppercase tracking-wider text-gray-700">
              {t('widgets.trafficTitle')}
            </h3>
            <Car className="h-5 w-5 text-gray-700" />
          </div>

          <ul className="mt-3 divide-y divide-gray-100 text-xs">
            {traffic.map((item) => (
              <li
                key={item.corridor}
                className="flex items-center justify-between gap-2 py-2"
              >
                <span className="truncate font-medium text-gray-800">
                  {item.corridor}
                </span>
                <span
                  className={`shrink-0 rounded border px-1.5 py-0.5 text-[10px] font-bold ${statusTone(
                    item.status
                  )}`}
                >
                  {item.status} ({item.delay})
                </span>
              </li>
            ))}
          </ul>
        </div>

        {/* Transit Widget */}
        <div className="border border-gray-200 bg-white p-4">
          <div className="flex items-center justify-between">
            <h3 className="font-sans text-xs font-bold uppercase tracking-wider text-gray-700">
              {t('widgets.transitTitle')}
            </h3>
            <TrainFront className="h-5 w-5 text-pulse-red" />
          </div>

          <ul className="mt-3 divide-y divide-gray-100 text-xs">
            {transit.map((line) => (
              <li key={line.line} className="py-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium text-gray-800">{line.line}</span>
                  <span className="shrink-0 rounded bg-emerald-50 px-1.5 py-0.5 text-[10px] font-bold text-emerald-700">
                    {line.status}
                  </span>
                </div>
                <p className="mt-0.5 text-[11px] text-gray-500">
                  Headway: {line.frequency}
                </p>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <p className="mt-3 text-[11px] text-gray-500">{lastSyncedLabel}</p>
    </section>
  );
}
