import express from 'express';
import { execFile } from 'child_process';
import crypto from 'crypto';
import fs from 'fs';
import path from 'path';
import { promisify } from 'util';
import { fileURLToPath } from 'url';

const execFileAsync = promisify(execFile);
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const DARKOS_ROOT = path.resolve(__dirname, 'darkos');
const PORT = Number(process.env.PORT) || 3000;

interface TreeNode {
  name: string;
  path: string;
  type: 'dir' | 'file';
  size?: number;
  children?: TreeNode[];
}

function safeResolveDarkos(relPath: string): string | null {
  if (typeof relPath !== 'string') return null;
  const normalized = path.posix.normalize('/' + relPath).slice(1);
  const abs = path.resolve(DARKOS_ROOT, normalized);
  if (abs === DARKOS_ROOT || abs.startsWith(DARKOS_ROOT + path.sep)) {
    return abs;
  }
  return null;
}

function buildTree(dirPath: string, relBase = ''): TreeNode[] {
  if (!fs.existsSync(dirPath)) return [];
  const entries = fs.readdirSync(dirPath, { withFileTypes: true });
  const sorted = entries.sort((a, b) => {
    if (a.isDirectory() && !b.isDirectory()) return -1;
    if (!a.isDirectory() && b.isDirectory()) return 1;
    return a.name.localeCompare(b.name);
  });

  const nodes: TreeNode[] = [];
  for (const entry of sorted) {
    if (entry.name === '__pycache__' || entry.name === 'work' || entry.name === 'out') continue;
    const abs = path.join(dirPath, entry.name);
    const rel = relBase ? `${relBase}/${entry.name}` : entry.name;
    if (entry.isDirectory()) {
      nodes.push({
        name: entry.name,
        path: rel,
        type: 'dir',
        children: buildTree(abs, rel),
      });
    } else if (entry.isFile()) {
      const stat = fs.statSync(abs);
      nodes.push({
        name: entry.name,
        path: rel,
        type: 'file',
        size: stat.size,
      });
    }
  }
  return nodes;
}

function countStats(nodes: TreeNode[]): { files: number; dirs: number; bytes: number } {
  let files = 0;
  let dirs = 0;
  let bytes = 0;
  for (const n of nodes) {
    if (n.type === 'dir') {
      dirs += 1;
      const sub = countStats(n.children || []);
      files += sub.files;
      dirs += sub.dirs;
      bytes += sub.bytes;
    } else {
      files += 1;
      bytes += n.size || 0;
    }
  }
  return { files, dirs, bytes };
}

function isBinaryExt(filePath: string): boolean {
  const ext = path.extname(filePath).toLowerCase();
  return ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.ico', '.iso', '.gz', '.xz', '.deb'].includes(ext);
}

function parseManifest(): { category: string; name: string; optional: boolean }[] {
  const manifestPath = path.join(DARKOS_ROOT, 'config/packages.manifest');
  if (!fs.existsSync(manifestPath)) return [];
  const raw = fs.readFileSync(manifestPath, 'utf-8');
  const lines = raw.split(/\r?\n/);
  let currentCategory = 'General';
  let inOptionalSection = false;
  const items: { category: string; name: string; optional: boolean }[] = [];

  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    if (trimmed.startsWith('# ---') && trimmed.endsWith('---')) {
      currentCategory = trimmed.replace(/^#\s*---\s*/, '').replace(/\s*---$/, '').trim();
      inOptionalSection = currentCategory.toLowerCase().includes('optional');
      continue;
    }
    if (trimmed.startsWith('#')) {
      if (inOptionalSection) {
        const pkg = trimmed.replace(/^#\s*/, '').trim();
        if (/^[a-z0-9][a-z0-9+.-]*$/.test(pkg)) {
          items.push({ category: 'Optional (via DARKOS STORE)', name: pkg, optional: true });
        }
      }
      continue;
    }
    const pkg = trimmed.split(/\s+/)[0];
    if (/^[a-z0-9][a-z0-9+.-]*$/.test(pkg)) {
      items.push({ category: currentCategory, name: pkg, optional: false });
    }
  }
  return items;
}

async function createSourceArchiveBuffer(): Promise<{ buffer: Buffer; sha256: string; size: number }> {
  const tmpArchive = path.join('/tmp', `darkos-x86-source-${Date.now()}.tar.gz`);
  try {
    await execFileAsync('tar', [
      '-czf',
      tmpArchive,
      '-C',
      path.resolve(__dirname),
      '--exclude=darkos/work',
      '--exclude=darkos/out',
      '--exclude=__pycache__',
      'darkos',
    ]);
    const buffer = fs.readFileSync(tmpArchive);
    const sha256 = crypto.createHash('sha256').update(buffer).digest('hex');
    return { buffer, sha256, size: buffer.length };
  } finally {
    if (fs.existsSync(tmpArchive)) {
      fs.unlinkSync(tmpArchive);
    }
  }
}

async function startServer() {
  const app = express();
  app.use(express.json());

  app.get('/api/tree', (_req, res) => {
    try {
      const tree = buildTree(DARKOS_ROOT);
      const stats = countStats(tree);
      res.json({ root: 'darkos', stats, tree });
    } catch (err) {
      res.status(500).json({ error: (err as Error).message });
    }
  });

  app.get('/api/file', (req, res) => {
    const relPath = String(req.query.path || '');
    const abs = safeResolveDarkos(relPath);
    if (!abs || !fs.existsSync(abs) || !fs.statSync(abs).isFile()) {
      res.status(404).json({ error: 'File not found in DARKOS repository.' });
      return;
    }
    const stat = fs.statSync(abs);
    if (isBinaryExt(abs)) {
      res.json({
        path: relPath,
        binary: true,
        size: stat.size,
        content: '',
      });
      return;
    }
    const content = fs.readFileSync(abs, 'utf-8');
    res.json({
      path: relPath,
      binary: false,
      size: stat.size,
      lines: content.split(/\r?\n/).length,
      content,
    });
  });

  app.get('/api/file/raw', (req, res) => {
    const relPath = String(req.query.path || '');
    const abs = safeResolveDarkos(relPath);
    if (!abs || !fs.existsSync(abs) || !fs.statSync(abs).isFile()) {
      res.status(404).send('Not found');
      return;
    }
    res.download(abs, path.basename(abs));
  });

  app.get('/api/manifest', (_req, res) => {
    try {
      const packages = parseManifest();
      res.json({
        suite: 'Debian 12 Bookworm (i386)',
        total: packages.length,
        baseCount: packages.filter((p) => !p.optional).length,
        optionalCount: packages.filter((p) => p.optional).length,
        packages,
      });
    } catch (err) {
      res.status(500).json({ error: (err as Error).message });
    }
  });

  app.get('/api/env-check', async (_req, res) => {
    const tools = [
      'bash',
      'python3',
      'tar',
      'sha256sum',
      'gcc',
      'debootstrap',
      'mksquashfs',
      'xorriso',
      'grub-mkrescue',
      'qemu-system-i386',
    ];
    const results: { tool: string; available: boolean; location: string | null }[] = [];
    for (const tool of tools) {
      try {
        const { stdout } = await execFileAsync('which', [tool]);
        results.push({ tool, available: true, location: stdout.trim() || null });
      } catch {
        results.push({ tool, available: false, location: null });
      }
    }
    let uname = 'unknown';
    try {
      const { stdout } = await execFileAsync('uname', ['-srm']);
      uname = stdout.trim();
    } catch {
      // ignore
    }
    const isoReady = fs.existsSync(path.join(DARKOS_ROOT, 'out/DARKOS-X86.iso'));
    const canBuildIsoHere = ['debootstrap', 'mksquashfs', 'xorriso'].every(
      (reqTool) => results.find((r) => r.tool === reqTool)?.available,
    );
    res.json({ uname, canBuildIsoHere, isoReady, tools: results });
  });

  app.post('/api/verify', async (_req, res) => {
    const verifyScript = path.join(DARKOS_ROOT, 'scripts/verify-repo.sh');
    try {
      const { stdout, stderr } = await execFileAsync('bash', [verifyScript], { timeout: 30000 });
      res.json({ ok: true, exitCode: 0, output: `${stdout}${stderr}`.trim() });
    } catch (err) {
      const e = err as { code?: number; stdout?: string; stderr?: string; message?: string };
      res.json({
        ok: false,
        exitCode: e.code ?? 1,
        output: `${e.stdout || ''}${e.stderr || e.message || ''}`.trim(),
      });
    }
  });

  app.get('/api/download/checksum', async (_req, res) => {
    try {
      const { sha256, size } = await createSourceArchiveBuffer();
      res.json({ filename: 'darkos-x86-source.tar.gz', sha256, size });
    } catch (err) {
      res.status(500).json({ error: (err as Error).message });
    }
  });

  app.get('/api/download/source', async (_req, res) => {
    try {
      const { buffer, sha256 } = await createSourceArchiveBuffer();
      res.setHeader('Content-Type', 'application/gzip');
      res.setHeader('Content-Disposition', 'attachment; filename="darkos-x86-source.tar.gz"');
      res.setHeader('X-SHA256-Checksum', sha256);
      res.send(buffer);
    } catch (err) {
      res.status(500).json({ error: (err as Error).message });
    }
  });

  if (process.env.NODE_ENV !== 'production') {
    const { createServer: createViteServer } = await import('vite');
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: 'spa',
    });
    app.use(vite.middlewares);
  } else {
    const distDir = path.resolve(__dirname, 'dist');
    app.use(express.static(distDir));
    app.get('*', (_req, res) => {
      res.sendFile(path.join(distDir, 'index.html'));
    });
  }

  app.listen(PORT, '0.0.0.0', () => {
    console.log(`DARKOS X86 Source Repository Portal listening on http://localhost:${PORT}`);
  });
}

startServer().catch((err) => {
  console.error('Failed to start server:', err);
  process.exit(1);
});
