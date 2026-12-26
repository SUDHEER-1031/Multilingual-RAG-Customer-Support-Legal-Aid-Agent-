import type { Metadata } from "next";
import "./globals.css";
import { PreferencesProvider } from "@/lib/theme-context";
import { AuthProvider } from "@/lib/auth-context";
import { AppShell } from "@/components/layout/AppShell";

export const metadata: Metadata = {
  title: "NyayaMitra AI – Multilingual Government Scheme & Legal Aid Assistant",
  description:
    "Ask questions about government schemes and legal rights in Telugu, Hindi, and English with grounded official PDF citations.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body>
        <PreferencesProvider>
          <AuthProvider>
            <AppShell>{children}</AppShell>
          </AuthProvider>
        </PreferencesProvider>
      </body>
    </html>
  );
}
