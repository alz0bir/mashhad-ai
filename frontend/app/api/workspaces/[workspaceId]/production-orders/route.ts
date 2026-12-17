import { NextRequest, NextResponse } from "next/server";

const API_RAW = process.env.API_INTERNAL_URL || process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
const API = API_RAW.startsWith("http://") || API_RAW.startsWith("https://") ? API_RAW : `http://${API_RAW}`;
const COOKIE = "mashhad_session";

async function proxy(request: NextRequest, context: { params: { workspaceId: string } }, method: "GET" | "POST") {
  const token = request.cookies.get(COOKIE)?.value;
  if (!token) return NextResponse.json({ detail: "غير مسجل الدخول" }, { status: 401 });
  try {
    const body = method === "POST" ? await request.json() : undefined;
    const response = await fetch(`${API}/workspaces/${encodeURIComponent(context.params.workspaceId)}/production-orders`, {
      method,
      headers: { Authorization: `Bearer ${token}`, ...(body ? { "Content-Type": "application/json" } : {}) },
      ...(body ? { body: JSON.stringify(body) } : {}),
      cache: "no-store"
    });
    return NextResponse.json(await response.json(), { status: response.status });
  } catch {
    return NextResponse.json({ detail: "تعذر الاتصال بالخادم" }, { status: 502 });
  }
}

export async function GET(request: NextRequest, context: { params: { workspaceId: string } }) {
  return proxy(request, context, "GET");
}
export async function POST(request: NextRequest, context: { params: { workspaceId: string } }) {
  return proxy(request, context, "POST");
}
