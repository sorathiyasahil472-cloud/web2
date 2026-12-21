import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Bookmark,
  Globe,
  LogOut,
  MapPin,
  Search,
  User,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { formatHeaderToday } from '../utils/dateFormatter';

export default function Header({ onToggleMobileNav, mobileNavOpen }) {
  const { language, setLanguage, t, languages } = useLanguage();
  const { user, isAuthenticated, logout, savedArticleIds } = useAuth();
  const [searchOpen, setSearchOpen] = useState(false);
  const [query, setQuery] = useState('');
  const navigate = useNavigate();

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    const trimmed = query.trim();
    navigate(trimmed ? `/search?q=${encodeURIComponent(trimmed)}` : '/search');
    setSearchOpen(false);
  };

  return (
    <header className="border-b border-gray-200 bg-white">
      {/* Top utility bar */}
      <div className="border-b border-gray-200 bg-gray-50">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 py-2 text-xs text-gray-600 sm:px-6">
          <div className="flex flex-wrap items-center gap-3">
            <span className="font-medium text-gray-800">
              {formatHeaderToday(language)}
            </span>
            <span className="hidden text-gray-300 sm:inline">|</span>
            <span className="inline-flex items-center gap-1 text-gray-700">
              <MapPin className="h-3.5 w-3.5 text-pulse-red" />
              {t('locationLabel')}
            </span>
          </div>

          <div className="flex items-center gap-3">
            {/* Language switcher */}
            <div className="flex items-center gap-1.5">
              <Globe className="h-3.5 w-3.5 text-gray-500" />
              <label htmlFor="lang-select" className="sr-only">
                Select Language
              </label>
              <select
                id="lang-select"
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="rounded border border-gray-300 bg-white px-2 py-0.5 text-xs font-medium text-gray-800 focus:border-gray-900 focus:outline-none"
              >
                {languages.map((lang) => (
                  <option key={lang.code} value={lang.code}>
                    {lang.label}
                  </option>
                ))}
              </select>
            </div>

            <span className="hidden text-gray-300 sm:inline">|</span>

            <Link
              to="/saved"
              className="hidden items-center gap-1 font-medium text-gray-700 hover:text-pulse-red sm:inline-flex"
            >
              <Bookmark className="h-3.5 w-3.5" />
              <span>{t('savedArticles')}</span>
              <span className="rounded bg-gray-200 px-1.5 py-0.2 text-[10px] font-semibold text-gray-800">
                {savedArticleIds.length}
              </span>
            </Link>
          </div>
        </div>
      </div>

      {/* Main masthead */}
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-4 sm:px-6">
        <div className="flex items-center gap-3">
          {/* Mobile menu button */}
          <button
            type="button"
            onClick={onToggleMobileNav}
            aria-label={mobileNavOpen ? 'Close navigation' : 'Open navigation'}
            aria-expanded={mobileNavOpen}
            className="inline-flex h-9 w-9 items-center justify-center rounded border border-gray-300 text-gray-800 hover:bg-gray-100 lg:hidden"
          >
            {mobileNavOpen ? (
              <X className="h-5 w-5" />
            ) : (
              <span className="flex flex-col gap-1">
                <span className="block h-0.5 w-4 bg-gray-900" />
                <span className="block h-0.5 w-4 bg-gray-900" />
                <span className="block h-0.5 w-4 bg-gray-900" />
              </span>
            )}
          </button>

          <Link to="/" className="group block">
            <div className="flex items-center gap-2">
              <span className="inline-block h-2.5 w-2.5 rounded-full bg-pulse-red" />
              <span className="text-[11px] font-bold uppercase tracking-[0.18em] text-pulse-red">
                Gujarat Digital Edition
              </span>
            </div>
            <h1 className="font-editorial text-xl font-bold tracking-tight text-gray-950 transition-colors group-hover:text-pulse-red sm:text-3xl">
              {t('brandName')}
            </h1>
            <p className="hidden text-xs text-gray-500 md:block">
              {t('brandTagline')}
            </p>
          </Link>
        </div>

        {/* Right actions */}
        <div className="flex items-center gap-2 sm:gap-3">
          <button
            type="button"
            onClick={() => setSearchOpen((prev) => !prev)}
            aria-label={t('searchButton')}
            className="inline-flex h-9 items-center gap-1.5 rounded border border-gray-300 px-3 text-xs font-medium text-gray-800 transition-colors hover:border-gray-900 hover:bg-gray-50"
          >
            <Search className="h-4 w-4" />
            <span className="hidden sm:inline">{t('searchButton')}</span>
          </button>

          {isAuthenticated ? (
            <div className="flex items-center gap-2">
              <Link
                to="/profile"
                className="inline-flex h-9 items-center gap-1.5 rounded border border-gray-300 bg-gray-50 px-3 text-xs font-semibold text-gray-900 hover:bg-gray-100"
              >
                <User className="h-3.5 w-3.5 text-pulse-red" />
                <span className="max-w-[90px] truncate">{user.name}</span>
              </Link>
              <button
                type="button"
                onClick={logout}
                title={t('logout')}
                className="inline-flex h-9 items-center gap-1 rounded border border-gray-300 px-2.5 text-xs font-medium text-gray-600 hover:border-gray-900 hover:text-gray-900"
              >
                <LogOut className="h-3.5 w-3.5" />
                <span className="hidden md:inline">{t('logout')}</span>
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <Link
                to="/login"
                className="inline-flex h-9 items-center rounded border border-gray-300 px-3 text-xs font-semibold text-gray-800 transition-colors hover:border-gray-900 hover:bg-gray-50"
              >
                {t('login')}
              </Link>
              <Link
                to="/register"
                className="hidden h-9 items-center rounded bg-gray-950 px-3.5 text-xs font-semibold text-white transition-colors hover:bg-pulse-red sm:inline-flex"
              >
                {t('signUp')}
              </Link>
            </div>
          )}
        </div>
      </div>

      {/* Expandable Search Bar */}
      {searchOpen && (
        <div className="border-t border-gray-200 bg-gray-50">
          <form
            onSubmit={handleSearchSubmit}
            className="mx-auto flex max-w-7xl items-center gap-2 px-4 py-3 sm:px-6"
          >
            <Search className="h-4 w-4 shrink-0 text-gray-400" />
            <input
              type="search"
              autoFocus
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={t('searchPlaceholder')}
              className="w-full bg-transparent text-sm text-gray-900 placeholder-gray-500 focus:outline-none"
            />
            <button
              type="submit"
              className="rounded bg-pulse-red px-4 py-1.5 text-xs font-semibold text-white hover:bg-pulse-redDark"
            >
              {t('searchButton')}
            </button>
            <button
              type="button"
              onClick={() => setSearchOpen(false)}
              aria-label="Close search"
              className="rounded p-1 text-gray-500 hover:bg-gray-200 hover:text-gray-800"
            >
              <X className="h-4 w-4" />
            </button>
          </form>
        </div>
      )}
    </header>
  );
}
