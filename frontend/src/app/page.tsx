"use client";

import Link from "next/link";
import {
  ArrowRight,
  BookOpen,
  FileSearch,
  Mic,
  Scale,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { I18N } from "@/lib/i18n";
import { usePreferences } from "@/lib/theme-context";

export default function LandingPage() {
  const { language } = usePreferences();
  const t = I18N[language];

  const features = [
    {
      icon: Mic,
      title: t.landing.feature1Title,
      desc: t.landing.feature1Desc,
      color: "text-blue-600 dark:text-blue-400 bg-blue-50 dark:bg-blue-950/60",
    },
    {
      icon: ShieldCheck,
      title: t.landing.feature2Title,
      desc: t.landing.feature2Desc,
      color: "text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60",
    },
    {
      icon: FileSearch,
      title: t.landing.feature3Title,
      desc: t.landing.feature3Desc,
      color: "text-amber-600 dark:text-amber-400 bg-amber-50 dark:bg-amber-950/60",
    },
    {
      icon: Scale,
      title: t.landing.feature4Title,
      desc: t.landing.feature4Desc,
      color: "text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-950/60",
    },
  ];

  return (
    <div className="animate-fade-slide-up">
      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-slate-200 dark:border-slate-800 bg-gradient-to-b from-blue-50/70 via-white to-slate-50 dark:from-slate-900 dark:via-slate-950 dark:to-slate-950">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-16 sm:py-24">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-blue-100/80 dark:bg-blue-950 text-blue-800 dark:text-blue-300 text-xs font-semibold mb-6">
              <Sparkles className="h-3.5 w-3.5" />
              <span>{t.landing.badge}</span>
            </div>

            <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-tight">
              {t.landing.heroTitle}
            </h1>

            <p className="mt-5 text-base sm:text-lg text-slate-600 dark:text-slate-300 leading-relaxed">
              {t.landing.heroSubtitle}
            </p>

            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                href="/chat"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-blue-700 hover:bg-blue-800 text-white font-semibold text-sm shadow-sm transition-colors"
              >
                <span>{t.landing.startChat}</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                href="/schemes"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-800 dark:text-slate-100 font-semibold text-sm transition-colors"
              >
                <BookOpen className="h-4 w-4 text-amber-600" />
                <span>{t.landing.browseSchemes}</span>
              </Link>
              <Link
                href="/legal"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-800 dark:text-slate-100 font-semibold text-sm transition-colors"
              >
                <Scale className="h-4 w-4 text-indigo-600" />
                <span>{t.landing.legalAid}</span>
              </Link>
            </div>
          </div>

          {/* Example Query Strip */}
          <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white/90 dark:bg-slate-900/80 p-4 shadow-xs">
              <span className="text-[11px] font-bold uppercase tracking-wider text-blue-700 dark:text-blue-400">
                తెలుగు • Telugu
              </span>
              <p className="mt-1.5 text-sm font-medium text-slate-800 dark:text-slate-200">
                &ldquo;రైతులకు ప్రభుత్వం అందించే పథకాల గురించి చెప్పండి.&rdquo;
              </p>
            </div>
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white/90 dark:bg-slate-900/80 p-4 shadow-xs">
              <span className="text-[11px] font-bold uppercase tracking-wider text-amber-700 dark:text-amber-400">
                हिन्दी • Hindi
              </span>
              <p className="mt-1.5 text-sm font-medium text-slate-800 dark:text-slate-200">
                &ldquo;मुफ्त कानूनी सहायता पाने की पात्रता और प्रक्रिया क्या है?&rdquo;
              </p>
            </div>
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white/90 dark:bg-slate-900/80 p-4 shadow-xs">
              <span className="text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                English
              </span>
              <p className="mt-1.5 text-sm font-medium text-slate-800 dark:text-slate-200">
                &ldquo;What documents are required for PM-KISAN registration?&rdquo;
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Capabilities Grid */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 py-14">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
          {features.map((feat) => {
            const Icon = feat.icon;
            return (
              <div
                key={feat.title}
                className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-xs hover:shadow-md transition-shadow"
              >
                <div className={`inline-flex p-3 rounded-xl ${feat.color}`}>
                  <Icon className="h-5 w-5" />
                </div>
                <h2 className="mt-4 text-lg font-bold text-slate-900 dark:text-white">
                  {feat.title}
                </h2>
                <p className="mt-2 text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                  {feat.desc}
                </p>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
