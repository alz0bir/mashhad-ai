export default function HomePage() {
  return (
    <main className="shell">
      <nav className="nav">
        <a className="brand" href="/">مَشهد<span>.</span></a>
        <span className="nav-note">استوديو الإبداع بالذكاء الاصطناعي</span>
      </nav>
      <section className="hero">
        <p className="eyebrow">من الفكرة إلى المشهد</p>
        <h1>فكرتك تستحق<br /><span>أن تُرى وتُسمع.</span></h1>
        <p className="lead">مساحة إبداعية عربية تساعدك على تحويل أفكارك إلى محتوى بصري وصوتي، من التصور والسيناريو إلى الإنتاج والتسليم.</p>
        <div className="actions"><a className="primary" href="mailto:hello@mashhad.ai">ابدأ مشروعك</a><span className="status">نعمل على إطلاق المنصة</span></div>
      </section>
      <section className="cards" aria-label="مراحل العمل">
        <article><b>01</b><h2>اكتب فكرتك</h2><p>صف ما تتخيله بلغتك، دون الحاجة إلى خبرة في كتابة الأوامر.</p></article>
        <article><b>02</b><h2>طوّر التصور</h2><p>نحوّل الفكرة إلى معالجة إبداعية ومشاهد وخطة إنتاج.</p></article>
        <article><b>03</b><h2>أنتج وسلّم</h2><p>مسار إنتاج هجين يجمع الأتمتة والمراجعة البشرية.</p></article>
      </section>
      <footer>مَشهد © {new Date().getFullYear()} — نسخة تأسيسية قيد التطوير</footer>
    </main>
  );
}
