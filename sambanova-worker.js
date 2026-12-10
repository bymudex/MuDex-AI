// Cloudflare Worker: يمرر طلبات SambaNova ويضيف CORS. المفتاح بيجي من الموقع ومش بيتخزن.
export default {
  async fetch(request) {
    const cors = {
      'access-control-allow-origin': '*', // الأفضل تكتب دومين موقعك مكان *
      'access-control-allow-headers': 'authorization, content-type',
      'access-control-allow-methods': 'GET, POST, OPTIONS',
    };
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    const path = new URL(request.url).pathname;
    if (path !== '/v1/chat/completions' && path !== '/v1/models') return new Response('not found', { status: 404, headers: cors });
    const res = await fetch('https://api.sambanova.ai' + path, {
      method: request.method,
      headers: {
        authorization: request.headers.get('authorization') || '',
        'content-type': 'application/json',
      },
      body: request.method === 'POST' ? request.body : undefined,
    });
    const headers = new Headers(res.headers);
    for (const [k, v] of Object.entries(cors)) headers.set(k, v);
    return new Response(res.body, { status: res.status, headers });
  },
};
