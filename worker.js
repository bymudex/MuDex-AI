// MuDex AI+ proxy: Gemini + Groq + OpenRouter فقط.
// المفاتيح محفوظة كـ Secrets (GEMINI_API_KEY / GROQ_API_KEY / OPENROUTER_API_KEY) والمتصفح ما يشوفهاش.
// اختياري: ALLOWED_ORIGINS = "https://موقعك.com,https://تاني.com" لتقييد الاستخدام على موقعك بس.

const MAX_TOKENS = 4096;

const openaiRoutes = () => [
  { method: "GET", path: /^\/models$/ },
  { method: "POST", path: /^\/chat\/completions$/ },
];

const PROVIDERS = {
  gemini: {
    base: "https://generativelanguage.googleapis.com",
    auth: (env) => ({ "x-goog-api-key": env.GEMINI_API_KEY }),
    routes: [
      { method: "GET", path: /^\/v1beta\/models$/ },
      { method: "POST", path: /^\/v1beta\/models\/([^/:?]+):(stream)?[Gg]enerateContent$/, gemini: true },
    ],
    // فلاش بس، عشان التكلفة تفضل صفر
    modelOk: (m) => /^gemini-[\w.-]*flash[\w.-]*$/.test(m),
  },
  groq: {
    base: "https://api.groq.com/openai/v1",
    auth: (env) => ({ Authorization: `Bearer ${env.GROQ_API_KEY}` }),
    routes: openaiRoutes(),
    modelOk: () => true,
  },
  openrouter: {
    base: "https://openrouter.ai/api/v1",
    auth: (env) => ({ Authorization: `Bearer ${env.OPENROUTER_API_KEY}` }),
    routes: openaiRoutes(),
    // موديلات مجانية بس. openrouter/free هو الراوتر المجاني وما بينتهيش بـ :free،
    // وكان بيتعمله رفض 403 غلط فيظهر المزود "مقفول" مع إن المفتاح سليم.
    modelOk: (m) => /:free$/.test(m) || m === "openrouter/free",
  },
};

// هيدرز الحد اللي نمررها للموقع (عشان يعرض المتبقي الحقيقي ويعرف مدة الانتظار)
const PASS_HEADERS = /^(retry-after|x-ratelimit-.*)$/i;

function corsFor(request, env) {
  const origin = request.headers.get("Origin") || "";
  const list = (env.ALLOWED_ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
  let allow = "*";
  if (list.length) allow = list.includes(origin) ? origin : null;
  const h = {
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization, x-goog-api-key",
    "Access-Control-Expose-Headers": "retry-after, x-ratelimit-limit-requests, x-ratelimit-remaining-requests, x-ratelimit-limit-requests-day, x-ratelimit-remaining-requests-day, x-ratelimit-limit-tokens, x-ratelimit-remaining-tokens",
    "Access-Control-Max-Age": "86400",
    Vary: "Origin",
  };
  if (allow) h["Access-Control-Allow-Origin"] = allow;
  return { headers: h, allowed: !!allow };
}

export default {
  async fetch(request, env) {
    const cors = corsFor(request, env);
    const text = (msg, status) => new Response(msg, { status, headers: cors.headers });

    if (!cors.allowed) return text("Origin not allowed", 403);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors.headers });

    const url = new URL(request.url);
    const parts = url.pathname.split("/").filter(Boolean);
    let name = parts[0];
    if (PROVIDERS[name]) parts.shift();
    else if (name === "v1beta") name = "gemini"; // مسار Gemini بدون اسم المزود
    const p = PROVIDERS[name];
    if (!p) return text("Unknown provider", 404);

    const rel = "/" + parts.join("/");
    const route = p.routes.find((r) => r.method === request.method && r.path.test(rel));
    if (!route) return text("Route not allowed", 405);

    const auth = p.auth(env);
    if (Object.values(auth).some((v) => !v)) return text("Provider key not configured", 503);

    let payload = null;
    if (request.method === "POST") {
      try {
        payload = await request.json();
      } catch {
        return text("Bad JSON", 400);
      }

      let model;
      if (route.gemini) {
        model = decodeURIComponent(rel.match(route.path)[1]);
        payload.generationConfig = payload.generationConfig || {};
        payload.generationConfig.maxOutputTokens = Math.min(
          payload.generationConfig.maxOutputTokens || 1024,
          MAX_TOKENS
        );
      } else {
        model = payload.model;
        payload.max_tokens = Math.min(payload.max_tokens || 1024, MAX_TOKENS);
      }
      if (!model || !p.modelOk(model)) return text("Model not allowed", 403);
    }

    let upstream;
    try {
      upstream = await fetch(p.base + rel + url.search, {
        method: request.method,
        headers: { "Content-Type": "application/json", ...auth },
        body: payload ? JSON.stringify(payload) : undefined,
      });
    } catch (e) {
      return text("Upstream unreachable", 502);
    }

    const headers = new Headers(cors.headers);
    headers.set("Content-Type", upstream.headers.get("Content-Type") || "application/json");
    for (const [k, v] of upstream.headers) if (PASS_HEADERS.test(k)) headers.set(k, v);

    return new Response(upstream.body, { status: upstream.status, headers });
  },
};
