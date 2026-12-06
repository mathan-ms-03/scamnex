"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiRequest, getStoredToken, setStoredToken } from "@/lib/api";
import { LanguageCode, User } from "@/types/scamnex";

interface AppContextType {
  user: User | null;
  authLoading: boolean;
  theme: "dark" | "light";
  language: LanguageCode;
  setTheme: (theme: "dark" | "light") => void;
  toggleTheme: () => void;
  setLanguage: (lang: LanguageCode) => void;
  refreshUser: () => Promise<void>;
  loginWithToken: (token: string, user: User) => void;
  logout: () => Promise<void>;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [theme, setThemeState] = useState<"dark" | "light">("dark");
  const [language, setLanguageState] = useState<LanguageCode>("en");

  const applyThemeDom = useCallback((nextTheme: "dark" | "light") => {
    if (typeof document === "undefined") return;
    const root = document.documentElement;
    if (nextTheme === "dark") {
      root.classList.add("dark");
    } else {
      root.classList.remove("dark");
    }
    localStorage.setItem("scamnex_theme", nextTheme);
  }, []);

  const setTheme = useCallback(
    (nextTheme: "dark" | "light") => {
      setThemeState(nextTheme);
      applyThemeDom(nextTheme);
    },
    [applyThemeDom]
  );

  const toggleTheme = useCallback(() => {
    setTheme(theme === "dark" ? "light" : "dark");
  }, [theme, setTheme]);

  const setLanguage = useCallback((lang: LanguageCode) => {
    setLanguageState(lang);
    if (typeof window !== "undefined") {
      localStorage.setItem("scamnex_lang", lang);
    }
  }, []);

  const refreshUser = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setUser(null);
      setAuthLoading(false);
      return;
    }
    try {
      const me = await apiRequest<User>("/auth/me");
      setUser(me);
      if (me.profile?.preferred_language) {
        setLanguageState(me.profile.preferred_language);
      }
      if (me.profile?.theme_preference) {
        setTheme(me.profile.theme_preference);
      }
    } catch {
      setStoredToken(null);
      setUser(null);
    } finally {
      setAuthLoading(false);
    }
  }, [setTheme]);

  useEffect(() => {
    const savedTheme =
      typeof window !== "undefined"
        ? (localStorage.getItem("scamnex_theme") as "dark" | "light" | null)
        : null;
    const savedLang =
      typeof window !== "undefined"
        ? (localStorage.getItem("scamnex_lang") as LanguageCode | null)
        : null;
    applyThemeDom(savedTheme || "dark");
    setThemeState(savedTheme || "dark");
    if (savedLang) setLanguageState(savedLang);
    refreshUser();
  }, [applyThemeDom, refreshUser]);

  const loginWithToken = useCallback(
    (token: string, usr: User) => {
      setStoredToken(token);
      setUser(usr);
      if (usr.profile?.preferred_language) {
        setLanguage(usr.profile.preferred_language);
      }
      if (usr.profile?.theme_preference) {
        setTheme(usr.profile.theme_preference);
      }
    },
    [setLanguage, setTheme]
  );

  const logout = useCallback(async () => {
    try {
      if (getStoredToken()) {
        await apiRequest("/auth/logout", { method: "POST" });
      }
    } catch {
      // ignore network error during logout
    }
    setStoredToken(null);
    setUser(null);
  }, []);

  return (
    <AppContext.Provider
      value={{
        user,
        authLoading,
        theme,
        language,
        setTheme,
        toggleTheme,
        setLanguage,
        refreshUser,
        loginWithToken,
        logout,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside AppProvider");
  return ctx;
}
