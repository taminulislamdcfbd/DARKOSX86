import { useState } from 'react';
import {
  BatteryCharging,
  ExternalLink,
  Folder,
  HardDrive,
  Lock,
  Power,
  Settings,
  Shield,
  Store,
  Terminal,
  Trash2,
  Volume2,
  Wifi,
  X,
  Minus,
  Square,
  Globe,
  Monitor,
  Download,
} from 'lucide-react';
import type { Lang } from '../types';

interface UiPreviewPanelProps {
  lang: Lang;
}

type ScreenMode = 'desktop' | 'login' | 'grub';
type WindowId = 'terminal' | 'monitor' | 'installer' | 'security' | 'store';

const GRUB_ENTRIES = [
  'DARKOS X86 — Start Live Session (Normal Boot)',
  'DARKOS X86 — Install DARKOS to HDD/SSD (Graphical Installer)',
  'DARKOS X86 — Live Session (Safe Graphics / nomodeset for Older GPUs)',
  'DARKOS X86 — Copy Live System to RAM (Requires 2 GB+ RAM)',
  'DARKOS X86 — Recovery & Maintenance Shell (Single User)',
  'Hardware Information & System Reboot',
  'Power Off System',
];

const SECURITY_CATEGORIES = [
  '1. Network Diagnostics (ip, route)',
  '2. Network Monitoring (ss, tcpdump)',
  '3. DNS Tools (dig, whois)',
  '4. IP Information (ip neigh)',
  '5. System Auditing (lynis)',
  '6. File Integrity (aide, sha256sum)',
  '7. Log Analysis (journalctl)',
  '8. Password Strength Audit (cracklib)',
  '9. Firewall Management (ufw, gufw)',
  '10. Wi-Fi Diagnostics (iw, rfkill)',
  '11. Privacy Tools (tor, proxychains4)',
  '12. Vulnerability Assessment (nmap self-audit)',
];

const STORE_ROWS = [
  ['Internet', 'chromium', 'Installed'],
  ['Internet', 'firefox-esr', 'Installed'],
  ['Internet', 'netsurf-gtk', 'Installed'],
  ['Office', 'libreoffice-writer', 'Available'],
  ['Multimedia', 'vlc', 'Available'],
  ['Graphics', 'gimp', 'Available'],
  ['Development', 'geany', 'Available'],
  ['Compatibility', 'wine32', 'Optional'],
];

export function UiPreviewPanel({ lang }: UiPreviewPanelProps) {
  const [screen, setScreen] = useState<ScreenMode>('desktop');
  const [menuOpen, setMenuOpen] = useState(true);
  const [activeWin, setActiveWin] = useState<WindowId>('terminal');
  const [openWins, setOpenWins] = useState<WindowId[]>(['terminal', 'monitor']);
  const [grubIdx, setGrubIdx] = useState(0);
  const [installerLang, setInstallerLang] = useState<'bn' | 'en'>('bn');

  const openWindow = (id: WindowId) => {
    if (!openWins.includes(id)) {
      setOpenWins((prev) => [...prev, id]);
    }
    setActiveWin(id);
    setMenuOpen(false);
  };

  const closeWindow = (id: WindowId) => {
    setOpenWins((prev) => {
      const next = prev.filter((w) => w !== id);
      if (activeWin === id && next.length > 0) {
        setActiveWin(next[next.length - 1]);
      }
      return next;
    });
  };

  const winTitle = (id: WindowId) => {
    switch (id) {
      case 'terminal':
        return 'DARKOS Terminal — Bash (i386)';
      case 'monitor':
        return 'DARKOS System Monitor';
      case 'installer':
        return installerLang === 'bn' ? 'DARKOS X86 সিস্টেম ইনস্টলার' : 'DARKOS X86 System Installer';
      case 'security':
        return 'DARKOS Security Center';
      case 'store':
        return 'DARKOS STORE';
    }
  };

  return (
    <div className="space-y-5">
      {/* Header & Honest Disclosure */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h2 className="font-display text-2xl font-semibold text-[#F2F0EB]">
            {lang === 'bn' ? 'DARKOS X86 HTML/CSS ডিজাইন প্রিভিউ' : 'DARKOS X86 HTML/CSS Design Preview'}
          </h2>
          <p className="mt-1 text-xs text-[#A6A29A] leading-relaxed">
            {lang === 'bn'
              ? 'এটি gtk.css, xfce4-panel.xml, lightdm-gtk-greeter.conf ও grub.cfg অনুযায়ী তৈরি ভিজ্যুয়াল ডিজাইন প্রিভিউ (মকআপ) — আসল অপারেটিং সিস্টেম বা টার্মিনাল নয়।'
              : 'Visual design mockup reflecting gtk.css, xfce4-panel.xml, lightdm-gtk-greeter.conf, and grub.cfg — not a live OS or shell.'}
          </p>
        </div>
        <a
          href="/darkos-design-preview.html"
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium rounded-md border border-[#2E2E38] bg-[#16161C] hover:border-[#D4A43A] text-[#F2F0EB] transition-colors whitespace-nowrap shrink-0"
        >
          <ExternalLink className="w-3.5 h-3.5" />
          {lang === 'bn' ? 'আলাদা HTML পেজে খুলুন' : 'Open standalone HTML'}
        </a>
      </div>

      {/* Screen Switcher */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="inline-flex items-center gap-1 p-1 rounded-lg bg-[#14141A] border border-[#24242C]">
          {[
            { id: 'desktop' as ScreenMode, bn: 'ডেস্কটপ (XFCE4)', en: 'Desktop (XFCE4)' },
            { id: 'login' as ScreenMode, bn: 'লগইন স্ক্রিন (LightDM)', en: 'Login (LightDM)' },
            { id: 'grub' as ScreenMode, bn: 'বুট মেনু (GRUB2)', en: 'Boot Menu (GRUB2)' },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setScreen(tab.id)}
              className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
                screen === tab.id
                  ? 'bg-[#261E14] text-[#D4A43A] border border-[#4A3A20]'
                  : 'text-[#A6A29A] hover:text-[#F2F0EB] border border-transparent'
              }`}
            >
              {lang === 'bn' ? tab.bn : tab.en}
            </button>
          ))}
        </div>

        {screen === 'desktop' && (
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="text-[#8E8A82]">
              {lang === 'bn' ? 'উইন্ডো প্রিভিউ:' : 'Preview window:'}
            </span>
            {(['terminal', 'monitor', 'installer', 'security', 'store'] as WindowId[]).map((id) => (
              <button
                key={id}
                type="button"
                onClick={() => openWindow(id)}
                className={`px-2.5 py-1 rounded border transition-colors whitespace-nowrap ${
                  activeWin === id && openWins.includes(id)
                    ? 'border-[#D4A43A] text-[#D4A43A] bg-[#1F1A12]'
                    : 'border-[#2A2A34] text-[#BDB8B0] bg-[#131318] hover:text-[#F2F0EB]'
                }`}
              >
                {id === 'terminal'
                  ? 'Terminal'
                  : id === 'monitor'
                  ? 'Monitor'
                  : id === 'installer'
                  ? 'Installer'
                  : id === 'security'
                  ? 'Security'
                  : 'Store'}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* 16:9 Screen Frame */}
      <div className="w-full rounded-lg overflow-hidden border border-[#2C2C36] bg-[#070709] aspect-[16/10] sm:aspect-[16/9] relative select-none shadow-2xl">
        {/* Background Wallpaper for Desktop & Login */}
        {(screen === 'desktop' || screen === 'login') && (
          <img
            src="/assets/aistudio/file_00000000ef089210860dd08c7c3ca42f_caac3f99.png"
            alt="DARKOS wallpaper"
            referrerPolicy="no-referrer"
            className="absolute inset-0 w-full h-full object-cover"
          />
        )}

        {/* ===== GRUB2 LEGACY BIOS SCREEN ===== */}
        {screen === 'grub' && (
          <div className="absolute inset-0 flex flex-col items-center justify-center p-6 bg-gradient-to-b from-[#09090B] via-[#0D0D11] to-[#050507]">
            <div className="flex items-center gap-3 mb-2">
              <img
                src="/assets/aistudio/file_00000000005c91f487eaebb291c00c10_7ca4b59e.png"
                alt="DARKOS emblem"
                referrerPolicy="no-referrer"
                className="w-10 h-10 rounded object-cover"
              />
              <h3 className="font-display text-2xl sm:text-3xl font-bold tracking-wide text-[#D4A43A]">
                DARKOS X86
              </h3>
            </div>
            <p className="text-xs text-[#A8A29E] mb-6 text-center">
              DarkNet Cyber Force BD · 32-bit Legacy BIOS (i386/i686)
            </p>

            <div className="w-full max-w-2xl border border-[#2A2A33] bg-[#0A0A0D]/90 rounded p-2 space-y-1 font-mono text-xs sm:text-sm">
              {GRUB_ENTRIES.map((entry, idx) => (
                <button
                  key={entry}
                  type="button"
                  onClick={() => setGrubIdx(idx)}
                  className={`w-full text-left px-3 py-2 rounded transition-colors ${
                    grubIdx === idx
                      ? 'bg-[#2C1A18] text-[#D4A43A] font-semibold border border-[#C43030]/70'
                      : 'text-[#E5E2DC] hover:bg-[#17171D] border border-transparent'
                  }`}
                >
                  {entry}
                </button>
              ))}
            </div>

            <p className="mt-6 text-xs text-[#D4A43A]">
              Booting selected entry in 10 seconds...
            </p>
            <p className="mt-1 text-[11px] text-[#8A857C] text-center">
              Use Up/Down arrows (click to preview) to select, Enter to boot, 'e' to edit kernel parameters
            </p>
          </div>
        )}

        {/* ===== LIGHTDM LOGIN SCREEN ===== */}
        {screen === 'login' && (
          <div className="absolute inset-0 flex flex-col justify-between bg-black/35">
            <div className="h-8 px-4 bg-[#0A0A0D]/90 border-b border-[#2A2A33] flex items-center justify-between text-xs text-[#E5E2DC]">
              <span className="font-mono text-[#D4A43A]">darkos-nx7300</span>
              <span className="font-mono tabular-nums">14:25 · 28 Dec 2026</span>
              <div className="flex items-center gap-2.5 text-[#A8A29E]">
                <Monitor className="w-3.5 h-3.5" />
                <Power className="w-3.5 h-3.5 text-[#C43030]" />
              </div>
            </div>

            <div className="flex-1 flex items-center justify-center p-4">
              <div className="w-full max-w-xs bg-[#0E0E12]/95 border border-[#2A2A33] rounded-lg p-6 text-center">
                <img
                  src="/assets/aistudio/file_00000000005c91f487eaebb291c00c10_7ca4b59e.png"
                  alt="DARKOS user avatar"
                  referrerPolicy="no-referrer"
                  className="w-16 h-16 rounded-full object-cover mx-auto border border-[#D4A43A]/60"
                />
                <p className="mt-3 font-display text-base font-semibold text-[#F2F0EB]">darkos</p>
                <p className="text-[11px] text-[#A8A29E]">XFCE Session · 32-bit i686</p>

                <div className="mt-4 space-y-2.5 text-left">
                  <div className="flex items-center gap-2 px-3 py-2 rounded bg-[#14141A] border border-[#2A2A33] text-xs text-[#A8A29E]">
                    <Lock className="w-3.5 h-3.5 text-[#D4A43A]" />
                    <span>••••••••</span>
                  </div>
                  <button
                    type="button"
                    onClick={() => setScreen('desktop')}
                    className="w-full py-2 text-xs font-semibold rounded bg-[#C43030] hover:bg-[#AA2727] text-white border border-[#D4A43A]/60 transition-colors"
                  >
                    {lang === 'bn' ? 'ডেস্কটপ প্রিভিউ দেখুন' : 'Preview Desktop'}
                  </button>
                </div>
              </div>
            </div>
            <div className="h-6" />
          </div>
        )}

        {/* ===== XFCE4 DESKTOP SCREEN ===== */}
        {screen === 'desktop' && (
          <div className="absolute inset-0 flex flex-col">
            {/* Desktop Area */}
            <div className="flex-1 relative overflow-hidden p-3 sm:p-4">
              {/* Desktop Icons */}
              <div className="flex flex-col gap-3 w-20 text-[11px] text-[#F2F0EB] drop-shadow">
                <button
                  type="button"
                  onClick={() => openWindow('store')}
                  className="flex flex-col items-center gap-1 p-1.5 rounded hover:bg-white/10"
                >
                  <Folder className="w-7 h-7 text-[#D4A43A]" />
                  <span className="text-center leading-tight">Home</span>
                </button>
                <button
                  type="button"
                  onClick={() => openWindow('monitor')}
                  className="flex flex-col items-center gap-1 p-1.5 rounded hover:bg-white/10"
                >
                  <HardDrive className="w-7 h-7 text-[#E5E2DC]" />
                  <span className="text-center leading-tight">Filesystem</span>
                </button>
                <button
                  type="button"
                  onClick={() => openWindow('installer')}
                  className="flex flex-col items-center gap-1 p-1.5 rounded hover:bg-white/10"
                >
                  <Download className="w-7 h-7 text-[#C43030]" />
                  <span className="text-center leading-tight">Install DARKOS</span>
                </button>
                <div className="flex flex-col items-center gap-1 p-1.5 opacity-85">
                  <Trash2 className="w-6 h-6 text-[#A8A29E]" />
                  <span className="text-center leading-tight">Trash</span>
                </div>
              </div>

              {/* System Monitor Preview Window */}
              {openWins.includes('monitor') && (
                <div
                  onClick={() => setActiveWin('monitor')}
                  className={`absolute top-5 right-5 w-[44%] min-w-[240px] max-w-[380px] rounded border border-[#2A2A33] bg-[#0F0F14]/95 overflow-hidden shadow-xl ${
                    activeWin === 'monitor' ? 'z-20 ring-1 ring-[#D4A43A]/40' : 'z-10 opacity-95'
                  }`}
                >
                  <div className="h-7 px-2.5 bg-[#15151C] border-b border-[#2A2A33] flex items-center justify-between text-[11px]">
                    <span className="text-[#F2F0EB] font-medium truncate">DARKOS System Monitor</span>
                    <div className="flex items-center gap-1.5 text-[#A8A29E]">
                      <Minus className="w-3 h-3" />
                      <Square className="w-2.5 h-2.5" />
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          closeWindow('monitor');
                        }}
                        className="hover:text-[#C43030]"
                      >
                        <X className="w-3 h-3" />
                      </button>
                    </div>
                  </div>
                  <div className="p-3 space-y-2.5 text-[11px] font-mono">
                    <div>
                      <div className="flex justify-between text-[#D8D5CF] mb-1">
                        <span>CPU (i686)</span>
                        <span className="text-[#D4A43A] tabular-nums">12%</span>
                      </div>
                      <div className="h-1.5 bg-[#1C1C24] rounded overflow-hidden">
                        <div className="h-full w-[12%] bg-[#D4A43A]" />
                      </div>
                    </div>
                    <div>
                      <div className="flex justify-between text-[#D8D5CF] mb-1">
                        <span>RAM (Target 3 GB)</span>
                        <span className="text-[#D4A43A] tabular-nums">~300 / 3072 MB</span>
                      </div>
                      <div className="h-1.5 bg-[#1C1C24] rounded overflow-hidden">
                        <div className="h-full w-[11%] bg-[#D4A43A]" />
                      </div>
                    </div>
                    <div>
                      <div className="flex justify-between text-[#D8D5CF] mb-1">
                        <span>ZRAM Swap (LZ4)</span>
                        <span className="text-[#A8A29E] tabular-nums">0 / 1536 MB</span>
                      </div>
                      <div className="h-1.5 bg-[#1C1C24] rounded overflow-hidden">
                        <div className="h-full w-[2%] bg-[#C43030]" />
                      </div>
                    </div>
                    <p className="text-[10px] text-[#8E8A82] pt-1">
                      Static layout preview · Real app reads /proc & /sys
                    </p>
                  </div>
                </div>
              )}

              {/* Active Center Preview Window */}
              {openWins.includes('terminal') && (
                <div
                  onClick={() => setActiveWin('terminal')}
                  className={`absolute bottom-5 left-[24%] right-[8%] sm:w-[54%] max-w-[540px] rounded border border-[#2A2A33] bg-[#0A0A0D]/95 overflow-hidden shadow-2xl ${
                    activeWin === 'terminal' ? 'z-30 ring-1 ring-[#D4A43A]/45' : 'z-10'
                  }`}
                >
                  <div className="h-7 px-2.5 bg-[#15151C] border-b border-[#2A2A33] flex items-center justify-between text-[11px]">
                    <span className="text-[#F2F0EB] font-medium truncate">DARKOS Terminal — Bash (i386)</span>
                    <div className="flex items-center gap-1.5 text-[#A8A29E]">
                      <Minus className="w-3 h-3" />
                      <Square className="w-2.5 h-2.5" />
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          closeWindow('terminal');
                        }}
                        className="hover:text-[#C43030]"
                      >
                        <X className="w-3 h-3" />
                      </button>
                    </div>
                  </div>
                  <div className="px-2 py-1 bg-[#111116] border-b border-[#22222B] text-[10px] text-[#A8A29E] flex gap-3">
                    <span>File</span>
                    <span>Edit</span>
                    <span>View</span>
                    <span>Terminal</span>
                    <span>Tabs</span>
                  </div>
                  <div className="p-3 font-mono text-[11px] sm:text-xs leading-relaxed text-[#F2F0EB] space-y-1">
                    <div>
                      <span className="text-[#D4A43A]">darkos@nx7300:~$</span> python3 --version
                    </div>
                    <div className="text-[#D8D5CF]">Python 3.11.2</div>
                    <div>
                      <span className="text-[#D4A43A]">darkos@nx7300:~$</span> uname -m
                    </div>
                    <div className="text-[#D8D5CF]">i686</div>
                    <div>
                      <span className="text-[#D4A43A]">darkos@nx7300:~$</span> cat /etc/os-release | head -n 2
                    </div>
                    <div className="text-[#D8D5CF]">PRETTY_NAME="DARKOS X86 1.0 (Obsidian) i386"</div>
                    <div className="text-[#D8D5CF]">NAME="DARKOS"</div>
                    <div className="flex items-center gap-1">
                      <span className="text-[#D4A43A]">darkos@nx7300:~$</span>
                      <span className="inline-block w-2 h-3.5 bg-[#D4A43A]" />
                    </div>
                  </div>
                </div>
              )}

              {/* Installer Window */}
              {openWins.includes('installer') && (
                <div
                  onClick={() => setActiveWin('installer')}
                  className={`absolute top-6 left-[20%] right-[12%] max-w-[520px] rounded border border-[#2A2A33] bg-[#0B0B0E]/97 overflow-hidden shadow-2xl ${
                    activeWin === 'installer' ? 'z-40 ring-1 ring-[#D4A43A]/50' : 'z-10'
                  }`}
                >
                  <div className="h-7 px-2.5 bg-[#15151C] border-b border-[#2A2A33] flex items-center justify-between text-[11px]">
                    <span className="text-[#F2F0EB] font-medium truncate">{winTitle('installer')}</span>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        closeWindow('installer');
                      }}
                      className="text-[#A8A29E] hover:text-[#C43030]"
                    >
                      <X className="w-3 h-3" />
                    </button>
                  </div>
                  <div className="p-4 space-y-3">
                    <div className="flex items-center justify-between gap-2">
                      <p className="text-sm font-semibold text-[#D4A43A]">
                        {installerLang === 'bn' ? 'DARKOS X86-এ স্বাগতম' : 'Welcome to DARKOS X86'}
                      </p>
                      <div className="flex border border-[#2E2E36] rounded overflow-hidden text-[10px]">
                        <button
                          type="button"
                          onClick={() => setInstallerLang('bn')}
                          className={`px-2 py-0.5 ${installerLang === 'bn' ? 'bg-[#D4A43A] text-black font-semibold' : 'text-[#A8A29E]'}`}
                        >
                          বাংলা
                        </button>
                        <button
                          type="button"
                          onClick={() => setInstallerLang('en')}
                          className={`px-2 py-0.5 ${installerLang === 'en' ? 'bg-[#D4A43A] text-black font-semibold' : 'text-[#A8A29E]'}`}
                        >
                          EN
                        </button>
                      </div>
                    </div>
                    <p className="text-xs text-[#D8D5CF] leading-relaxed">
                      {installerLang === 'bn'
                        ? 'এই ইনস্টলারটি আপনার Internal HDD/SSD-তে Legacy BIOS GRUB2 বুটলোডারসহ DARKOS X86 ইনস্টল করবে। আপনার অনুমতি ছাড়া কোনো ডিস্ক ফরম্যাট হবে না।'
                        : 'Installs DARKOS X86 (i386/i686) with GRUB2 Legacy BIOS bootloader. No disk is formatted without explicit confirmation.'}
                    </p>
                    <div className="grid grid-cols-2 gap-2 text-[11px]">
                      <div className="p-2 rounded bg-[#141419] border border-[#2E2E36] text-[#BDB8B0]">
                        {installerLang === 'bn' ? 'কিবোর্ড: US / বাংলা' : 'Keyboard: US / bd'}
                      </div>
                      <div className="p-2 rounded bg-[#141419] border border-[#2E2E36] text-[#BDB8B0]">
                        {installerLang === 'bn' ? 'টাইম জোন: Asia/Dhaka' : 'Timezone: Asia/Dhaka'}
                      </div>
                    </div>
                    <div className="flex justify-end">
                      <span className="px-3 py-1 rounded text-xs font-semibold bg-[#C43030] border border-[#D4A43A] text-white">
                        {installerLang === 'bn' ? 'এগিয়ে যান' : 'Continue'}
                      </span>
                    </div>
                  </div>
                </div>
              )}

              {/* Security Center Window */}
              {openWins.includes('security') && (
                <div
                  onClick={() => setActiveWin('security')}
                  className={`absolute top-6 left-[20%] right-[10%] max-w-[540px] rounded border border-[#2A2A33] bg-[#0B0B0E]/97 overflow-hidden shadow-2xl ${
                    activeWin === 'security' ? 'z-40 ring-1 ring-[#D4A43A]/50' : 'z-10'
                  }`}
                >
                  <div className="h-7 px-2.5 bg-[#15151C] border-b border-[#2A2A33] flex items-center justify-between text-[11px]">
                    <span className="text-[#F2F0EB] font-medium truncate">DARKOS Security Center — Authorized Tools</span>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        closeWindow('security');
                      }}
                      className="text-[#A8A29E] hover:text-[#C43030]"
                    >
                      <X className="w-3 h-3" />
                    </button>
                  </div>
                  <div className="p-3 grid grid-cols-1 sm:grid-cols-2 gap-1.5 text-[11px] max-h-[220px] overflow-y-auto">
                    {SECURITY_CATEGORIES.map((c) => (
                      <div key={c} className="px-2.5 py-1.5 rounded bg-[#14141A] border border-[#23232C] text-[#D8D5CF]">
                        {c}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Store Window */}
              {openWins.includes('store') && (
                <div
                  onClick={() => setActiveWin('store')}
                  className={`absolute top-7 left-[22%] right-[10%] max-w-[520px] rounded border border-[#2A2A33] bg-[#0B0B0E]/97 overflow-hidden shadow-2xl ${
                    activeWin === 'store' ? 'z-40 ring-1 ring-[#D4A43A]/50' : 'z-10'
                  }`}
                >
                  <div className="h-7 px-2.5 bg-[#15151C] border-b border-[#2A2A33] flex items-center justify-between text-[11px]">
                    <span className="text-[#F2F0EB] font-medium truncate">DARKOS STORE — Debian 12 i386</span>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        closeWindow('store');
                      }}
                      className="text-[#A8A29E] hover:text-[#C43030]"
                    >
                      <X className="w-3 h-3" />
                    </button>
                  </div>
                  <div className="p-2.5">
                    <table className="w-full text-[11px] text-left">
                      <thead className="text-[#A8A29E] border-b border-[#23232C]">
                        <tr>
                          <th className="py-1 px-2">Category</th>
                          <th className="py-1 px-2">Package</th>
                          <th className="py-1 px-2 text-right">Status</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[#1C1C24] font-mono">
                        {STORE_ROWS.map(([cat, pkg, st]) => (
                          <tr key={pkg}>
                            <td className="py-1 px-2 font-sans text-[#BDB8B0]">{cat}</td>
                            <td className="py-1 px-2 text-[#F2F0EB]">{pkg}</td>
                            <td className={`py-1 px-2 text-right ${st === 'Installed' ? 'text-[#D4A43A]' : 'text-[#8E8A82]'}`}>
                              {st}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {/* Whisker Start Menu Popup */}
              {menuOpen && (
                <div className="absolute bottom-0 left-0 w-52 bg-[#0F0F14]/97 border-t border-r border-[#2A2A33] rounded-tr-md overflow-hidden z-50 shadow-2xl">
                  <div className="px-3 py-2 border-b border-[#23232C] flex items-center gap-2">
                    <img
                      src="/assets/aistudio/file_00000000005c91f487eaebb291c00c10_7ca4b59e.png"
                      alt="DARKOS"
                      referrerPolicy="no-referrer"
                      className="w-5 h-5 rounded object-cover"
                    />
                    <span className="text-xs font-semibold text-[#D4A43A]">DARKOS X86</span>
                  </div>
                  <div className="py-1 text-xs">
                    {[
                      { label: 'Chromium Browser', icon: Globe, action: () => setMenuOpen(false) },
                      { label: 'Security Center', icon: Shield, action: () => openWindow('security') },
                      { label: 'Terminal (Bash)', icon: Terminal, action: () => openWindow('terminal') },
                      { label: 'DARKOS STORE', icon: Store, action: () => openWindow('store') },
                      { label: 'System Monitor', icon: Monitor, action: () => openWindow('monitor') },
                      { label: 'Install DARKOS', icon: Download, action: () => openWindow('installer') },
                      { label: 'Settings', icon: Settings, action: () => setMenuOpen(false) },
                    ].map(({ label, icon: Icon, action }) => (
                      <button
                        key={label}
                        type="button"
                        onClick={action}
                        className="w-full flex items-center gap-2.5 px-3 py-1.5 text-left text-[#E5E2DC] hover:bg-[#C43030] hover:text-white transition-colors"
                      >
                        <Icon className="w-3.5 h-3.5 text-[#D4A43A]" />
                        <span className="truncate">{label}</span>
                      </button>
                    ))}
                  </div>
                  <div className="px-3 py-1.5 border-t border-[#23232C] flex items-center justify-between text-[#A8A29E]">
                    <button
                      type="button"
                      onClick={() => setScreen('login')}
                      className="text-[11px] hover:text-[#D4A43A] flex items-center gap-1"
                    >
                      <Lock className="w-3 h-3" /> Lock
                    </button>
                    <button
                      type="button"
                      onClick={() => setScreen('grub')}
                      className="text-[11px] hover:text-[#C43030] flex items-center gap-1"
                    >
                      <Power className="w-3 h-3" /> Boot
                    </button>
                  </div>
                </div>
              )}
            </div>

            {/* Bottom Taskbar (xfce4-panel.xml) */}
            <div className="h-9 px-1.5 bg-[#0A0A0D]/96 border-t border-[#2A2A33] flex items-center justify-between gap-2 shrink-0 z-50">
              <div className="flex items-center gap-1.5 min-w-0">
                <button
                  type="button"
                  onClick={() => setMenuOpen((v) => !v)}
                  className={`flex items-center gap-1.5 px-2.5 h-7 rounded text-xs font-semibold transition-colors whitespace-nowrap shrink-0 ${
                    menuOpen
                      ? 'bg-[#241918] text-[#D4A43A] border-b-2 border-[#C43030]'
                      : 'text-[#F2F0EB] hover:bg-[#1F1F26] hover:text-[#D4A43A]'
                  }`}
                >
                  <img
                    src="/assets/aistudio/file_00000000005c91f487eaebb291c00c10_7ca4b59e.png"
                    alt="Start"
                    referrerPolicy="no-referrer"
                    className="w-5 h-5 rounded-full object-cover"
                  />
                  <span>DARKOS</span>
                </button>

                <div className="w-px h-4 bg-[#2A2A33] mx-0.5" />

                <div className="flex items-center gap-1 overflow-x-auto">
                  {openWins.map((id) => (
                    <button
                      key={id}
                      type="button"
                      onClick={() => setActiveWin(id)}
                      className={`px-2.5 h-7 text-[11px] rounded truncate max-w-[140px] transition-colors ${
                        activeWin === id
                          ? 'bg-[#241918] text-[#D4A43A] border-b-2 border-[#C43030]'
                          : 'text-[#D8D5CF] hover:bg-[#1F1F26]'
                      }`}
                    >
                      {winTitle(id).split(' — ')[0]}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex items-center gap-2.5 px-2 text-[#D8D5CF] shrink-0">
                <Wifi className="w-3.5 h-3.5 text-[#D4A43A]" />
                <Volume2 className="w-3.5 h-3.5" />
                <BatteryCharging className="w-3.5 h-3.5" />
                <span className="font-mono text-[11px] tabular-nums">14:25</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
