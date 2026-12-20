import type { Metadata } from "next";
import { JetBrains_Mono, Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";

const sans = Plus_Jakarta_Sans({
  subsets: ["latin"],
  variable: "--font-jakarta",
  display: "swap",
});

const mono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Studio Command · 10-Account Reels Dashboard",
  description: "Private analytics, queue calendar, and 1440p review theater for all Instagram Reels accounts.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${sans.variable} ${mono.variable} dark`}>
      <body className="min-h-screen studio-backdrop font-sans text-slate-100 antialiased selection:bg-sky-400/30 selection:text-sky-100">
        {children}
      </body>
    </html>
  );
}
