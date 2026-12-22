import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Bookmark, CheckCircle2, LogOut, User } from 'lucide-react';
import { GUJARAT_CITIES } from '../data/navigation';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function UserProfilePage() {
  const { user, isAuthenticated, updateProfile, logout, savedArticleIds } = useAuth();
  const { language, setLanguage, languages } = useLanguage();
  const [name, setName] = useState(user?.name || '');
  const [city, setCity] = useState(user?.city || 'Ahmedabad');
  const [savedNotice, setSavedNotice] = useState(false);

  if (!isAuthenticated) {
    return (
      <div className="mx-auto max-w-xl px-4 py-16 text-center sm:px-6">
        <User className="mx-auto h-10 w-10 text-gray-400" />
        <h1 className="mt-3 font-editorial text-3xl font-bold text-gray-950">
          Sign in to view your profile
        </h1>
        <p className="mt-2 text-sm text-gray-600">
          Manage your home Gujarat bureau, edition language, and reading list.
        </p>
        <div className="mt-6 flex justify-center gap-3">
          <Link
            to="/login"
            className="bg-gray-950 px-5 py-2.5 text-xs font-bold uppercase tracking-wider text-white hover:bg-pulse-red"
          >
            Log In
          </Link>
          <Link
            to="/register"
            className="border border-gray-300 px-5 py-2.5 text-xs font-bold uppercase tracking-wider text-gray-800 hover:border-gray-900"
          >
            Sign Up
          </Link>
        </div>
      </div>
    );
  }

  const handleSave = async (e) => {
    e.preventDefault();
    await updateProfile({
      full_name: name.trim() || user.name,
      city,
      preferred_language: language,
    });
    setSavedNotice(true);
    setTimeout(() => setSavedNotice(false), 2500);
  };

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
      <div className="border-b-2 border-gray-900 pb-5">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-pulse-red">
          Reader Account
        </p>
        <div className="mt-1 flex flex-wrap items-center justify-between gap-4">
          <h1 className="font-editorial text-3xl font-bold text-gray-950">
            {user.name}
          </h1>
          <button
            type="button"
            onClick={logout}
            className="inline-flex items-center gap-1.5 border border-gray-300 px-3 py-1.5 text-xs font-semibold text-gray-700 hover:border-gray-900"
          >
            <LogOut className="h-3.5 w-3.5" />
            Log Out
          </button>
        </div>
        <p className="mt-1 text-xs text-gray-500">
          {user.email} • Member since {user.joinedAt}
        </p>
      </div>

      <div className="mt-8 grid grid-cols-1 gap-8 md:grid-cols-3">
        <form
          onSubmit={handleSave}
          className="space-y-4 border border-gray-200 bg-white p-6 md:col-span-2"
        >
          <h2 className="font-editorial text-xl font-bold text-gray-950">
            Reading Preferences
          </h2>

          <div>
            <label
              htmlFor="profile-name"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Display Name
            </label>
            <input
              id="profile-name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="mt-1.5 w-full border border-gray-300 px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            />
          </div>

          <div>
            <label
              htmlFor="profile-city"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Primary City Bureau
            </label>
            <select
              id="profile-city"
              value={city}
              onChange={(e) => setCity(e.target.value)}
              className="mt-1.5 w-full border border-gray-300 bg-white px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            >
              {GUJARAT_CITIES.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label
              htmlFor="profile-lang"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Edition Language
            </label>
            <select
              id="profile-lang"
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="mt-1.5 w-full border border-gray-300 bg-white px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            >
              {languages.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-3 pt-2">
            <button
              type="submit"
              className="bg-gray-950 px-5 py-2 text-xs font-bold uppercase tracking-wider text-white hover:bg-pulse-red"
            >
              Save Changes
            </button>
            {savedNotice && (
              <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700">
                <CheckCircle2 className="h-4 w-4" />
                Preferences updated
              </span>
            )}
          </div>
        </form>

        <div className="border border-gray-200 bg-pulse-paper p-6">
          <Bookmark className="h-6 w-6 text-pulse-red" />
          <h2 className="mt-3 font-editorial text-xl font-bold text-gray-950">
            Saved Reading List
          </h2>
          <p className="mt-1 text-xs text-gray-600">
            You currently have <strong>{savedArticleIds.length}</strong> saved
            articles for offline-style quick access.
          </p>
          <Link
            to="/saved"
            className="mt-5 inline-block bg-pulse-red px-4 py-2 text-xs font-bold uppercase tracking-wider text-white hover:bg-pulse-redDark"
          >
            View Saved Articles
          </Link>
        </div>
      </div>
    </div>
  );
}
