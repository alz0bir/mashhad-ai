"use client";

import { FormEvent, useState } from "react";

export default function AuthPage() {
  const [mode, setMode] = useState<"login" | "register">("register");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [workspaceName, setWorkspaceName] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const response = await fetch(`/api/auth/${mode}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, ...(mode === "register" ? { full_name: fullName, workspace_name: workspaceName || undefined } : {}) })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "تعذر إتمام العملية");
      window.location.assign("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "حدث خطأ غير متوقع");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-shell">
      <a className="brand" href="/">مَشهد<span>.</span></a>
      <section className="auth-card">
        <p className="eyebrow">مساحة إبداعك تبدأ هنا</p>
        <h1>{mode === "register" ? "أنشئ حسابك" : "مرحباً بعودتك"}</h1>
        <p className="auth-subtitle">ادخل إلى مساحة مشاريعك الإبداعية.</p>
        <form onSubmit={submit} className="auth-form">
          {mode === "register" && <label>الاسم الكامل<input required minLength={2} maxLength={120} value={fullName} onChange={e => setFullName(e.target.value)} autoComplete="name" /></label>}
          <label>البريد الإلكتروني<input required type="email" value={email} onChange={e => setEmail(e.target.value)} autoComplete="email" /></label>
          <label>كلمة المرور<input required minLength={mode === "register" ? 10 : 1} type="password" value={password} onChange={e => setPassword(e.target.value)} autoComplete={mode === "register" ? "new-password" : "current-password"} /></label>
          {mode === "register" && <label>اسم مساحة العمل (اختياري)<input maxLength={120} value={workspaceName} onChange={e => setWorkspaceName(e.target.value)} placeholder="مثلاً: أعمالي الإبداعية" /></label>}
          {error && <p className="form-error" role="alert">{error}</p>}
          <button className="primary auth-submit" disabled={busy}>{busy ? "جارٍ التنفيذ..." : mode === "register" ? "إنشاء الحساب" : "تسجيل الدخول"}</button>
        </form>
        <button className="text-button" onClick={() => { setMode(mode === "register" ? "login" : "register"); setError(""); }}>
          {mode === "register" ? "لديك حساب؟ سجل الدخول" : "ليس لديك حساب؟ أنشئ حساباً"}
        </button>
      </section>
      <p className="auth-foot">مَشهد — مساحة آمنة لمشاريعك الإبداعية</p>
    </main>
  );
}
