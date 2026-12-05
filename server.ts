import express from 'express';
import { createProxyMiddleware } from 'http-proxy-middleware';
import { spawn, ChildProcess } from 'child_process';
import http from 'http';

const PORT = 3000;
const DJANGO_PORT = 8008;
const DJANGO_HOST = '127.0.0.1';

let djangoProcess: ChildProcess | null = null;

const pythonBin = process.platform === 'win32' ? 'python' : 'python3';

function startDjango() {
  console.log(`[TRAVELGO] Starting Django application backend on port ${DJANGO_PORT} using ${pythonBin}...`);
  djangoProcess = spawn(pythonBin, ['manage.py', 'runserver', `${DJANGO_HOST}:${DJANGO_PORT}`, '--noreload'], {
    stdio: 'inherit',
    env: { ...process.env, PYTHONUNBUFFERED: '1' }
  });

  djangoProcess.on('error', (err) => {
    console.error(`[TRAVELGO] Failed to spawn Django process with ${pythonBin}:`, err);
    if (pythonBin !== 'python') {
      console.log('[TRAVELGO] Trying fallback binary "python"...');
      djangoProcess = spawn('python', ['manage.py', 'runserver', `${DJANGO_HOST}:${DJANGO_PORT}`, '--noreload'], {
        stdio: 'inherit',
        env: { ...process.env, PYTHONUNBUFFERED: '1' }
      });
      djangoProcess.on('error', (fallbackErr) => {
        console.error('[TRAVELGO] Fallback spawn failed:', fallbackErr);
      });
    }
  });

  djangoProcess.on('exit', (code, signal) => {
    console.log(`[TRAVELGO] Django process exited with code ${code} and signal ${signal}`);
  });
}

function waitForDjango(callback: () => void, retries = 30) {
  const req = http.get(`http://${DJANGO_HOST}:${DJANGO_PORT}/`, (res) => {
    console.log('[TRAVELGO] Django server is ready and responding!');
    callback();
  });

  req.on('error', () => {
    if (retries > 0) {
      setTimeout(() => waitForDjango(callback, retries - 1), 300);
    } else {
      console.log('[TRAVELGO] Timeout waiting for Django, starting proxy anyway...');
      callback();
    }
  });
}

startDjango();

const app = express();

const djangoProxy = createProxyMiddleware({
  target: `http://${DJANGO_HOST}:${DJANGO_PORT}`,
  changeOrigin: true,
  ws: true,
  on: {
    error: (err, req, res: any) => {
      if (!res.headersSent) {
        res.writeHead(502, { 'Content-Type': 'text/html' });
        res.end(`
          <!DOCTYPE html>
          <html>
            <head>
              <title>Starting TRAVELGO...</title>
              <meta http-equiv="refresh" content="2">
              <style>
                body { font-family: sans-serif; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; background: #f8fafc; color: #1e293b; }
                .card { background: white; padding: 32px; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); text-align: center; }
                .spinner { width: 32px; height: 32px; border: 3px solid #e2e8f0; border-top-color: #2563eb; border-radius: 50%; animation: spin 0.8s linear infinite; margin: 0 auto 16px; }
                @keyframes spin { to { transform: rotate(360deg); } }
              </style>
            </head>
            <body>
              <div class="card">
                <div class="spinner"></div>
                <h3 style="margin: 0 0 8px;">TRAVELGO Portal Starting</h3>
                <p style="color: #64748b; margin: 0;">Connecting to Django transport engine, reloading in 2 seconds...</p>
              </div>
            </body>
          </html>
        `);
      }
    }
  }
});

app.use((req, res, next) => {
  if (req.url.includes('__aistudio_internal_control_plane')) {
    return next();
  }
  djangoProxy(req, res, next);
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`[TRAVELGO] Gateway running on http://0.0.0.0:${PORT} forwarding to Django on port ${DJANGO_PORT}`);
});

process.on('SIGINT', () => {
  if (djangoProcess) djangoProcess.kill('SIGINT');
  process.exit(0);
});

process.on('SIGTERM', () => {
  if (djangoProcess) djangoProcess.kill('SIGTERM');
  process.exit(0);
});
