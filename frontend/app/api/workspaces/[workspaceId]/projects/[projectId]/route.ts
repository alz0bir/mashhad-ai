import { NextRequest, NextResponse } from "next/server";

const API_RAW = process.env.API_INTERNAL_URL || process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
const API = API_RAW.startsWith("http://") || API_RAW.startsWith("https://") ? API_RAW : `http://${API_RAW}`;
const COOKIE = "mashhad_session";

type Context = { params: { workspaceId: string; projectId: string } };

async function forward(request: NextRequest, context: Context, method: "PATCH" | "DELETE") {
  const token = request.cookies.get(COOKIE)?.value;
  if (!token) return NextResponse.json({ detail: "غير مسجل الدخول" }, { status: 401 });
  try {
    const response = await fetch(
      `${API}/workspaces/${encodeURIComponent(context.params.workspaceId)}/projects/${encodeURIComponent(context.params.projectId)}`,
      {
        method,
        headers: {
          Authorization: `Bearer ${token}`,
          ...(method === "PATCH" ? { "Content-Type": "application/json" } : {})
        },
        ...(method === "PATCH" ? { body: JSON.stringify(await request.json()) } : {}),
        cache: "no-store"
      }
    );
    if (response.status === 204) return new NextResponse(null, { status: 204 });
    return NextResponse.json(await response.json(), { status: response.status });
  } catch {
    return NextResponse.json({ detail: "تعذر الاتصال بالخادم" }, { status: 502 });
  }
}

export async function PATCH(request: NextRequest, context: Context) {
  return forward(request, context, "PATCH");
}

export async function DELETE(request: NextRequest, context: Context) {
  return forward(request, context, "DELETE");
}
