import type { Metadata, Viewport } from "next";
import { Inter, Space_Grotesk } from "next/font/google";
import { content } from "@/data/content";
import "./globals.css";

const inter = Inter({ variable: "--font-inter", subsets: ["latin"] });
const grotesk = Space_Grotesk({ variable: "--font-grotesk", subsets: ["latin"] });

/** The public address, which Vercel supplies when it builds the site. */
const host = process.env.VERCEL_PROJECT_PRODUCTION_URL;

export const metadata: Metadata = {
  metadataBase: new URL(host ? `https://${host}` : "http://localhost:3000"),
  openGraph: { type: "website", siteName: "Project Odyssey" },
  twitter: { card: "summary_large_image" },
  title: `${content.name} | ${content.title}`,
  description: `The portfolio of ${content.name}, a software engineer working in React Native, presented as a guided space expedition.`,
};

export const viewport: Viewport = { themeColor: "#080F1B", colorScheme: "dark" };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${inter.variable} ${grotesk.variable} antialiased`}>
      <body>{children}</body>
    </html>
  );
}
