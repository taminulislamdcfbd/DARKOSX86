import { useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import type { Lang, ManifestResponse } from '../types';

interface ManifestPanelProps {
  lang: Lang;
  manifest: ManifestResponse | null;
  onOpenManifestFile: () => void;
}

export function ManifestPanel({ lang, manifest, onOpenManifestFile }: ManifestPanelProps) {
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('All');

  const categories = useMemo(() => {
    if (!manifest) return ['All'];
    return ['All', ...Array.from(new Set(manifest.packages.map((p) => p.category)))];
  }, [manifest]);

  const filtered = useMemo(() => {
    if (!manifest) return [];
    const q = query.trim().toLowerCase();
    return manifest.packages.filter((p) => {
      if (category !== 'All' && p.category !== category) return false;
      if (q && !p.name.toLowerCase().includes(q) && !p.category.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [manifest, query, category]);

  return (
    <div className="space-y-6">
      <section className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h2 className="font-display text-2xl font-semibold text-[#F2F0EB]">
            {lang === 'bn' ? '৩২-বিট প্যাকেজ ম্যানিফেস্ট' : 'Verified 32-Bit Package Manifest'}
          </h2>
          <p className="mt-1 text-xs text-[#A6A29A] tabular-nums">
            {manifest
              ? `${manifest.suite} · ${manifest.baseCount} ${lang === 'bn' ? 'বেস প্যাকেজ' : 'base packages'} · ${manifest.optionalCount} ${lang === 'bn' ? 'ঐচ্ছিক (DARKOS STORE)' : 'optional (DARKOS STORE)'}`
              : 'Loading manifest...'}
          </p>
        </div>
        <button
          type="button"
          onClick={onOpenManifestFile}
          className="text-xs font-mono text-[#D4A43A] hover:underline whitespace-nowrap shrink-0"
        >
          config/packages.manifest
        </button>
      </section>

      <section className="flex flex-col md:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-[#7D7972] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={lang === 'bn' ? 'প্যাকেজ বা ক্যাটাগরি খুঁজুন...' : 'Filter package or category...'}
            className="w-full pl-9 pr-4 py-2 text-sm rounded-md bg-[#111115] border border-[#24242C] text-[#F2F0EB] placeholder-[#7D7972] focus:outline-none focus:border-[#D4A43A]"
          />
        </div>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="px-3 py-2 text-sm rounded-md bg-[#111115] border border-[#24242C] text-[#F2F0EB] focus:outline-none focus:border-[#D4A43A]"
        >
          {categories.map((c) => (
            <option key={c} value={c}>
              {c === 'All' ? (lang === 'bn' ? 'সব ক্যাটাগরি' : 'All categories') : c}
            </option>
          ))}
        </select>
      </section>

      <section className="bg-[#111115] border border-[#24242C] rounded-lg overflow-hidden">
        <div className="overflow-x-auto max-h-[540px]">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-[#A6A29A] border-b border-[#24242C] bg-[#0E0E12] sticky top-0">
              <tr>
                <th className="py-2.5 px-5 font-medium">{lang === 'bn' ? 'প্যাকেজ নাম' : 'Package Name'}</th>
                <th className="py-2.5 px-4 font-medium">{lang === 'bn' ? 'ক্যাটাগরি' : 'Category'}</th>
                <th className="py-2.5 px-4 font-medium">{lang === 'bn' ? 'আর্কিটেকচার' : 'Arch'}</th>
                <th className="py-2.5 px-5 font-medium text-right">{lang === 'bn' ? 'অন্তর্ভুক্তি' : 'Inclusion'}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1D1D24]">
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={4} className="py-8 px-5 text-center text-xs text-[#A6A29A]">
                    {lang === 'bn' ? 'কোনো প্যাকেজ পাওয়া যায়নি।' : 'No matching packages found.'}
                  </td>
                </tr>
              ) : (
                filtered.map((pkg) => (
                  <tr key={`${pkg.category}-${pkg.name}`} className="hover:bg-[#17171D]">
                    <td className="py-2 px-5 font-mono text-xs text-[#F2F0EB]">{pkg.name}</td>
                    <td className="py-2 px-4 text-xs text-[#BDB8B0]">{pkg.category}</td>
                    <td className="py-2 px-4 font-mono text-xs text-[#D4A43A]">i386 / all</td>
                    <td className="py-2 px-5 text-right text-xs text-[#A6A29A] whitespace-nowrap">
                      {pkg.optional
                        ? lang === 'bn' ? 'ঐচ্ছিক (Store)' : 'Optional (Store)'
                        : lang === 'bn' ? 'বেস ISO' : 'Base ISO'}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
