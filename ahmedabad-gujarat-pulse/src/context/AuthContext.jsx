import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { USE_MOCK_DATA } from '../services/apiClient';
import { authService } from '../services/authService';

const AuthContext = createContext(null);
const SESSION_KEY = 'agp_auth_session';
const SAVED_KEY = 'agp_saved_articles';

const DEFAULT_SAVED_IDS = USE_MOCK_DATA
  ? [
      'ahm-riverfront-phase3-metro-link',
      'sindhu-bhavan-specialty-coffee-wave',
    ]
  : [];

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
    if (USE_MOCK_DATA || !user) {
      try {
        localStorage.setItem(SAVED_KEY, JSON.stringify(savedArticleIds));
      } catch {
        // Ignore storage error
      }
    }
  }, [savedArticleIds, user]);

  useEffect(() => {
    let active = true;
    async function syncBookmarks() {
      if (USE_MOCK_DATA || !user) return;
      try {
        const res = await authService.getBookmarks();
        if (active && res?.articleIds) {
          setSavedArticleIds(res.articleIds);
        }
      } catch {
        // Keep current state if backend unavailable
      }
    }
    syncBookmarks();
    return () => {
      active = false;
    };
  }, [user]);

  const login = useCallback(async ({ email, password }) => {
    const loggedIn = await authService.login({ email, password });
    setUser(loggedIn);
    return loggedIn;
  }, []);

  const register = useCallback(async ({ name, email, password, city = 'Ahmedabad' }) => {
    const created = await authService.register({ name, email, password, city });
    setUser(created);
    return created;
  }, []);

  const logout = useCallback(async () => {
    try {
      if (!USE_MOCK_DATA && user) {
        await authService.logout();
      }
    } catch {
      // Ignore logout network error
    } finally {
      setUser(null);
      if (!USE_MOCK_DATA) setSavedArticleIds([]);
    }
  }, [user]);

  const updateProfile = useCallback(async (updates) => {
    if (!USE_MOCK_DATA) {
      const updated = await authService.updateProfile(updates);
      setUser((prev) => (prev ? { ...prev, ...updated } : prev));
      return updated;
    }
    setUser((prev) => (prev ? { ...prev, ...updates } : prev));
    return updates;
  }, []);

  const toggleBookmark = useCallback(
    async (articleId) => {
      const already = savedArticleIds.includes(articleId);
      if (!USE_MOCK_DATA && user) {
        try {
          const res = already
            ? await authService.removeBookmark(articleId)
            : await authService.addBookmark(articleId);
          if (res?.articleIds) {
            setSavedArticleIds(res.articleIds);
            return;
          }
        } catch {
          // Fall through to local update
        }
      }
      setSavedArticleIds((prev) =>
        prev.includes(articleId)
          ? prev.filter((id) => id !== articleId)
          : [articleId, ...prev]
      );
    },
    [savedArticleIds, user]
  );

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
