"use client";

export default function GlobalError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <html lang="ar" dir="rtl">
      <body style={{ margin: 0, minHeight: "100vh", background: "#090d16", color: "#f5f7fb", fontFamily: "Arial, Tahoma, sans-serif" }}>
        <main style={{ minHeight: "100vh", display: "grid", placeItems: "center", padding: 24 }}>
          <section style={{ width: "100%", maxWidth: 520, padding: 28, border: "1px solid #344258", borderRadius: 16, background: "#111827" }}>
            <a href="/" style={{ color: "#d8ad70", fontWeight: 800, textDecoration: "none", fontSize: 24 }}>مَشهد.</a>
            <h1>واجهنا مشكلة في تشغيل الصفحة</h1>
            <p style={{ color: "#a5afc1", lineHeight: 1.8 }}>لم يتم تحميل أحد أجزاء المنصة بشكل صحيح. أعد المحاولة، وإذا استمرت المشكلة سيظهر سجل الخطأ في سجلات الخادم.</p>
            {error.digest && <p style={{ color: "#a5afc1", fontSize: 12 }}>رمز التشخيص: {error.digest}</p>}
            <button onClick={() => reset()} style={{ padding: "12px 20px", border: 0, borderRadius: 8, background: "#d8ad70", color: "#17130e", fontWeight: 800, cursor: "pointer" }}>إعادة المحاولة</button>
          </section>
        </main>
      </body>
    </html>
  );
}
