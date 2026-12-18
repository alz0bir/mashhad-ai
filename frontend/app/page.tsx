export const dynamic = "force-dynamic";
export const revalidate = 0;

export default function HomePage() {
  const mainStyle = { minHeight: "100vh", padding: "28px max(20px, calc((100vw - 1120px) / 2))", background: "radial-gradient(ellipse at 78% 8%, #1c2940 0, transparent 42%), #090d16", color: "#f5f7fb", fontFamily: "Arial, Tahoma, sans-serif", direction: "rtl" as const };
  const linkStyle = { display: "inline-flex", alignItems: "center", justifyContent: "center", padding: "14px 25px", borderRadius: 9, background: "#d8ad70", color: "#17130e", fontWeight: 800, textDecoration: "none" };
  const muted = { color: "#a5afc1", lineHeight: 1.9 };
  return (
    <main style={mainStyle}>
      <nav style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid #263144", paddingBottom: 22 }}>
        <a href="/" style={{ color: "#f5f7fb", fontSize: 27, fontWeight: 800, textDecoration: "none" }}>مَشهد<span style={{ color: "#d8ad70" }}>.</span></a>
        <span style={{ ...muted, fontSize: 13 }}>استوديو الإبداع بالذكاء الاصطناعي</span>
      </nav>
      <section style={{ padding: "clamp(65px, 10vw, 105px) 0 75px", maxWidth: 730 }}>
        <p style={{ color: "#d8ad70", fontWeight: 700, letterSpacing: 1 }}>من الفكرة إلى المشهد</p>
        <h1 style={{ fontSize: "clamp(42px, 7vw, 76px)", lineHeight: 1.2, margin: "18px 0" }}>فكرتك تستحق<br /><span style={{ color: "#d8ad70" }}>أن تُرى وتُسمع.</span></h1>
        <p style={{ ...muted, fontSize: 19, maxWidth: 650 }}>مساحة إبداعية عربية تساعدك على تحويل أفكارك إلى محتوى بصري وصوتي، من التصور والسيناريو إلى الإنتاج والتسليم.</p>
        <div style={{ display: "flex", alignItems: "center", gap: 22, flexWrap: "wrap", marginTop: 32 }}>
          <a href="/auth" style={linkStyle}>ابدأ مشروعك</a>
          <span style={{ ...muted, fontSize: 13 }}>نعمل على إطلاق المنصة</span>
        </div>
      </section>
      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 16 }}>
        {[
          ["01", "اكتب فكرتك", "صف ما تتخيله بلغتك، دون الحاجة إلى خبرة في كتابة الأوامر."],
          ["02", "طوّر التصور", "نحوّل الفكرة إلى معالجة إبداعية ومشاهد وخطة إنتاج."],
          ["03", "أنتج وسلّم", "مسار إنتاج هجين يجمع الأتمتة والمراجعة البشرية."]
        ].map(([number, title, description]) => (
          <article key={number} style={{ background: "#111827", border: "1px solid #263144", borderRadius: 14, padding: 24 }}>
            <b style={{ color: "#d8ad70" }}>{number}</b><h2 style={{ fontSize: 19 }}>{title}</h2><p style={muted}>{description}</p>
          </article>
        ))}
      </section>
      <footer style={{ borderTop: "1px solid #263144", marginTop: 55, paddingTop: 20, ...muted, fontSize: 13 }}>مَشهد © {new Date().getFullYear()} — نسخة تأسيسية قيد التطوير</footer>
    </main>
  );
}
