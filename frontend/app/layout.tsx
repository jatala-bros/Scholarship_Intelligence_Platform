import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "ScholarWise — Scholarship Intelligence Platform", description: "Discover scholarships, understand eligibility, and manage your applications." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return {children}; }