"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BookOpen,
  Globe,
  History,
  Home,
  LogIn,
  LogOut,
  Menu,
  MessageSquare,
  Moon,
  Scale,
  Settings,
  Shield,
  Sun,
  UserCircle2,
  X,
} from "lucide-react";
import { I18N, LANGUAGE_LABELS } from "@/lib/i18n";
import { useAuth } from "@/lib/auth-context";
import { usePreferences } from "@/lib/theme-context";
import { SupportedLanguage } from "@/lib/types";

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { language, setLanguage, resolvedTheme, setTheme } = usePreferences();
  const { user, logout } = useAuth();
  const t = I18N[language];
  const [mobileOpen, setMobileOpen] = useState(false);

  const isAuthPage = pathname === "/login" || pathname === "/register";
  const isLanding = pathname === "/";

  const navItems = [
    { href: "/", label: t.nav.home, icon: Home },
    { href: "/chat", label: t.nav.chat, icon: MessageSquare },
    { href: "/schemes", label: t.nav.schemes, icon: BookOpen },
    { href: "/legal", label: t.nav.legal, icon: Scale },
    { href: "/history", label: t.nav.history, icon: History },
    ...(user?.role === "admin" ? [{ href: "/admin", label: t.nav.admin, icon: Shield }] : []),
    { href: "/settings", label: t.nav.settings, icon: Settings },
  ];

  const toggleTheme = () => {
    setTheme(resolvedTheme === "dark" ? "light" : "dark");
  };

  if (isAuthPage) {
    return (
      <div className="min-h-screen flex flex-col bg-slate-50 dark:bg-slate-950">
        <header className="flex items-center justify-between px-6 py-4 border-b border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-900/80 backdrop-blur">
          <Link href="/" className="flex items-center gap-2.5 font-bold text-lg text-slate-900 dark:text-white">
            <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-blue-700 text-white shadow-sm">
              <Scale className="h-5 w-5" />
            </span>
            <span>{t.appName}</span>
          </Link>
          <div className="flex items-center gap-2">
            <LanguageSwitcher language={language} setLanguage={setLanguage} />
            <button
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="p-2 rounded-lg border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
            >
              {resolvedTheme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </header>
        <main className="flex-1 flex items-center justify-center p-4">{children}</main>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-slate-950">
      {/* Desktop Sidebar (hidden on landing page for clean marketing hero, shown on app workspaces) */}
      {!isLanding && (
        <aside className="hidden lg:flex lg:w-68 lg:flex-col border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900">
          <div className="flex items-center gap-3 px-5 py-4 border-b border-slate-200 dark:border-slate-800">
            <Link href="/" className="flex items-center gap-2.5">
              <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-blue-700 text-white shadow-sm">
                <Scale className="h-5 w-5" />
              </span>
              <div>
                <div className="font-bold text-sm text-slate-900 dark:text-white leading-tight">
                  {t.appName}
                </div>
                <div className="text-[11px] text-slate-500 dark:text-slate-400">
                  Telugu • Hindi • English
                </div>
              </div>
            </Link>
          </div>

          <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active =
                item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                    active
                      ? "bg-blue-50 text-blue-700 dark:bg-blue-950/60 dark:text-blue-300"
                      : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/70"
                  }`}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>

          <div className="p-4 border-t border-slate-200 dark:border-slate-800">
            {user ? (
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2.5 min-w-0">
                  <UserCircle2 className="h-8 w-8 text-blue-600 dark:text-blue-400 shrink-0" />
                  <div className="min-w-0">
                    <p className="text-xs font-semibold truncate text-slate-900 dark:text-slate-100">
                      {user.full_name}
                    </p>
                    <p className="text-[11px] text-slate-500 dark:text-slate-400 uppercase tracking-wide">
                      {user.role}
                    </p>
                  </div>
                </div>
                <button
                  onClick={logout}
                  title={t.nav.logout}
                  className="p-2 rounded-lg text-slate-500 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition-colors"
                >
                  <LogOut className="h-4 w-4" />
                </button>
              </div>
            ) : (
              <Link
                href="/login"
                className="flex items-center justify-center gap-2 w-full py-2 px-3 rounded-xl bg-blue-700 hover:bg-blue-800 text-white text-sm font-medium transition-colors"
              >
                <LogIn className="h-4 w-4" />
                <span>{t.nav.login}</span>
              </Link>
            )}
          </div>
        </aside>
      )}

      {/* Mobile Slide-Over Sidebar */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-slate-950/50 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative w-72 max-w-[85vw] bg-white dark:bg-slate-900 h-full flex flex-col border-r border-slate-200 dark:border-slate-800 z-10">
            <div className="flex items-center justify-between px-5 py-4 border-b border-slate-200 dark:border-slate-800">
              <div className="flex items-center gap-2.5 font-bold text-slate-900 dark:text-white">
                <Scale className="h-5 w-5 text-blue-700 dark:text-blue-400" />
                <span>{t.appName}</span>
              </div>
              <button
                onClick={() => setMobileOpen(false)}
                className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <nav className="flex-1 p-3 space-y-1">
              {navItems.map((item) => {
                const Icon = item.icon;
                const active =
                  item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium ${
                      active
                        ? "bg-blue-50 text-blue-700 dark:bg-blue-950/60 dark:text-blue-300"
                        : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
                    }`}
                  >
                    <Icon className="h-4 w-4" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </nav>
          </aside>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 flex items-center justify-between gap-3 px-4 sm:px-6 py-3 border-b border-slate-200 dark:border-slate-800 bg-white/90 dark:bg-slate-900/90 backdrop-blur">
          <div className="flex items-center gap-3">
            {!isLanding && (
              <button
                onClick={() => setMobileOpen(true)}
                aria-label="Open navigation"
                className="lg:hidden p-2 rounded-lg border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300"
              >
                <Menu className="h-5 w-5" />
              </button>
            )}
            {isLanding && (
              <Link href="/" className="flex items-center gap-2.5 font-bold text-lg text-slate-900 dark:text-white">
                <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-blue-700 text-white shadow-sm">
                  <Scale className="h-5 w-5" />
                </span>
                <span>{t.appName}</span>
              </Link>
            )}
          </div>

          {isLanding && (
            <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-600 dark:text-slate-300">
              <Link href="/chat" className="hover:text-blue-700 dark:hover:text-blue-400 transition-colors">
                {t.nav.chat}
              </Link>
              <Link href="/schemes" className="hover:text-blue-700 dark:hover:text-blue-400 transition-colors">
                {t.nav.schemes}
              </Link>
              <Link href="/legal" className="hover:text-blue-700 dark:hover:text-blue-400 transition-colors">
                {t.nav.legal}
              </Link>
              {user?.role === "admin" && (
                <Link href="/admin" className="hover:text-blue-700 dark:hover:text-blue-400 transition-colors">
                  {t.nav.admin}
                </Link>
              )}
            </nav>
          )}

          <div className="flex items-center gap-2 sm:gap-3">
            <LanguageSwitcher language={language} setLanguage={setLanguage} />
            <button
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="p-2 rounded-xl border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            >
              {resolvedTheme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            {isLanding && (
              <div className="flex items-center gap-2">
                {user ? (
                  <Link
                    href="/chat"
                    className="px-3.5 py-2 rounded-xl bg-blue-700 hover:bg-blue-800 text-white text-sm font-medium transition-colors"
                  >
                    {t.nav.chat}
                  </Link>
                ) : (
                  <Link
                    href="/login"
                    className="px-3.5 py-2 rounded-xl bg-blue-700 hover:bg-blue-800 text-white text-sm font-medium transition-colors"
                  >
                    {t.nav.login}
                  </Link>
                )}
              </div>
            )}
          </div>
        </header>

        <main className="flex-1 min-w-0">{children}</main>
      </div>
    </div>
  );
}

function LanguageSwitcher({
  language,
  setLanguage,
}: {
  language: SupportedLanguage;
  setLanguage: (l: SupportedLanguage) => void;
}) {
  return (
    <div className="inline-flex items-center gap-1 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800/70 p-1">
      <Globe className="h-3.5 w-3.5 ml-1.5 text-slate-500 dark:text-slate-400 hidden sm:block" />
      {(["en", "hi", "te"] as SupportedLanguage[]).map((code) => (
        <button
          key={code}
          type="button"
          onClick={() => setLanguage(code)}
          className={`px-2 py-1 rounded-lg text-xs font-medium transition-colors ${
            language === code
              ? "bg-blue-700 text-white shadow-xs"
              : "text-slate-600 dark:text-slate-300 hover:bg-slate-200/60 dark:hover:bg-slate-700"
          }`}
        >
          {LANGUAGE_LABELS[code].native}
        </button>
      ))}
    </div>
  );
}
