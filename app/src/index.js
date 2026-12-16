const http = require('http');
const os = require('os');

const PORT = process.env.PORT || 3000;
const APP_NAME = process.env.APP_NAME || 'sre-lab-app';
const APP_VERSION = process.env.APP_VERSION || '1.0.0';

let isReady = true;
let requestCount = 0;
let errorCount = 0;

function json(res, status, body) {
  const payload = JSON.stringify(body);
  res.writeHead(status, {
    'Content-Type': 'application/json',
    'Content-Length': Buffer.byteLength(payload),
  });
  res.end(payload);
}

const server = http.createServer((req, res) => {
  const start = process.hrtime.bigint();
  requestCount += 1;

  try {
    if (req.method === 'GET' && req.url === '/') {
      return json(res, 200, {
        service: APP_NAME,
        version: APP_VERSION,
        message: 'Hello from SRE Lab!',
        hostname: os.hostname(),
        time: new Date().toISOString(),
      });
    }

    if (req.method === 'GET' && req.url === '/health') {
      // Liveness: processo está vivo
      return json(res, 200, { status: 'ok' });
    }

    if (req.method === 'GET' && req.url === '/ready') {
      // Readiness: pronto para receber tráfego
      if (!isReady) return json(res, 503, { status: 'not_ready' });
      return json(res, 200, { status: 'ready' });
    }

    if (req.method === 'GET' && req.url === '/metrics') {
      // Métricas simples no formato Prometheus (exemplo didático)
      const body = [
        '# HELP app_requests_total Total HTTP requests',
        '# TYPE app_requests_total counter',
        `app_requests_total ${requestCount}`,
        '# HELP app_errors_total Total HTTP 5xx errors',
        '# TYPE app_errors_total counter',
        `app_errors_total ${errorCount}`,
        '# HELP app_ready Readiness state (1 ready, 0 not ready)',
        '# TYPE app_ready gauge',
        `app_ready ${isReady ? 1 : 0}`,
      ].join('\n') + '\n';
      res.writeHead(200, { 'Content-Type': 'text/plain; version=0.0.4' });
      return res.end(body);
    }

    // Endpoint para simular falha (útil em exercícios de troubleshooting)
    if (req.method === 'GET' && req.url === '/simulate/error') {
      errorCount += 1;
      return json(res, 500, { error: 'simulated_internal_error' });
    }

    // Endpoint para simular app "não pronta"
    if (req.method === 'POST' && req.url === '/simulate/not-ready') {
      isReady = false;
      return json(res, 200, { status: 'not_ready' });
    }

    if (req.method === 'POST' && req.url === '/simulate/ready') {
      isReady = true;
      return json(res, 200, { status: 'ready' });
    }

    return json(res, 404, { error: 'not_found' });
  } catch (err) {
    errorCount += 1;
    return json(res, 500, { error: 'internal_error', detail: err.message });
  } finally {
    const durationMs = Number(process.hrtime.bigint() - start) / 1e6;
    // Log estruturado simples (bom para observabilidade)
    console.log(JSON.stringify({
      level: 'info',
      msg: 'request',
      method: req.method,
      path: req.url,
      duration_ms: Number(durationMs.toFixed(2)),
      hostname: os.hostname(),
    }));
  }
});

// Graceful shutdown (importante para Kubernetes / deploy sem queda)
function shutdown(signal) {
  console.log(JSON.stringify({ level: 'info', msg: 'shutdown_start', signal }));
  isReady = false;
  server.close(() => {
    console.log(JSON.stringify({ level: 'info', msg: 'shutdown_complete' }));
    process.exit(0);
  });
  // fallback
  setTimeout(() => process.exit(1), 10000).unref();
}

process.on('SIGTERM', () => shutdown('SIGTERM'));
process.on('SIGINT', () => shutdown('SIGINT'));

server.listen(PORT, () => {
  console.log(JSON.stringify({
    level: 'info',
    msg: 'server_started',
    port: PORT,
    service: APP_NAME,
    version: APP_VERSION,
  }));
});
