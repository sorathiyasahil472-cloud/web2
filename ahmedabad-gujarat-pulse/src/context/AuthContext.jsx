import { createContext, useCallback, useContext, useEffect, useState } from 'react';

const AuthContext = createContext(null);
const SESSION_KEY = 'agp_auth_session';
const SAVED_KEY = 'agp_saved_articles';

const DEFAULT_SAVED_IDS = [
  'ahm-riverfront-phase3-metro-link',
  'sindhu-bhavan-specialty-coffee-wave',
];

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const raw = localStorage.getItem(SESSION_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });

  const [savedArticleIds, setSavedArticleIds] = useState(() => {
    try {
      const raw = localStorage.getItem(SAVED_KEY);
      return raw ? JSON.parse(raw) : DEFAULT_SAVED_IDS;
    } catch {
      return DEFAULT_SAVED_IDS;
    }
  });

  useEffect(() => {
    try {
      if (user) {
        localStorage.setItem(SESSION_KEY, JSON.stringify(user));
      } else {
        localStorage.removeItem(SESSION_KEY);
      }
    } catch {
      // Ignore storage error
    }
  }, [user]);

  useEffect(() => {
    try {
      localStorage.setItem(SAVED_KEY, JSON.stringify(savedArticleIds));
    } catch {
      // Ignore storage error
    }
  }, [savedArticleIds]);

  const login = useCallback(({ email, name }) => {
    const derivedName = name || email.split('@')[0].replace(/[._-]/g, ' ');
    const nextUser = {
      id: `usr_${Date.now()}`,
      name: derivedName.charAt(0).toUpperCase() + derivedName.slice(1),
      email,
      city: 'Ahmedabad',
      preferredLanguage: 'en',
      joinedAt: '2026-12-18',
      token: 'demo-jwt-placeholder',
    };
    setUser(nextUser);
    return nextUser;
  }, []);

  const register = useCallback(({ name, email, city = 'Ahmedabad' }) => {
    const nextUser = {
      id: `usr_${Date.now()}`,
      name,
      email,
      city,
      preferredLanguage: 'en',
      joinedAt: new Date().toISOString().slice(0, 10),
      token: 'demo-jwt-placeholder',
    };
    setUser(nextUser);
    return nextUser;
  }, []);

  const logout = useCallback(() => {
    setUser(null);
  }, []);

  const updateProfile = useCallback((updates) => {
    setUser((prev) => (prev ? { ...prev, ...updates } : prev));
  }, []);

  const toggleBookmark = useCallback((articleId) => {
    setSavedArticleIds((prev) =>
      prev.includes(articleId)
        ? prev.filter((id) => id !== articleId)
        : [articleId, ...prev]
    );
  }, []);

  const isBookmarked = useCallback(
    (articleId) => savedArticleIds.includes(articleId),
    [savedArticleIds]
  );

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
        updateProfile,
        savedArticleIds,
        toggleBookmark,
        isBookmarked,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return ctx;
}
