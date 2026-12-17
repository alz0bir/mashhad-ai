import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "مَشهد | استوديو الإبداع بالذكاء الاصطناعي",
  description: "حوّل فكرتك إلى تجربة إبداعية متكاملة."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="ar" dir="rtl"><body>{children}</body></html>;
}
