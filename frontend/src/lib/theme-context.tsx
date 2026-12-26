"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { SupportedLanguage, ThemeMode } from "./types";

interface PreferencesContextValue {
  language: SupportedLanguage;
  setLanguage: (lang: SupportedLanguage) => void;
  theme: ThemeMode;
  setTheme: (mode: ThemeMode) => void;
  resolvedTheme: "light" | "dark";
  ttsEnabled: boolean;
  setTtsEnabled: (enabled: boolean) => void;
}

const PreferencesContext = createContext<PreferencesContextValue | undefined>(undefined);

export function PreferencesProvider({ children }: { children: React.ReactNode }) {
  const [language, setLanguageState] = useState<SupportedLanguage>("en");
  const [theme, setThemeState] = useState<ThemeMode>("light");
  const [resolvedTheme, setResolvedTheme] = useState<"light" | "dark">("light");
  const [ttsEnabled, setTtsEnabledState] = useState<boolean>(false);

  useEffect(() => {
    const savedLang = window.localStorage.getItem("nyayamitra_lang") as SupportedLanguage | null;
    if (savedLang === "en" || savedLang === "hi" || savedLang === "te") {
      setLanguageState(savedLang);
    }
    const savedTheme = window.localStorage.getItem("nyayamitra_theme") as ThemeMode | null;
    if (savedTheme === "light" || savedTheme === "dark" || savedTheme === "system") {
      setThemeState(savedTheme);
    }
    const savedTts = window.localStorage.getItem("nyayamitra_tts");
    if (savedTts === "true") {
      setTtsEnabledState(true);
    }
  }, []);

  useEffect(() => {
    const applyTheme = () => {
      const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
      const effective: "light" | "dark" =
        theme === "system" ? (prefersDark ? "dark" : "light") : theme;
      setResolvedTheme(effective);
      document.documentElement.classList.toggle("dark", effective === "dark");
    };
    applyTheme();
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    media.addEventListener("change", applyTheme);
    return () => media.removeEventListener("change", applyTheme);
  }, [theme]);

  const setLanguage = (lang: SupportedLanguage) => {
    setLanguageState(lang);
    window.localStorage.setItem("nyayamitra_lang", lang);
  };

  const setTheme = (mode: ThemeMode) => {
    setThemeState(mode);
    window.localStorage.setItem("nyayamitra_theme", mode);
  };

  const setTtsEnabled = (enabled: boolean) => {
    setTtsEnabledState(enabled);
    window.localStorage.setItem("nyayamitra_tts", String(enabled));
  };

  return (
    <PreferencesContext.Provider
      value={{
        language,
        setLanguage,
        theme,
        setTheme,
        resolvedTheme,
        ttsEnabled,
        setTtsEnabled,
      }}
    >
      {children}
    </PreferencesContext.Provider>
  );
}

export function usePreferences() {
  const ctx = useContext(PreferencesContext);
  if (!ctx) {
    throw new Error("usePreferences must be used within PreferencesProvider");
  }
  return ctx;
}
