import { useState } from 'react';
import { Check, Copy, Download, Play } from 'lucide-react';
import type { EnvCheckResponse, Lang, VerifyResponse } from '../types';

interface BuildVerifyPanelProps {
  lang: Lang;
  envData: EnvCheckResponse | null;
}

const COMMANDS = [
  {
    titleBn: '১. বিল্ড হোস্ট ডিপেন্ডেন্সি ইনস্টল (Debian/Ubuntu)',
    titleEn: '1. Install build host prerequisites (Debian/Ubuntu)',
    cmd: 'sudo apt-get update && sudo apt-get install -y debootstrap squashfs-tools xorriso isolinux syslinux-common grub-pc-bin grub-common mtools qemu-system-x86 python3 curl imagemagick',
  },
  {
    titleBn: '২. সোর্স আর্কাইভ এক্সট্রাক্ট ও ভেরিফাই',
    titleEn: '2. Extract and verify source archive',
    cmd: 'tar -xzf darkos-x86-source.tar.gz && cd darkos && ./scripts/verify-repo.sh && ./scripts/check-deps.sh',
  },
  {
    titleBn: '৩. আসল DARKOS-X86.iso বিল্ড করুন',
    titleEn: '3. Build bootable DARKOS-X86.iso',
    cmd: 'sudo ./scripts/build-iso.sh',
  },
  {
    titleBn: '৪. QEMU Legacy BIOS-এ ৩ GB RAM টেস্ট',
    titleEn: '4. Test Legacy BIOS boot in QEMU (3 GB RAM)',
    cmd: './scripts/test-qemu.sh out/DARKOS-X86.iso',
  },
  {
    titleBn: '৫. নিরাপদ USB পেনড্রাইভ রাইট (/dev/sdX)',
    titleEn: '5. Safely write to USB pendrive (/dev/sdX)',
    cmd: 'sudo ./live/scripts/darkos-usb-flash.sh out/DARKOS-X86.iso /dev/sdX',
  },
];

export function BuildVerifyPanel({ lang, envData }: BuildVerifyPanelProps) {
  const [running, setRunning] = useState(false);
  const [verifyResult, setVerifyResult] = useState<VerifyResponse | null>(null);
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);

  const runVerify = async () => {
    setRunning(true);
    try {
      const res = await fetch('/api/verify', { method: 'POST' });
      const data = (await res.json()) as VerifyResponse;
      setVerifyResult(data);
    } catch (err) {
      setVerifyResult({ ok: false, exitCode: 1, output: String(err) });
    } finally {
      setRunning(false);
    }
  };

  const copyCmd = async (idx: number, cmd: string) => {
    await navigator.clipboard.writeText(cmd);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 1600);
  };

  return (
    <div className="space-y-6">
      <section className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="font-display text-2xl font-semibold text-[#F2F0EB]">
            {lang === 'bn' ? 'বিল্ড পাইপলাইন ও বাস্তব সিনট্যাক্স পরীক্ষা' : 'Build Pipeline & Live Verification'}
          </h2>
          <p className="mt-1 text-xs text-[#A6A29A]">
            {lang === 'bn'
              ? 'সার্ভারের ভেতর আসল verify-repo.sh স্ক্রিপ্ট চালিয়ে সব Bash, Python 3 ও XML ফাইল যাচাই করুন।'
              : 'Execute the real verify-repo.sh validator on the server to check all Bash, Python 3, XML, and manifest rules.'}
          </p>
        </div>
        <div className="flex items-center gap-3 shrink-0">
          <button
            type="button"
            onClick={runVerify}
            disabled={running}
            className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-md bg-[#C43030] hover:bg-[#AA2727] disabled:opacity-60 text-white border border-[#D4A43A]/60 transition-colors whitespace-nowrap"
          >
            <Play className="w-4 h-4" />
            {running
              ? lang === 'bn' ? 'পরীক্ষা চলছে...' : 'Running...'
              : lang === 'bn' ? 'verify-repo.sh চালান' : 'Run verify-repo.sh'}
          </button>
          <a
            href="/api/download/source"
            className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-md bg-[#18181F] hover:bg-[#22222B] text-[#F2F0EB] border border-[#2C2C36] transition-colors whitespace-nowrap"
          >
            <Download className="w-4 h-4" />
            {lang === 'bn' ? 'সোর্স ডাউনলোড' : 'Download Source'}
          </a>
        </div>
      </section>

      {verifyResult && (
        <section className="bg-[#0C0C0F] border border-[#24242C] rounded-lg overflow-hidden">
          <div className="px-4 py-2.5 border-b border-[#24242C] flex items-center justify-between text-xs">
            <span className={verifyResult.ok ? 'text-[#D4A43A] font-medium' : 'text-[#E06C65] font-medium'}>
              {verifyResult.ok
                ? lang === 'bn' ? 'সকল ফাইল যাচাই সফল' : 'Verification passed'
                : lang === 'bn' ? 'যাচাইয়ে ত্রুটি পাওয়া গেছে' : 'Verification failed'}
            </span>
            <span className="font-mono text-[#A6A29A] tabular-nums">exit code {verifyResult.exitCode}</span>
          </div>
          <pre className="p-4 text-xs font-mono leading-5 text-[#D8D5CF] overflow-x-auto max-h-80">
            {verifyResult.output}
          </pre>
        </section>
      )}

      {/* GitHub Actions Cloud ISO Build */}
      <section className="bg-[#111115] border border-[#24242C] rounded-lg p-5">
        <h3 className="text-sm font-semibold text-[#D4A43A]">
          {lang === 'bn'
            ? 'GitHub Actions দিয়ে ফোন বা ব্রাউজার থেকেই ISO বিল্ড'
            : 'Build DARKOS-X86.iso via GitHub Actions'}
        </h3>
        <p className="mt-1.5 text-xs leading-relaxed text-[#BDB8B0]">
          {lang === 'bn'
            ? 'গিটহাবে পুশ করার পর Actions ট্যাবে গিয়ে "Build DARKOS X86 ISO" → "Run workflow" চাপুন। GitHub-এর Ubuntu x86 সার্ভারে আসল DARKOS-X86.iso ও SHA-256 চেকসাম তৈরি হয়ে Artifacts থেকে ডাউনলোডের জন্য প্রস্তুত থাকবে।'
            : 'After pushing to GitHub, open the Actions tab, select "Build DARKOS X86 ISO", and click "Run workflow". The runner produces DARKOS-X86.iso and its SHA-256 checksum under Artifacts.'}
        </p>
        <p className="mt-2 font-mono text-[11px] text-[#8E8A82]">
          .github/workflows/build-darkos-iso.yml · darkos/.github/workflows/build-darkos-iso.yml
        </p>
      </section>

      {/* Real Host Tool Availability Table */}
      <section className="bg-[#111115] border border-[#24242C] rounded-lg overflow-hidden">
        <div className="px-5 py-3.5 border-b border-[#24242C] flex items-center justify-between gap-4">
          <h3 className="text-sm font-semibold text-[#F2F0EB]">
            {lang === 'bn' ? 'বর্তমান কন্টেইনার টুল অডিট' : 'Current Container Tool Audit'}
          </h3>
          <span className="font-mono text-xs text-[#A6A29A]">{envData?.uname || '—'}</span>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-5 divide-x divide-y divide-[#1D1D24]">
          {(envData?.tools || []).map((t) => (
            <div key={t.tool} className="p-3.5">
              <p className="font-mono text-xs text-[#F2F0EB] truncate">{t.tool}</p>
              <p className={`mt-1 text-xs ${t.available ? 'text-[#D4A43A]' : 'text-[#8E8A82]'}`}>
                {t.available
                  ? lang === 'bn' ? 'উপলব্ধ' : 'Present'
                  : lang === 'bn' ? 'নেই' : 'Missing'}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* External Host Build Commands */}
      <section className="space-y-3">
        <h3 className="text-sm font-semibold text-[#F2F0EB]">
          {lang === 'bn' ? 'বাহ্যিক Debian/Ubuntu মেশিনে ISO তৈরির ধাপ' : 'External Debian/Ubuntu ISO Build Steps'}
        </h3>
        {COMMANDS.map((item, idx) => (
          <div key={item.cmd} className="bg-[#111115] border border-[#24242C] rounded-lg p-4">
            <div className="flex items-center justify-between gap-3 mb-2">
              <p className="text-xs font-medium text-[#D8D5CF]">{lang === 'bn' ? item.titleBn : item.titleEn}</p>
              <button
                type="button"
                onClick={() => copyCmd(idx, item.cmd)}
                className="inline-flex items-center gap-1 text-xs text-[#A6A29A] hover:text-[#D4A43A] whitespace-nowrap shrink-0"
              >
                {copiedIdx === idx ? <Check className="w-3.5 h-3.5 text-[#D4A43A]" /> : <Copy className="w-3.5 h-3.5" />}
                {copiedIdx === idx ? (lang === 'bn' ? 'কপি হয়েছে' : 'Copied') : (lang === 'bn' ? 'কপি' : 'Copy')}
              </button>
            </div>
            <pre className="text-xs font-mono text-[#D4A43A] overflow-x-auto bg-[#0C0C0F] px-3 py-2 rounded border border-[#1E1E26]">
              {item.cmd}
            </pre>
          </div>
        ))}
      </section>
    </div>
  );
}
