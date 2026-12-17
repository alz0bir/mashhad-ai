import { NextRequest, NextResponse } from "next/server";

const API_RAW = process.env.API_INTERNAL_URL || process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
const API = API_RAW.startsWith("http://") || API_RAW.startsWith("https://") ? API_RAW : `http://${API_RAW}`;
const COOKIE = "mashhad_session";

export async function POST(request: NextRequest, context: { params: { action: string } }) {
  const action = context.params.action;
  if (action === "logout") {
    const response = NextResponse.json({ ok: true });
    response.cookies.set(COOKIE, "", { httpOnly: true, secure: process.env.NODE_ENV === "production", sameSite: "lax", path: "/", maxAge: 0 });
    return response;
  }
  if (action !== "register" && action !== "login") return NextResponse.json({ detail: "Not found" }, { status: 404 });

  try {
    const payload = await request.json();
    const upstream = await fetch(`${API}/auth/${action}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      cache: "no-store"
    });
    const data = await upstream.json();
    if (!upstream.ok) return NextResponse.json(data, { status: upstream.status });
    const response = NextResponse.json({ user: data.user, workspaces: data.workspaces });
    response.cookies.set(COOKIE, data.access_token, {
      httpOnly: true,
      secure: process.env.NODE_ENV === "production",
      sameSite: "lax",
      path: "/",
      maxAge: 60 * 30
    });
    return response;
  } catch {
    return NextResponse.json({ detail: "تعذر الاتصال بالخادم. حاول مرة أخرى." }, { status: 502 });
  }
}

export async function GET(request: NextRequest, context: { params: { action: string } }) {
  const token = request.cookies.get(COOKIE)?.value;
  if (!token) return NextResponse.json({ detail: "غير مسجل الدخول" }, { status: 401 });
  const action = context.params.action;
  const endpoint = action === "me" ? "/auth/me" : action === "workspaces" ? "/workspaces" : null;
  if (!endpoint) return NextResponse.json({ detail: "Not found" }, { status: 404 });
  try {
    const upstream = await fetch(`${API}${endpoint}`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store"
    });
    return NextResponse.json(await upstream.json(), { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "تعذر الاتصال بالخادم" }, { status: 502 });
  }
}
