// MuDex AI+ proxy: يحفظ كل مفاتيح المزودين كـ Secrets، والمتصفح ما يشوفهاش أبدًا
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};
const MAX_TOKENS = 4096;

const openaiRoutes = () => [
  { method: "GET", path: /^\/models$/ },
  { method: "POST", path: /^\/chat\/completions$/, openai: true },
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
    // موديلات مجانية بس
    modelOk: (m) => /:free$/.test(m),
  },
  cerebras: {
    base: "https://api.cerebras.ai/v1",
    auth: (env) => ({ Authorization: `Bearer ${env.CEREBRAS_API_KEY}` }),
    routes: openaiRoutes(),
    modelOk: () => true,
  },
  mistral: {
    base: "https://api.mistral.ai/v1",
    auth: (env) => ({ Authorization: `Bearer ${env.MISTRAL_API_KEY}` }),
    routes: openaiRoutes(),
    modelOk: () => true,
  },
  sambanova: {
    base: "https://api.sambanova.ai/v1",
    auth: (env) => ({ Authorization: `Bearer ${env.SAMBANOVA_API_KEY}` }),
    routes: openaiRoutes(),
    modelOk: () => true,
  },
  huggingface: {
    base: "https://router.huggingface.co/v1",
    auth: (env) => ({ Authorization: `Bearer ${env.HF_TOKEN}` }),
    routes: openaiRoutes(),
    modelOk: () => true,
  },
};

const text = (msg, status) => new Response(msg, { status, headers: CORS });

export default {
  async fetch(request, env) {
    if (request.method === "OPTIONS") {
      return new Response(null, { headers: CORS });
    }

    const url = new URL(request.url);
    const parts = url.pathname.split("/").filter(Boolean);
    const name = parts.shift();
    const p = PROVIDERS[name];
    if (!p) return text("Unknown provider", 404);

    const rel = "/" + parts.join("/");
    const route = p.routes.find((r) => r.method === request.method && r.path.test(rel));
    if (!route) return text("Route not allowed", 405);

    const auth = p.auth(env);
    if (Object.values(auth).some((v) => !v)) {
      return text("Provider key not configured", 503);
    }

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

    const upstream = await fetch(p.base + rel + url.search, {
      method: request.method,
      headers: { "Content-Type": "application/json", ...auth },
      body: payload ? JSON.stringify(payload) : undefined,
    });

    return new Response(upstream.body, {
      status: upstream.status,
      headers: {
        ...CORS,
        "Content-Type": upstream.headers.get("Content-Type") || "application/json",
      },
    });
  },
};
