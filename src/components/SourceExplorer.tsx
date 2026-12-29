import { useEffect, useState } from 'react';
import { Check, ChevronDown, ChevronRight, Copy, Download, FileCode2, Folder } from 'lucide-react';
import type { FileResponse, Lang, TreeNode, TreeResponse } from '../types';

interface SourceExplorerProps {
  lang: Lang;
  treeData: TreeResponse | null;
  selectedPath: string;
  onSelectPath: (path: string) => void;
}

function formatSize(bytes?: number): string {
  if (bytes === undefined) return '';
  if (bytes < 1024) return `${bytes} B`;
  return `${(bytes / 1024).toFixed(1)} KB`;
}

export function SourceExplorer({ lang, treeData, selectedPath, onSelectPath }: SourceExplorerProps) {
  const [expanded, setExpanded] = useState<Record<string, boolean>>({
    config: true,
    kernel: true,
    boot: true,
    installer: true,
    build: true,
  });
  const [file, setFile] = useState<FileResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!selectedPath) return;
    let cancelled = false;
    setLoading(true);
    setError('');
    fetch(`/api/file?path=${encodeURIComponent(selectedPath)}`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json() as Promise<FileResponse>;
      })
      .then((data) => {
        if (!cancelled) setFile(data);
      })
      .catch((err) => {
        if (!cancelled) setError(err.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    // Auto-expand ancestor directories
    const parts = selectedPath.split('/');
    if (parts.length > 1) {
      setExpanded((prev) => {
        const next = { ...prev };
        let cur = '';
        for (let i = 0; i < parts.length - 1; i++) {
          cur = cur ? `${cur}/${parts[i]}` : parts[i];
          next[cur] = true;
        }
        return next;
      });
    }
    return () => {
      cancelled = true;
    };
  }, [selectedPath]);

  const toggleDir = (dirPath: string) => {
    setExpanded((prev) => ({ ...prev, [dirPath]: !prev[dirPath] }));
  };

  const renderNodes = (nodes: TreeNode[], depth = 0) =>
    nodes.map((node) => {
      if (node.type === 'dir') {
        const isOpen = !!expanded[node.path];
        return (
          <div key={node.path}>
            <button
              type="button"
              onClick={() => toggleDir(node.path)}
              style={{ paddingLeft: `${depth * 14 + 10}px` }}
              className="w-full flex items-center gap-1.5 py-1.5 pr-3 text-xs text-[#D8D5CF] hover:bg-[#191920] transition-colors text-left"
            >
              {isOpen ? (
                <ChevronDown className="w-3.5 h-3.5 text-[#A6A29A] shrink-0" />
              ) : (
                <ChevronRight className="w-3.5 h-3.5 text-[#A6A29A] shrink-0" />
              )}
              <Folder className="w-3.5 h-3.5 text-[#D4A43A] shrink-0" />
              <span className="truncate font-medium">{node.name}</span>
            </button>
            {isOpen && node.children && renderNodes(node.children, depth + 1)}
          </div>
        );
      }
      const active = selectedPath === node.path;
      return (
        <button
          key={node.path}
          type="button"
          onClick={() => onSelectPath(node.path)}
          style={{ paddingLeft: `${depth * 14 + 26}px` }}
          className={`w-full flex items-center justify-between gap-2 py-1.5 pr-3 text-xs transition-colors text-left ${
            active
              ? 'bg-[#261E14] text-[#D4A43A]'
              : 'text-[#BDB8B0] hover:bg-[#191920] hover:text-[#F2F0EB]'
          }`}
        >
          <span className="flex items-center gap-1.5 min-w-0">
            <FileCode2 className="w-3.5 h-3.5 shrink-0 opacity-75" />
            <span className="truncate font-mono">{node.name}</span>
          </span>
          <span className="text-[11px] text-[#7D7972] tabular-nums shrink-0">{formatSize(node.size)}</span>
        </button>
      );
    });

  const handleCopy = async () => {
    if (!file?.content) return;
    await navigator.clipboard.writeText(file.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const lines = file?.content ? file.content.split(/\r?\n/) : [];

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 min-h-[620px]">
      <div className="lg:col-span-4 xl:col-span-3 bg-[#111115] border border-[#24242C] rounded-lg overflow-hidden flex flex-col">
        <div className="px-4 py-3 border-b border-[#24242C] flex items-center justify-between">
          <span className="text-xs font-medium text-[#F2F0EB]">
            {lang === 'bn' ? 'darkos/ ফাইল ট্রি' : 'darkos/ File Tree'}
          </span>
          <span className="text-xs text-[#A6A29A] font-mono tabular-nums">
            {treeData ? `${treeData.stats.files} files` : '—'}
          </span>
        </div>
        <div className="overflow-y-auto flex-1 py-2 max-h-[640px]">
          {treeData ? renderNodes(treeData.tree) : (
            <p className="p-4 text-xs text-[#A6A29A]">Loading repository tree...</p>
          )}
        </div>
      </div>

      <div className="lg:col-span-8 xl:col-span-9 bg-[#111115] border border-[#24242C] rounded-lg overflow-hidden flex flex-col">
        <div className="px-4 py-3 border-b border-[#24242C] flex flex-wrap items-center justify-between gap-3">
          <div className="min-w-0">
            <p className="font-mono text-xs text-[#D4A43A] truncate">darkos/{selectedPath}</p>
            {file && !file.binary && (
              <p className="text-[11px] text-[#A6A29A] mt-0.5 tabular-nums">
                {file.lines} lines · {formatSize(file.size)}
              </p>
            )}
          </div>
          <div className="flex items-center gap-2 shrink-0">
            {!file?.binary && file?.content && (
              <button
                type="button"
                onClick={handleCopy}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-md border border-[#2E2E38] bg-[#18181F] hover:border-[#D4A43A] text-[#F2F0EB] transition-colors whitespace-nowrap"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-[#D4A43A]" /> : <Copy className="w-3.5 h-3.5" />}
                {copied ? (lang === 'bn' ? 'কপি হয়েছে' : 'Copied') : (lang === 'bn' ? 'কপি' : 'Copy')}
              </button>
            )}
            <a
              href={`/api/file/raw?path=${encodeURIComponent(selectedPath)}`}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-md border border-[#2E2E38] bg-[#18181F] hover:border-[#D4A43A] text-[#F2F0EB] transition-colors whitespace-nowrap"
            >
              <Download className="w-3.5 h-3.5" />
              {lang === 'bn' ? 'ডাউনলোড' : 'Download'}
            </a>
          </div>
        </div>

        <div className="flex-1 overflow-auto bg-[#0C0C0F] max-h-[640px]">
          {loading ? (
            <p className="p-5 text-xs text-[#A6A29A]">{lang === 'bn' ? 'ফাইল পড়া হচ্ছে...' : 'Reading file from disk...'}</p>
          ) : error ? (
            <p className="p-5 text-xs text-[#E06C65]">{error}</p>
          ) : file?.binary ? (
            <div className="p-8 text-center">
              <p className="text-sm text-[#D8D5CF] mb-3">
                {lang === 'bn'
                  ? `বাইনারি ইমেজ অ্যাসেট (${formatSize(file.size)})`
                  : `Binary image asset (${formatSize(file.size)})`}
              </p>
              {selectedPath.includes('darkos-start-logo') && (
                <img
                  src="/assets/aistudio/file_00000000005c91f487eaebb291c00c10_7ca4b59e.png"
                  alt="DARKOS Start Menu logo"
                  referrerPolicy="no-referrer"
                  className="mx-auto w-48 h-48 rounded-full object-cover"
                />
              )}
              {selectedPath.includes('darkos-wallpaper') && (
                <img
                  src="/assets/aistudio/file_00000000ef089210860dd08c7c3ca42f_caac3f99.png"
                  alt="DARKOS wallpaper"
                  referrerPolicy="no-referrer"
                  className="mx-auto max-w-xl w-full rounded-lg object-cover border border-[#24242C]"
                />
              )}
            </div>
          ) : (
            <pre className="py-3 text-xs leading-5 font-mono text-[#E5E2DC]">
              {lines.map((line, i) => (
                <div key={i} className="flex px-4 hover:bg-[#14141A]">
                  <span className="w-10 pr-4 text-right select-none text-[#5E5B55] tabular-nums shrink-0">
                    {i + 1}
                  </span>
                  <span className="whitespace-pre">{line || ' '}</span>
                </div>
              ))}
            </pre>
          )}
        </div>
      </div>
    </div>
  );
}
