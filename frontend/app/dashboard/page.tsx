"use client";

import { FormEvent, useEffect, useState } from "react";

type Workspace = { id: string; name: string; role: string };
type Project = { id: string; title: string; brief: string; status: string; created_at: string };
type Order = { id: string; service_type: "ready" | "custom"; service_name: string; brief: string; status: string; created_at: string };
const STATUS_LABELS: Record<string, string> = {
  draft: "مسودة", planning: "تخطيط", production: "قيد الإنتاج", review: "مراجعة", completed: "مكتمل", archived: "مؤرشف"
};
const ORDER_LABELS: Record<string, string> = {
  awaiting_review: "بانتظار المراجعة", approved: "تمت الموافقة", queued: "في قائمة التنفيذ",
  in_production: "قيد الإنتاج", quality_check: "فحص الجودة", ready: "جاهز للتسليم",
  delivered: "تم التسليم", rejected: "مرفوض", cancelled: "ملغي"
};
const ORDER_NEXT: Record<string, string[]> = {
  awaiting_review: ["approved", "rejected", "cancelled"], approved: ["queued", "cancelled"],
  queued: ["in_production", "cancelled"], in_production: ["quality_check", "cancelled"],
  quality_check: ["in_production", "ready"], ready: ["delivered"]
};

export default function DashboardPage() {
  const [user, setUser] = useState<{ full_name: string; email: string } | null>(null);
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [workspaceId, setWorkspaceId] = useState("");
  const [projects, setProjects] = useState<Project[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [title, setTitle] = useState("");
  const [brief, setBrief] = useState("");
  const [serviceName, setServiceName] = useState("فيديو إعلاني قصير");
  const [serviceType, setServiceType] = useState<"ready" | "custom">("custom");
  const [orderBrief, setOrderBrief] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [actionId, setActionId] = useState("");

  async function loadProjects(id: string) {
    const response = await fetch(`/api/workspaces/${encodeURIComponent(id)}/projects`, { cache: "no-store" });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "تعذر تحميل المشاريع");
    setProjects(data);
  }
  async function loadOrders(id: string) {
    const response = await fetch(`/api/workspaces/${encodeURIComponent(id)}/production-orders`, { cache: "no-store" });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "تعذر تحميل طلبات الإنتاج");
    setOrders(data);
  }
  async function loadWorkspaceData(id: string) {
    await Promise.all([loadProjects(id), loadOrders(id)]);
  }

  useEffect(() => {
    let active = true;
    async function init() {
      try {
        const [meResponse, workspacesResponse] = await Promise.all([
          fetch("/api/auth/me", { cache: "no-store" }),
          fetch("/api/auth/workspaces", { cache: "no-store" })
        ]);
        if (meResponse.status === 401 || workspacesResponse.status === 401) {
          window.location.assign("/auth");
          return;
        }
        if (!meResponse.ok || !workspacesResponse.ok) throw new Error("تعذر التحقق من حسابك");
        const me = await meResponse.json();
        const spaces = await workspacesResponse.json();
        if (!active) return;
        setUser(me);
        setWorkspaces(spaces);
        if (spaces.length) {
          setWorkspaceId(spaces[0].id);
          await loadWorkspaceData(spaces[0].id);
        }
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : "تعذر تحميل لوحة التحكم");
      }
    }
    init();
    return () => { active = false; };
  }, []);

  async function createProject(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!workspaceId) return;
    setBusy(true); setError("");
    try {
      const response = await fetch(`/api/workspaces/${encodeURIComponent(workspaceId)}/projects`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ title, brief })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "تعذر إنشاء المشروع");
      setProjects(current => [data, ...current]); setTitle(""); setBrief("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "حدث خطأ");
    } finally { setBusy(false); }
  }

  async function createOrder(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!workspaceId) return;
    setBusy(true); setError("");
    try {
      const response = await fetch(`/api/workspaces/${encodeURIComponent(workspaceId)}/production-orders`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ service_type: serviceType, service_name: serviceName, brief: orderBrief })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "تعذر إرسال الطلب");
      setOrders(current => [data, ...current]); setOrderBrief("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "حدث خطأ");
    } finally { setBusy(false); }
  }

  async function updateProjectStatus(project: Project, status: string) {
    setActionId(project.id); setError("");
    try {
      const response = await fetch(`/api/workspaces/${encodeURIComponent(workspaceId)}/projects/${encodeURIComponent(project.id)}`, {
        method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "تعذر تحديث حالة المشروع");
      setProjects(current => current.map(item => item.id === project.id ? data : item));
    } catch (err) { setError(err instanceof Error ? err.message : "حدث خطأ"); }
    finally { setActionId(""); }
  }

  async function updateOrderStatus(order: Order, status: string) {
    setActionId(order.id); setError("");
    try {
      const response = await fetch(`/api/workspaces/${encodeURIComponent(workspaceId)}/production-orders/${encodeURIComponent(order.id)}`, {
        method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "تعذر تحديث الطلب");
      setOrders(current => current.map(item => item.id === order.id ? data : item));
    } catch (err) { setError(err instanceof Error ? err.message : "حدث خطأ"); }
    finally { setActionId(""); }
  }

  async function deleteProject(project: Project) {
    if (!window.confirm(`هل تريد حذف مشروع «${project.title}» نهائياً؟`)) return;
    setActionId(project.id); setError("");
    try {
      const response = await fetch(`/api/workspaces/${encodeURIComponent(workspaceId)}/projects/${encodeURIComponent(project.id)}`, { method: "DELETE" });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.detail || "تعذر حذف المشروع");
      }
      setProjects(current => current.filter(item => item.id !== project.id));
    } catch (err) { setError(err instanceof Error ? err.message : "حدث خطأ"); }
    finally { setActionId(""); }
  }

  async function logout() {
    await fetch("/api/auth/logout", { method: "POST" });
    window.location.assign("/auth");
  }

  return (
    <main className="dashboard-shell">
      <header className="dashboard-header">
        <a className="brand" href="/">مَشهد<span>.</span></a>
        <div className="user-tools"><span>{user?.full_name || "..."}</span><button className="text-button" onClick={logout}>تسجيل الخروج</button></div>
      </header>
      <section className="dashboard-intro">
        <p className="eyebrow">مساحة العمل</p><h1>أهلاً {user?.full_name || "بك"}</h1>
        <p className="lead">ابدأ مشروعك الإبداعي، وقدّم طلبات الإنتاج وتابع مراحل تنفيذها من مكان واحد.</p>
      </section>
      {error && <p className="form-error" role="alert">{error}</p>}
      {workspaces.length > 1 && <label className="workspace-picker">مساحة العمل
        <select value={workspaceId} onChange={async e => { const id=e.target.value; setWorkspaceId(id); try { await loadWorkspaceData(id); } catch (err) { setError(err instanceof Error ? err.message : "تعذر تحميل البيانات"); } }} aria-label="مساحة العمل">
          {workspaces.map(w => <option key={w.id} value={w.id}>{w.name}</option>)}
        </select>
      </label>}
      <section className="project-layout">
        <form className="project-form" onSubmit={createProject}>
          <h2>مشروع جديد</h2>
          <label>اسم المشروع<input required minLength={2} maxLength={180} value={title} onChange={e => setTitle(e.target.value)} placeholder="مثلاً: إعلان إطلاق منتج" /></label>
          <label>وصف الفكرة<textarea maxLength={10000} rows={5} value={brief} onChange={e => setBrief(e.target.value)} placeholder="اكتب فكرتك كما تتخيلها..." /></label>
          <button className="primary" disabled={busy || !workspaceId}>{busy ? "جارٍ الحفظ..." : "حفظ المشروع"}</button>
        </form>
        <section className="project-list">
          <div className="list-heading"><h2>مشاريعي</h2><span>{projects.length} مشروع</span></div>
          {projects.length === 0 ? <div className="empty-state"><b>لا توجد مشاريع بعد</b><p>أنشئ مشروعك الأول من النموذج.</p></div> : projects.map(project => (
            <article className="project-card" key={project.id}><div className="project-main">
              <h3>{project.title}</h3><p>{project.brief || "لا يوجد وصف مضاف بعد."}</p>
              <div className="project-controls"><label className="status-control">حالة المشروع
                <select value={project.status} disabled={actionId===project.id} onChange={e=>updateProjectStatus(project,e.target.value)}>
                  {Object.entries(STATUS_LABELS).map(([value,label])=><option key={value} value={value}>{label}</option>)}
                </select></label>
                <button className="danger-button" disabled={actionId===project.id} onClick={()=>deleteProject(project)}>حذف</button>
              </div>
            </div></article>
          ))}
        </section>
      </section>
      <section className="orders-layout">
        <form className="project-form" onSubmit={createOrder}>
          <p className="eyebrow">مصنع الإنتاج</p><h2>طلب إنتاج جديد</h2>
          <label>نوع الخدمة<select value={serviceType} onChange={e=>setServiceType(e.target.value as "ready"|"custom")}>
            <option value="ready">خدمة جاهزة</option><option value="custom">طلب مخصص يحتاج مراجعة</option>
          </select></label>
          <label>اسم الخدمة<input required minLength={2} maxLength={160} value={serviceName} onChange={e=>setServiceName(e.target.value)} /></label>
          <label>اشرح المطلوب<textarea required minLength={5} maxLength={12000} rows={5} value={orderBrief} onChange={e=>setOrderBrief(e.target.value)} placeholder="صف الفكرة والهدف والجمهور وأي تفاصيل مهمة..." /></label>
          <button className="primary" disabled={busy||!workspaceId}>{busy?"جارٍ الإرسال...":"إرسال طلب الإنتاج"}</button>
        </form>
        <section className="project-list">
          <div className="list-heading"><h2>طلبات الإنتاج</h2><span>{orders.length} طلب</span></div>
          {orders.length===0 ? <div className="empty-state"><b>لا توجد طلبات إنتاج</b><p>أرسل طلبك الأول وسيظهر هنا لمتابعة حالته.</p></div> : orders.map(order=>(
            <article className="project-card" key={order.id}><div className="project-main">
              <h3>{order.service_name}</h3><p>{order.brief}</p>
              <div className="project-controls"><span className="project-status">{order.service_type==="custom"?"طلب مخصص":"خدمة جاهزة"} · {ORDER_LABELS[order.status]||order.status}</span>
                {(ORDER_NEXT[order.status]||[]).length>0 && <label className="status-control">تحديث الحالة
                  <select value={order.status} disabled={actionId===order.id} onChange={e=>updateOrderStatus(order,e.target.value)}>
                    <option value={order.status}>{ORDER_LABELS[order.status]}</option>
                    {(ORDER_NEXT[order.status]||[]).map(value=><option key={value} value={value}>{ORDER_LABELS[value]}</option>)}
                  </select></label>}
              </div>
            </div></article>
          ))}
        </section>
      </section>
    </main>
  );
}
