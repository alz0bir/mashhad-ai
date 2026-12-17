import { NextRequest, NextResponse } from "next/server";

const API_RAW = process.env.API_INTERNAL_URL || process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
const API = API_RAW.startsWith("http://") || API_RAW.startsWith("https://") ? API_RAW : `http://${API_RAW}`;
const COOKIE = "mashhad_session";

export async function PATCH(request: NextRequest, context: { params: { workspaceId: string; orderId: string } }) {
  const token = request.cookies.get(COOKIE)?.value;
  if (!token) return NextResponse.json({ detail: "غير مسجل الدخول" }, { status: 401 });
  try {
    const body = await request.json();
    const response = await fetch(
      `${API}/workspaces/${encodeURIComponent(context.params.workspaceId)}/production-orders/${encodeURIComponent(context.params.orderId)}`,
      { method: "PATCH", headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }, body: JSON.stringify(body), cache: "no-store" }
    );
    return NextResponse.json(await response.json(), { status: response.status });
  } catch {
    return NextResponse.json({ detail: "تعذر الاتصال بالخادم" }, { status: 502 });
  }
}
