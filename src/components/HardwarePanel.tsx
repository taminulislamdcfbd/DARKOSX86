import type { Lang } from '../types';

interface HardwarePanelProps {
  lang: Lang;
  onOpenFile: (path: string) => void;
}

const MATRIX = [
  { subsystem: 'CPU', hw: 'Intel Core Duo / Core 2 Duo / Celeron M', driver: 'i686 (non-PAE default)', noteBn: 'PAE প্রয়োজন হলে DARKOS_KERNEL_FLAVOR=686-pae ব্যবহার করুন', noteEn: 'Set DARKOS_KERNEL_FLAVOR=686-pae when PAE is desired' },
  { subsystem: 'RAM / Chipset', hw: 'Intel 945GM · 3 GB RAM', driver: 'HIGHMEM4G + ZRAM LZ4', noteBn: '৫০% ZRAM swap (~1.5 GB) ও earlyoom সক্রিয়', noteEn: '50% ZRAM swap (~1.5 GB) plus earlyoom protection' },
  { subsystem: 'Graphics', hw: 'Intel GMA 950 (945GM)', driver: 'i915 + intel (UXA)', noteBn: 'TearFree সক্রিয়, ভারী XFCE compositing বন্ধ', noteEn: 'TearFree enabled, heavy XFCE compositing disabled' },
  { subsystem: 'Audio', hw: 'Analog Devices AD1981HD', driver: 'snd_hda_intel + PulseAudio', noteBn: 'ইন-ট্রি কার্নেল মডিউল সমর্থিত', noteEn: 'Supported via standard in-tree kernel module' },
  { subsystem: 'Ethernet', hw: 'Broadcom BCM5901M / Intel PRO/100', driver: 'tg3 / e100', noteBn: 'সরাসরি wired LAN সংযোগ', noteEn: 'Wired Ethernet enabled out of the box' },
  { subsystem: 'Wi-Fi (Intel)', hw: 'Intel PRO/Wireless 3945ABG', driver: 'iwl3945 + firmware-iwlwifi', noteBn: 'ম্যানিফেস্টে ফার্মওয়্যার অন্তর্ভুক্ত', noteEn: 'Firmware included in base manifest' },
  { subsystem: 'Wi-Fi (Broadcom)', hw: 'Broadcom BCM4311', driver: 'b43 + firmware-b43-installer', noteBn: 'প্রথমবার Ethernet লাগিয়ে DARKOS STORE থেকে ইনস্টলযোগ্য', noteEn: 'Install firmware-b43-installer once over Ethernet' },
  { subsystem: 'Storage', hw: 'Intel ICH7-M SATA / PATA', driver: 'ata_piix / ahci', noteBn: 'Legacy BIOS MBR বুট (GRUB2 i386-pc)', noteEn: 'Legacy BIOS MBR boot via GRUB2 i386-pc' },
  { subsystem: 'Input & Touchpad', hw: 'PS/2 Keyboard & Synaptics', driver: 'atkbd / psmouse / libinput', noteBn: 'XFCE Mouse Settings-এ ট্যাপ/স্ক্রল কনফিগ', noteEn: 'Tap and scroll managed in XFCE Mouse Settings' },
  { subsystem: 'Battery / Thermal', hw: 'HP WMI / ACPI Smart Battery', driver: 'hp_wmi / battery / coretemp', noteBn: 'DARKOS System Monitor-এ লাইভ সেন্সর রিডিং', noteEn: 'Read directly from /sys in DARKOS System Monitor' },
];

export function HardwarePanel({ lang, onOpenFile }: HardwarePanelProps) {
  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h2 className="font-display text-2xl font-semibold text-[#F2F0EB]">
            {lang === 'bn' ? 'HP Compaq nx7300 হার্ডওয়্যার ও ড্রাইভার' : 'HP Compaq nx7300 Hardware & Drivers'}
          </h2>
          <p className="mt-1 text-xs text-[#A6A29A]">
            {lang === 'bn'
              ? 'সব ড্রাইভার ওপেন-সোর্স Linux 6.1 LTS মডিউল অথবা বৈধ Debian Bookworm (i386) ফার্মওয়্যার প্যাকেজ ব্যবহার করে।'
              : 'All drivers use native Linux 6.1 LTS modules or legitimate Debian Bookworm (i386) firmware packages.'}
          </p>
        </div>
        <div className="flex items-center gap-4 text-xs font-mono">
          <button type="button" onClick={() => onOpenFile('drivers/nx7300-hardware.conf')} className="text-[#D4A43A] hover:underline">
            nx7300-hardware.conf
          </button>
          <button type="button" onClick={() => onOpenFile('drivers/20-intel-gma950.conf')} className="text-[#D4A43A] hover:underline">
            20-intel-gma950.conf
          </button>
        </div>
      </div>

      <section className="bg-[#111115] border border-[#24242C] rounded-lg overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-[#A6A29A] border-b border-[#24242C] bg-[#0E0E12]">
              <tr>
                <th className="py-2.5 px-5 font-medium">{lang === 'bn' ? 'সাবসিস্টেম' : 'Subsystem'}</th>
                <th className="py-2.5 px-4 font-medium">{lang === 'bn' ? 'হার্ডওয়্যার' : 'Hardware'}</th>
                <th className="py-2.5 px-4 font-medium">{lang === 'bn' ? 'মডিউল / ড্রাইভার' : 'Kernel Module / Driver'}</th>
                <th className="py-2.5 px-5 font-medium">{lang === 'bn' ? 'নোট' : 'Notes'}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1D1D24]">
              {MATRIX.map((row) => (
                <tr key={row.subsystem} className="hover:bg-[#17171D]">
                  <td className="py-2.5 px-5 font-medium text-[#F2F0EB] whitespace-nowrap">{row.subsystem}</td>
                  <td className="py-2.5 px-4 text-xs text-[#D8D5CF]">{row.hw}</td>
                  <td className="py-2.5 px-4 font-mono text-xs text-[#D4A43A]">{row.driver}</td>
                  <td className="py-2.5 px-5 text-xs text-[#A6A29A]">{lang === 'bn' ? row.noteBn : row.noteEn}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-[#111115] border border-[#24242C] rounded-lg p-5">
          <h3 className="text-sm font-semibold text-[#F2F0EB]">
            {lang === 'bn' ? 'ZRAM LZ4 ও earlyoom' : 'ZRAM LZ4 & earlyoom'}
          </h3>
          <p className="mt-2 text-xs leading-relaxed text-[#A6A29A]">
            {lang === 'bn'
              ? '৩ GB RAM-এ ভারী ব্রাউজার বা মাল্টিটাস্কিং সামলাতে ৫০% LZ4 compressed swap ও earlyoom ব্যবহার করা হয়েছে।'
              : 'Allocates 50% of physical RAM as LZ4-compressed ZRAM swap and guards Xorg/XFCE responsiveness via earlyoom.'}
          </p>
        </div>
        <div className="bg-[#111115] border border-[#24242C] rounded-lg p-5">
          <h3 className="text-sm font-semibold text-[#F2F0EB]">
            {lang === 'bn' ? 'সার্ভিস ছাঁটাই' : 'Minimal Startup Services'}
          </h3>
          <p className="mt-2 text-xs leading-relaxed text-[#A6A29A]">
            {lang === 'bn'
              ? 'অপ্রয়োজনীয় ব্যাকগ্রাউন্ড সার্ভিস (cups, bluetooth, tor, fail2ban, avahi) ডিফল্টভাবে বন্ধ রাখা হয়েছে।'
              : 'Optional services (cups, bluetooth, tor, fail2ban, avahi, ModemManager) are disabled at boot until requested.'}
          </p>
        </div>
        <div className="bg-[#111115] border border-[#24242C] rounded-lg p-5">
          <h3 className="text-sm font-semibold text-[#F2F0EB]">
            {lang === 'bn' ? 'Intel GMA 950 টিউনিং' : 'Intel GMA 950 Tuning'}
          </h3>
          <p className="mt-2 text-xs leading-relaxed text-[#A6A29A]">
            {lang === 'bn'
              ? 'UXA acceleration ও TearFree সহ XFCE compositing এবং Firefox hardware acceleration বন্ধ রেখে গ্রাফিক্স স্থিতিশীল করা হয়েছে।'
              : 'Uses UXA acceleration with TearFree while disabling XFCE compositing and Firefox WebGL/layers accel for stability.'}
          </p>
        </div>
      </section>
    </div>
  );
}
