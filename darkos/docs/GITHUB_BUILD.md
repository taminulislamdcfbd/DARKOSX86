# ফোন বা ব্রাউজার থেকে GitHub Actions দিয়ে `DARKOS-X86.iso` বিল্ড গাইড

কোনো Linux ল্যাপটপ বা Termux ছাড়াই GitHub-এর ফ্রি Ubuntu x86 সার্ভারে আসল বুটেবল `DARKOS-X86.iso` তৈরি করার ধাপ:

## ধাপ ১: GitHub-এ কোড পুশ করুন
- AI Studio চ্যাটে দেওয়া **GitHub** বাটনে ক্লিক করে এই রিপোজিটরি সরাসরি আপনার GitHub অ্যাকাউন্টে পুশ করুন।
- অথবা `darkos-x86-source.tar.gz` ডাউনলোড ও আনজিপ করে `darkos/` ফোল্ডারটি একটি নতুন GitHub রিপোজিটরিতে আপলোড করুন (দুই জায়গাতেই `.github/workflows/build-darkos-iso.yml` প্রস্তুত আছে)।

## ধাপ ২: ISO বিল্ড চালু করুন
1. আপনার GitHub রিপোজিটরির **Actions** ট্যাবে যান।
2. বাম তালিকা থেকে **Build DARKOS X86 ISO** সিলেক্ট করুন।
3. **Run workflow** বাটনে ক্লিক করুন:
   - **kernel_flavor**: `686` (HP Compaq nx7300-এর জন্য নিরাপদ নন-PAE ডিফল্ট; Core 2 Duo হলে `686-pae` বেছে নিতে পারেন)।
   - **build_custom_kernel**: `false` রাখুন (দ্রুত Debian 12 Bookworm 32-bit কার্নেল ব্যবহার করবে)।
4. আবার সবুজ **Run workflow** চাপুন। বিল্ড শেষ হতে সাধারণত ১৫–২৫ মিনিট সময় লাগে।

## ধাপ ৩: `DARKOS-X86.iso` ডাউনলোড করুন
1. বিল্ড সবুজ টিক (✓) দেখালে সেই run-এ ঢুকুন।
2. নিচে **Artifacts** অংশ থেকে **`DARKOS-X86-ISO`** ডাউনলোড করুন।
3. জিপ আনজিপ করলেই ভেতরে পাবেন **`DARKOS-X86.iso`** ও **`DARKOS-X86.iso.sha256`**।

## ধাপ ৪: Pendrive-এ Bootable করুন
- Windows-এ **Rufus** ব্যবহার করে **MBR** + **BIOS (or UEFI-CSM)** + **DD Image mode** দিয়ে পেনড্রাইভে রাইট করুন।
- HP Compaq nx7300-এ পাওয়ার অন করে **F9** চাপুন → USB Drive সিলেক্ট করুন → **Install DARKOS X86** বাছাই করুন।
