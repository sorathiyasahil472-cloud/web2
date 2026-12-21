import { useState } from 'react';
import { CheckCircle2, Mail } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { newsService } from '../services/newsService';

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function NewsletterSection() {
  const { t } = useLanguage();
  const [email, setEmail] = useState('');
  const [status, setStatus] = useState('idle'); // idle | error | success

  const handleSubmit = async (e) => {
    e.preventDefault();
    const cleaned = email.trim();
    if (!EMAIL_REGEX.test(cleaned)) {
      setStatus('error');
      return;
    }
    await newsService.subscribeNewsletter(cleaned);
    setStatus('success');
    setEmail('');
  };

  return (
    <section className="border-y border-gray-200 bg-gray-50 py-10">
      <div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-6 px-4 sm:px-6 lg:flex-row lg:items-center">
        <div className="max-w-xl">
          <p className="text-[11px] font-bold uppercase tracking-[0.16em] text-pulse-red">
            {t('newsletter.eyebrow')}
          </p>
          <h2 className="mt-1 font-editorial text-2xl font-bold text-gray-950 sm:text-3xl">
            {t('newsletter.title')}
          </h2>
          <p className="mt-2 text-sm text-gray-600">
            {t('newsletter.description')}
          </p>
        </div>

        <div className="w-full max-w-md">
          <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-2 sm:flex-row">
            <div className="relative flex-1">
              <Mail className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
              <input
                type="email"
                value={email}
                onChange={(e) => {
                  setEmail(e.target.value);
                  if (status !== 'idle') setStatus('idle');
                }}
                placeholder={t('newsletter.placeholder')}
                className="w-full border border-gray-300 bg-white py-2.5 pl-9 pr-3 text-sm text-gray-900 focus:border-gray-900 focus:outline-none"
              />
            </div>
            <button
              type="submit"
              className="shrink-0 bg-gray-950 px-5 py-2.5 text-xs font-bold uppercase tracking-wider text-white transition-colors hover:bg-pulse-red"
            >
              {t('newsletter.cta')}
            </button>
          </form>

          {status === 'error' && (
            <p className="mt-2 text-xs font-medium text-pulse-red">
              {t('newsletter.invalidEmail')}
            </p>
          )}
          {status === 'success' && (
            <p className="mt-2 inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700">
              <CheckCircle2 className="h-4 w-4" />
              {t('newsletter.success')}
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
