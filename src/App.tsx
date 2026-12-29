import { useEffect, useState } from 'react';
import {
  Cpu,
  Download,
  FolderGit2,
  Hammer,
  LayoutGrid,
  Monitor,
  Package,
} from 'lucide-react';
import { BuildVerifyPanel } from './components/BuildVerifyPanel';
import { HardwarePanel } from './components/HardwarePanel';
import { ManifestPanel } from './components/ManifestPanel';
import { OverviewPanel } from './components/OverviewPanel';
import { SourceExplorer } from './components/SourceExplorer';
import { UiPreviewPanel } from './components/UiPreviewPanel';
import type {
  ChecksumResponse,
  EnvCheckResponse,
  Lang,
  ManifestResponse,
  NavTab,
  TreeResponse,
} from './types';

export default function App() {
  const [lang, setLang] = useState<Lang>('bn');
  const [activeTab, setActiveTab] = useState<NavTab>('overview');
  const [selectedPath, setSelectedPath] = useState('README.md');

  const [treeData, setTreeData] = useState<TreeResponse | null>(null);
  const [manifest, setManifest] = useState<ManifestResponse | null>(null);
  const [envData, setEnvData] = useState<EnvCheckResponse | null>(null);
  const [checksum, setChecksum] = useState<ChecksumResponse | null>(null);

  useEffect(() => {
    fetch('/api/tree').then((r) => r.json()).then(setTreeData).catch(() => {});
    fetch('/api/manifest').then((r) => r.json()).then(setManifest).catch(() => {});
    fetch('/api/env-check').then((r) => r.json()).then(setEnvData).catch(() => {});
    fetch('/api/download/checksum').then((r) => r.json()).then(setChecksum).catch(() => {});
  }, []);

  const openFile = (relPath: string) => {
    setSelectedPath(relPath);
    setActiveTab('source');
  };

  const navItems: { id: NavTab; bn: string; en: string; Icon: typeof LayoutGrid }[] = [
    { id: 'overview', bn: 'সারসংক্ষেপ', en: 'Overview', Icon: LayoutGrid },
    { id: 'preview', bn: 'UI ডিজাইন প্রিভিউ', en: 'UI Preview', Icon: Monitor },
    { id: 'source', bn: 'সোর্স কোড', en: 'Source Code', Icon: FolderGit2 },
    { id: 'manifest', bn: 'প্যাকেজ ম্যানিফেস্ট', en: 'Packages', Icon: Package },
    { id: 'hardware', bn: 'হার্ডওয়্যার ও ড্রাইভার', en: 'Hardware', Icon: Cpu },
    { id: 'build', bn: 'বিল্ড ও পরীক্ষা', en: 'Build & Verify', Icon: Hammer },
  ];

  const activeLabel = navItems.find((n) => n.id === activeTab);

  return (
    <div className="min-h-screen bg-[#09090B] text-[#F2F0EB] flex flex-col lg:flex-row">
      {/* Sidebar */}
      <aside className="lg:w-64 bg-[#0D0D11] border-b lg:border-b-0 lg:border-r border-[#24242C] flex flex-col shrink-0">
        <div className="px-5 py-5 border-b border-[#24242C] flex items-center gap-3">
          <img
            src="/assets/aistudio/file_00000000005c91f487eaebb291c00c10_7ca4b59e.png"
            alt="DARKOS Logo"
            referrerPolicy="no-referrer"
            className="w-8 h-8 rounded-full object-cover"
          />
          <span className="font-display text-lg font-semibold tracking-tight text-[#D4A43A] whitespace-nowrap shrink-0">
            DARKOS X86
          </span>
        </div>

        <nav className="flex lg:flex-col overflow-x-auto lg:overflow-visible p-3 gap-1">
          {navItems.map(({ id, bn, en, Icon }) => {
            const active = activeTab === id;
            return (
              <button
                key={id}
                type="button"
                onClick={() => setActiveTab(id)}
                className={`flex items-center gap-2.5 px-3 py-2 text-sm rounded-md transition-colors whitespace-nowrap shrink-0 text-left ${
                  active
                    ? 'bg-[#1B1713] text-[#D4A43A] font-medium border border-[#3E3220]'
                    : 'text-[#B6B2AA] hover:text-[#F2F0EB] hover:bg-[#15151B] border border-transparent'
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{lang === 'bn' ? bn : en}</span>
              </button>
            );
          })}
        </nav>

        <div className="hidden lg:block mt-auto p-5 border-t border-[#24242C] text-xs text-[#8E8A82] space-y-1">
          <p className="text-[#D8D5CF] font-medium">DarkNet Cyber Force BD</p>
          <p className="font-mono">i386/i686 · Debian 12 LTS</p>
          <p>HP Compaq nx7300 · 3 GB RAM</p>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="h-14 px-6 border-b border-[#24242C] bg-[#0B0B0F] flex items-center justify-between gap-4 shrink-0">
          <div className="text-sm text-[#A6A29A] truncate">
            <span>DARKOS</span>
            <span className="mx-2" aria-hidden="true">/</span>
            <span className="text-[#F2F0EB] font-medium">
              {activeLabel ? (lang === 'bn' ? activeLabel.bn : activeLabel.en) : ''}
            </span>
          </div>

          <div className="flex items-center gap-3 shrink-0">
            <div className="flex items-center p-0.5 rounded-md bg-[#16161C] border border-[#24242C]">
              <button
                type="button"
                onClick={() => setLang('bn')}
                className={`px-2.5 py-1 text-xs font-medium rounded transition-colors whitespace-nowrap ${
                  lang === 'bn' ? 'bg-[#25252F] text-[#D4A43A]' : 'text-[#A6A29A] hover:text-[#F2F0EB]'
                }`}
              >
                বাংলা
              </button>
              <button
                type="button"
                onClick={() => setLang('en')}
                className={`px-2.5 py-1 text-xs font-medium rounded transition-colors whitespace-nowrap ${
                  lang === 'en' ? 'bg-[#25252F] text-[#D4A43A]' : 'text-[#A6A29A] hover:text-[#F2F0EB]'
                }`}
              >
                EN
              </button>
            </div>
            <a
              href="/api/download/source"
              className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-md bg-[#C43030] hover:bg-[#AA2727] text-white border border-[#D4A43A]/50 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              {lang === 'bn' ? 'সোর্স .tar.gz' : 'Source .tar.gz'}
            </a>
          </div>
        </header>

        <main className="flex-1 p-6 lg:p-8 max-w-[1280px] w-full mx-auto">
          {activeTab === 'overview' && (
            <OverviewPanel
              lang={lang}
              treeData={treeData}
              envData={envData}
              checksum={checksum}
              onNavigate={setActiveTab}
              onOpenFile={openFile}
            />
          )}
          {activeTab === 'preview' && <UiPreviewPanel lang={lang} />}
          {activeTab === 'source' && (
            <SourceExplorer
              lang={lang}
              treeData={treeData}
              selectedPath={selectedPath}
              onSelectPath={setSelectedPath}
            />
          )}
          {activeTab === 'manifest' && (
            <ManifestPanel
              lang={lang}
              manifest={manifest}
              onOpenManifestFile={() => openFile('config/packages.manifest')}
            />
          )}
          {activeTab === 'hardware' && (
            <HardwarePanel lang={lang} onOpenFile={openFile} />
          )}
          {activeTab === 'build' && (
            <BuildVerifyPanel lang={lang} envData={envData} />
          )}
        </main>

        <footer className="px-6 py-4 border-t border-[#1C1C22] text-xs text-[#7D7972] flex flex-wrap items-center justify-between gap-2">
          <span>DARKOS X86 · DarkNet Cyber Force BD · MIT License</span>
          <a href="/api/download/source" className="hover:text-[#D4A43A] transition-colors">
            darkos-x86-source.tar.gz
          </a>
        </footer>
      </div>
    </div>
  );
}
