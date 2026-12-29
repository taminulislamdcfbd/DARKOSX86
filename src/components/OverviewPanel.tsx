import { useState } from 'react';
import { Check, Copy, Download, ShieldAlert } from 'lucide-react';
import type { ChecksumResponse, EnvCheckResponse, Lang, NavTab, TreeResponse } from '../types';

interface OverviewPanelProps {
  lang: Lang;
  treeData: TreeResponse | null;
  envData: EnvCheckResponse | null;
  checksum: ChecksumResponse | null;
  onNavigate: (tab: NavTab) => void;
  onOpenFile: (path: string) => void;
}

const STAGES: { num: string; bn: string; en: string; entry: string; stateBn: string; stateEn: string }[] = [
  { num: '01', bn: '৩২-বিট আর্কিটেকচার নির্বাচন', en: '32-bit Architecture Selection', entry: 'config/architecture.conf', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '02', bn: 'কার্নেল কনফিগারেশন (6.1 LTS i686)', en: 'Kernel Configuration (6.1 LTS i686)', entry: 'kernel/darkos-i686.config', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '03', bn: 'GRUB2 Legacy BIOS ও ISOLINUX', en: 'GRUB2 Legacy BIOS & ISOLINUX', entry: 'boot/grub/grub.cfg', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '04', bn: 'বেস লিনাক্স সিস্টেম (Debian 12 i386)', en: 'Base Linux System (Debian 12 i386)', entry: 'base/build-base.sh', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '05', bn: 'লাইভ USB ও SquashFS সিস্টেম', en: 'Live USB & SquashFS Assembly', entry: 'live/build-live.sh', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '06', bn: 'গ্রাফিক্যাল ইনস্টলার (বাংলা/English)', en: 'Graphical GTK3 Installer (bn/en)', entry: 'installer/darkos_installer.py', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '07', bn: 'ডেস্কটপ এনভায়রনমেন্ট (XFCE4)', en: 'Desktop Environment (XFCE4)', entry: 'desktop/configure-desktop.sh', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '08', bn: 'DARKOS STORE ও ঐচ্ছিক Wine', en: 'DARKOS STORE & Optional Wine', entry: 'desktop/apps/darkos-store.py', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '09', bn: 'রিয়েল টার্মিনাল ও ফাইল ম্যানেজার', en: 'Real Terminal & File Manager', entry: 'desktop/apps/darkos-terminal.sh', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '10', bn: 'সাইবার সিকিউরিটি সেন্টার (১২ বিভাগ)', en: 'Cyber Security Center (12 areas)', entry: 'desktop/apps/darkos-security-center.py', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '11', bn: 'HP Compaq nx7300 ড্রাইভার', en: 'HP Compaq nx7300 Drivers', entry: 'drivers/nx7300-hardware.conf', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '12', bn: 'সিস্টেম সেটিংস ও মনিটর', en: 'System Settings & Monitor', entry: 'desktop/apps/darkos-settings.py', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '13', bn: '৩ GB RAM অপ্টিমাইজেশন ও ZRAM', en: '3 GB RAM Optimization & ZRAM', entry: 'optimization/tune-3gb-ram.sh', stateBn: 'সোর্স প্রস্তুত', stateEn: 'Source ready' },
  { num: '14', bn: 'হাইব্রিড ISO বিল্ড পাইপলাইন', en: 'Hybrid ISO Build Pipeline', entry: 'scripts/build-iso.sh', stateBn: 'বাহ্যিক বিল্ড প্রয়োজন', stateEn: 'External host required' },
  { num: '15', bn: 'ভেরিফিকেশন ও QEMU BIOS টেস্ট', en: 'Verification & QEMU BIOS Test', entry: 'scripts/test-qemu.sh', stateBn: 'সিনট্যাক্স পরীক্ষিত', stateEn: 'Syntax checked' },
];

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function OverviewPanel({
  lang,
  treeData,
  envData,
  checksum,
  onNavigate,
  onOpenFile,
}: OverviewPanelProps) {
  const [copiedHash, setCopiedHash] = useState(false);

  const copyChecksum = async () => {
    if (!checksum) return;
    await navigator.clipboard.writeText(`${checksum.sha256}  ${checksum.filename}`);
    setCopiedHash(true);
    setTimeout(() => setCopiedHash(false), 1800);
  };

  return (
    <div className="space-y-8">
      {/* Hero Split */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
        <div className="lg:col-span-7 bg-[#111115] border border-[#24242C] rounded-lg p-7 flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-3 mb-5">
              <img
                src="/assets/aistudio/file_00000000005c91f487eaebb291c00c10_7ca4b59e.png"
                alt="DARKOS emblem"
                referrerPolicy="no-referrer"
                className="w-12 h-12 rounded-full object-cover bg-[#0A0A0C]"
              />
              <div className="text-xs text-[#A6A29A] flex items-center gap-2 flex-wrap">
                <span>DarkNet Cyber Force BD</span>
                <span aria-hidden="true">·</span>
                <span>Debian 12 Bookworm (i386)</span>
                <span aria-hidden="true">·</span>
                <span>Legacy BIOS</span>
              </div>
            </div>

            <h1 className="font-display text-3xl lg:text-[2.25rem] font-semibold tracking-tight leading-tight text-[#F2F0EB] [text-wrap:balance]">
              {lang === 'bn'
                ? 'DARKOS X86 ৩২-বিট লিনাক্স ডিস্ট্রিবিউশন সোর্স রিপোজিটরি'
                : 'DARKOS X86 32-Bit Linux Distribution Source Repository'}
            </h1>
            <p className="mt-4 text-sm leading-relaxed text-[#B6B2AA] max-w-2xl">
              {lang === 'bn'
                ? 'এটি কোনো ওয়েব সিমুলেটর বা ডেমো নয়। HP Compaq nx7300 এবং ৩ GB RAM-এর জন্য নির্মিত বাস্তব Linux Kernel কনফিগ, GRUB2 Legacy BIOS বুটলোডার, দ্বিভাষিক GTK3 ইনস্টলার, XFCE4 ডেস্কটপ, Chromium ব্রাউজার, Broadcom b43 বিল্ট-ইন Wi-Fi ফার্মওয়্যার এবং অ্যানিমেটেড বুট স্ক্রিনসহ সম্পূর্ণ সোর্স কোড এই রিপোজিটরিতে সংরক্ষিত আছে।'
                : 'This is not a web simulator or desktop demo. It distributes the actual Linux kernel configuration, Legacy BIOS GRUB2/ISOLINUX bootloader, bilingual GTK3 installer, XFCE4 desktop, native 32-bit Chromium browser, pre-baked Broadcom b43 Wi-Fi firmware, and animated Plymouth boot splash for HP Compaq nx7300 and 3 GB RAM.'}
            </p>
          </div>

          <div className="mt-6 flex flex-wrap items-center gap-3">
            <a
              href="/api/download/source"
              className="inline-flex items-center gap-2 px-4 py-2.5 text-sm font-medium rounded-md bg-[#C43030] hover:bg-[#AA2727] text-white border border-[#D4A43A]/60 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-4 h-4" />
              {lang === 'bn' ? 'সোর্স আর্কাইভ ডাউনলোড (.tar.gz)' : 'Download Source (.tar.gz)'}
            </a>
            <button
              type="button"
              onClick={() => onNavigate('build')}
              className="inline-flex items-center gap-2 px-4 py-2.5 text-sm font-medium rounded-md bg-[#18181F] hover:bg-[#22222B] text-[#F2F0EB] border border-[#2C2C36] transition-colors whitespace-nowrap shrink-0"
            >
              {lang === 'bn' ? 'বিল্ড ও সিনট্যাক্স পরীক্ষা' : 'Build & Verification'}
            </button>
          </div>
        </div>

        <div className="lg:col-span-5 relative rounded-lg overflow-hidden border border-[#24242C] bg-[#0B0B0E] min-h-[240px]">
          <img
            src="/assets/aistudio/file_00000000ef089210860dd08c7c3ca42f_caac3f99.png"
            alt="DARKOS Captain X DarkRoot desktop wallpaper"
            referrerPolicy="no-referrer"
            className="w-full h-full object-cover"
          />
          <div className="absolute inset-x-0 bottom-0 p-5 bg-gradient-to-t from-black/85 via-black/45 to-transparent">
            <p className="text-xs text-[#D4A43A] font-medium">
              {lang === 'bn' ? 'অফিসিয়াল ব্র্যান্ডিং ওয়ালপেপার' : 'Included Branding Asset'}
            </p>
            <p className="text-xs text-[#D8D5CF] font-mono mt-0.5">
              darkos/branding/assets/darkos-wallpaper.png
            </p>
          </div>
        </div>
      </section>

      {/* Honest Metrics Strip (real data from server disk) */}
      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-[#111115] border border-[#24242C] rounded-lg p-5">
          <p className="text-xs text-[#A6A29A]">{lang === 'bn' ? 'আর্কিটেকচার' : 'Target Architecture'}</p>
          <p className="mt-1.5 text-xl font-semibold font-mono text-[#D4A43A] tabular-nums">i386 / i686</p>
          <p className="mt-1 text-xs text-[#8E8A82]">Legacy BIOS MBR</p>
        </div>
        <div className="bg-[#111115] border border-[#24242C] rounded-lg p-5">
          <p className="text-xs text-[#A6A29A]">{lang === 'bn' ? 'প্রকৃত সোর্স ফাইল' : 'Repository Files'}</p>
          <p className="mt-1.5 text-xl font-semibold font-mono text-[#F2F0EB] tabular-nums">
            {treeData ? treeData.stats.files : '—'}
          </p>
          <p className="mt-1 text-xs text-[#8E8A82] tabular-nums">
            {treeData ? `${treeData.stats.dirs} ${lang === 'bn' ? 'ডিরেক্টরি' : 'directories'} · ${formatBytes(treeData.stats.bytes)}` : 'Loading...'}
          </p>
        </div>
        <div className="bg-[#111115] border border-[#24242C] rounded-lg p-5">
          <p className="text-xs text-[#A6A29A]">{lang === 'bn' ? 'টার্গেট RAM বাজেট' : 'RAM Target'}</p>
          <p className="mt-1.5 text-xl font-semibold font-mono text-[#F2F0EB] tabular-nums">3,072 MB</p>
          <p className="mt-1 text-xs text-[#8E8A82]">ZRAM LZ4 (50%) + earlyoom</p>
        </div>
        <div className="bg-[#111115] border border-[#24242C] rounded-lg p-5">
          <p className="text-xs text-[#A6A29A]">{lang === 'bn' ? 'ISO বিল্ড স্ট্যাটাস' : 'ISO Artifact Status'}</p>
          <p className="mt-1.5 text-xl font-semibold text-[#F2F0EB]">
            {envData?.isoReady
              ? lang === 'bn' ? 'তৈরি' : 'Built'
              : lang === 'bn' ? 'বাহ্যিক বিল্ড' : 'Host Required'}
          </p>
          <p className="mt-1 text-xs text-[#8E8A82]">DARKOS-X86.iso</p>
        </div>
      </section>

      {/* Honest Environment Disclosure */}
      {envData && !envData.canBuildIsoHere && (
        <section className="bg-[#141112] border border-[#442525] rounded-lg p-5 flex items-start gap-3.5">
          <ShieldAlert className="w-5 h-5 text-[#D9534F] shrink-0 mt-0.5" />
          <div className="text-sm leading-relaxed text-[#D8D5CF]">
            <p className="font-medium text-[#F2F0EB]">
              {lang === 'bn'
                ? 'বিল্ড এনভায়রনমেন্ট সম্পর্কে স্পষ্ট তথ্য'
                : 'Build Container Disclosure'}
            </p>
            <p className="mt-1 text-xs text-[#BDB8B0]">
              {lang === 'bn'
                ? `এই কন্টেইনারে (${envData.uname}) debootstrap, mksquashfs, xorriso এবং qemu-system-i386 নেই। তাই কোনো ভুয়া ISO তৈরি বা সফল QEMU বুট দাবি করা হচ্ছে না। সম্পূর্ণ সোর্স আর্কাইভ ডাউনলোড করে যেকোনো Debian/Ubuntu Linux মেশিনে "sudo ./scripts/build-iso.sh" চালালেই আসল bootable DARKOS-X86.iso তৈরি হবে।`
                : `This sandbox (${envData.uname}) does not include debootstrap, mksquashfs, xorriso, or qemu-system-i386. No fabricated ISO or boot test is claimed here. Download the source archive and run "sudo ./scripts/build-iso.sh" on a Debian/Ubuntu Linux host to build a real bootable DARKOS-X86.iso.`}
            </p>
          </div>
        </section>
      )}

      {/* Archive Checksum Row */}
      {checksum && (
        <section className="bg-[#111115] border border-[#24242C] rounded-lg px-5 py-4 flex flex-col md:flex-row md:items-center justify-between gap-3">
          <div className="min-w-0">
            <p className="text-xs text-[#A6A29A]">
              {lang === 'bn' ? 'লাইভ সোর্স আর্কাইভ SHA-256 চেকসাম' : 'Live Source Archive SHA-256 Checksum'}
              <span className="mx-2" aria-hidden="true">·</span>
              <span className="font-mono tabular-nums">{formatBytes(checksum.size)}</span>
            </p>
            <p className="mt-1 font-mono text-xs text-[#D4A43A] truncate">{checksum.sha256}</p>
          </div>
          <button
            type="button"
            onClick={copyChecksum}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-md border border-[#2E2E38] bg-[#18181F] hover:border-[#D4A43A] text-[#F2F0EB] transition-colors whitespace-nowrap shrink-0"
          >
            {copiedHash ? <Check className="w-3.5 h-3.5 text-[#D4A43A]" /> : <Copy className="w-3.5 h-3.5" />}
            {copiedHash ? (lang === 'bn' ? 'কপি হয়েছে' : 'Copied') : (lang === 'bn' ? 'চেকসাম কপি' : 'Copy SHA-256')}
          </button>
        </section>
      )}

      {/* 15 Development Stages Matrix */}
      <section className="bg-[#111115] border border-[#24242C] rounded-lg overflow-hidden">
        <div className="px-5 py-4 border-b border-[#24242C] flex items-center justify-between gap-4">
          <h2 className="font-display text-base font-semibold text-[#F2F0EB]">
            {lang === 'bn' ? '১৫টি ডেভেলপমেন্ট ধাপ ও প্রকৃত এন্ট্রি ফাইল' : '15 Development Stages & Real Entry Files'}
          </h2>
          <button
            type="button"
            onClick={() => onNavigate('source')}
            className="text-xs font-medium text-[#D4A43A] hover:underline whitespace-nowrap shrink-0"
          >
            {lang === 'bn' ? 'সব ফাইল দেখুন' : 'Browse all files'}
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-[#A6A29A] border-b border-[#24242C] bg-[#0E0E12]">
              <tr>
                <th className="py-2.5 px-5 font-medium w-16">#</th>
                <th className="py-2.5 px-4 font-medium">{lang === 'bn' ? 'ধাপ' : 'Stage'}</th>
                <th className="py-2.5 px-4 font-medium">{lang === 'bn' ? 'প্রধান সোর্স ফাইল' : 'Primary Entry File'}</th>
                <th className="py-2.5 px-5 font-medium text-right">{lang === 'bn' ? 'অবস্থা' : 'Status'}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1D1D24]">
              {STAGES.map((st) => (
                <tr key={st.num} className="hover:bg-[#17171D] transition-colors">
                  <td className="py-2.5 px-5 font-mono text-xs text-[#A6A29A] tabular-nums">{st.num}</td>
                  <td className="py-2.5 px-4 text-[#F2F0EB]">{lang === 'bn' ? st.bn : st.en}</td>
                  <td className="py-2.5 px-4">
                    <button
                      type="button"
                      onClick={() => onOpenFile(st.entry)}
                      className="font-mono text-xs text-[#D4A43A] hover:underline text-left"
                    >
                      {st.entry}
                    </button>
                  </td>
                  <td className="py-2.5 px-5 text-right text-xs text-[#BDB8B0] whitespace-nowrap">
                    {lang === 'bn' ? st.stateBn : st.stateEn}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
