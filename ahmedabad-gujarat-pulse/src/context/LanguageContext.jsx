import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { getTranslation, SUPPORTED_LANGUAGES } from '../i18n/translations';

const LanguageContext = createContext(null);
const STORAGE_KEY = 'agp_language';

export function LanguageProvider({ children }) {
  const [language, setLanguageState] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved && SUPPORTED_LANGUAGES.some((l) => l.code === saved)) {
        return saved;
      }
    } catch {
      // Ignore storage error
    }
    return 'en';
  });

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, language);
      document.documentElement.lang = language === 'gu' ? 'gu' : 'en';
    } catch {
      // Ignore storage error
    }
  }, [language]);

  const setLanguage = useCallback((nextLang) => {
    if (SUPPORTED_LANGUAGES.some((l) => l.code === nextLang)) {
      setLanguageState(nextLang);
    }
  }, []);

  const t = useCallback((path) => getTranslation(language, path), [language]);

  return (
    <LanguageContext.Provider
      value={{
        language,
        setLanguage,
        t,
        languages: SUPPORTED_LANGUAGES,
      }}
    >
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  if (!ctx) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return ctx;
}
