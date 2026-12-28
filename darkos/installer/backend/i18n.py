"""DARKOS X86 Installer Bilingual String Table (English & Bengali)."""

STRINGS = {
    "en": {
        "title": "DARKOS X86 System Installer",
        "subtitle": "32-bit Linux Distribution · Optimized for HP Compaq nx7300",
        "welcome_heading": "Welcome to DARKOS X86",
        "welcome_body": (
            "This installer writes DARKOS X86 (i386/i686) to your internal HDD or SSD "
            "with Legacy BIOS GRUB2 boot support.\n\n"
            "No disk will be formatted or erased without your explicit confirmation "
            "on the summary screen."
        ),
        "lang_label": "Installer & System Language",
        "kb_label": "Keyboard Layout",
        "tz_label": "Time Zone",
        "disk_heading": "Disk Detection & Partitioning",
        "disk_mode_auto": "Automatic Partitioning (Erase selected disk — Legacy BIOS MBR)",
        "disk_mode_manual": "Manual Partitioning (Use existing ext4/swap partitions)",
        "fs_label": "Root Filesystem",
        "swap_label": "Create swap file (recommended for 3 GB RAM)",
        "user_heading": "Create User Account",
        "hostname_label": "Computer Name (Hostname)",
        "fullname_label": "Full Name",
        "username_label": "Username (lowercase)",
        "password_label": "Password",
        "confirm_pw_label": "Confirm Password",
        "summary_heading": "Confirm Installation Plan",
        "consent_text": "I confirm that the selected target partition/disk may be formatted.",
        "install_btn": "Install DARKOS",
        "next_btn": "Continue",
        "back_btn": "Back",
        "reboot_btn": "Reboot Now",
        "close_btn": "Close",
        "complete_heading": "Installation Complete",
        "complete_body": (
            "DARKOS X86 has been installed to your internal drive with GRUB2 Legacy BIOS bootloader.\n"
            "Remove your USB pendrive before rebooting."
        ),
        "err_no_consent": "You must tick the confirmation checkbox before any disk operation begins.",
        "err_pw_mismatch": "Passwords do not match or username is invalid.",
        "err_no_disk": "Please select a target disk or root partition.",
    },
    "bn": {
        "title": "DARKOS X86 সিস্টেম ইনস্টলার",
        "subtitle": "৩২-বিট লিনাক্স অপারেটিং সিস্টেম · HP Compaq nx7300-এর জন্য অপ্টিমাইজড",
        "welcome_heading": "DARKOS X86-এ স্বাগতম",
        "welcome_body": (
            "এই ইনস্টলারটি আপনার ল্যাপটপের Internal HDD অথবা SSD-তে Legacy BIOS GRUB2 "
            "বুটলোডারসহ DARKOS X86 (i386/i686) ইনস্টল করবে।\n\n"
            "আপনার সুস্পষ্ট অনুমতি ছাড়া কোনো ডিস্ক ফরম্যাট বা পার্টিশন ডিলিট করা হবে না।"
        ),
        "lang_label": "ভাষা নির্বাচন করুন",
        "kb_label": "কিবোর্ড লেআউট",
        "tz_label": "টাইম জোন",
        "disk_heading": "ডিস্ক শনাক্তকরণ ও পার্টিশনিং",
        "disk_mode_auto": "অটোমেটিক পার্টিশনিং (নির্বাচিত ডিস্ক সম্পূর্ণ মুছে MBR ও ext4 তৈরি)",
        "disk_mode_manual": "ম্যানুয়াল পার্টিশনিং (বিদ্যমান পার্টিশন নির্বাচন করুন)",
        "fs_label": "রুট ফাইলসিস্টেম",
        "swap_label": "Swap ফাইল তৈরি করুন (৩ GB RAM-এর জন্য সুপারিশকৃত)",
        "user_heading": "ইউজার অ্যাকাউন্ট তৈরি করুন",
        "hostname_label": "কম্পিউটারের নাম (Hostname)",
        "fullname_label": "পুরো নাম",
        "username_label": "ইউজারনেম (ছোট হাতের ইংরেজি)",
        "password_label": "পাসওয়ার্ড",
        "confirm_pw_label": "পাসওয়ার্ড নিশ্চিত করুন",
        "summary_heading": "ইনস্টলেশন পরিকল্পনা নিশ্চিত করুন",
        "consent_text": "আমি নিশ্চিত করছি যে নির্বাচিত ডিস্ক/পার্টিশন ফরম্যাট করার অনুমতি দিচ্ছি।",
        "install_btn": "DARKOS ইনস্টল করুন",
        "next_btn": "এগিয়ে যান",
        "back_btn": "পেছনে",
        "reboot_btn": "এখন রিবুট করুন",
        "close_btn": "বন্ধ করুন",
        "complete_heading": "ইনস্টলেশন সম্পন্ন হয়েছে",
        "complete_body": (
            "DARKOS X86 সফলভাবে GRUB2 Legacy BIOS বুটলোডারসহ ইনস্টল করা হয়েছে।\n"
            "রিবুট করার আগে আপনার USB পেনড্রাইভ খুলে নিন।"
        ),
        "err_no_consent": "ডিস্ক ফরম্যাট শুরু করতে অবশ্যই অনুমতি চেকবক্সে টিক দিতে হবে।",
        "err_pw_mismatch": "পাসওয়ার্ড দুটি মেলেনি অথবা ইউজারনেম সঠিক নয়।",
        "err_no_disk": "অনুগ্রহ করে একটি টার্গেট ডিস্ক বা রুট পার্টিশন নির্বাচন করুন।",
    },
}


def tr(lang: str, key: str) -> str:
    return STRINGS.get(lang, STRINGS["en"]).get(key, STRINGS["en"].get(key, key))
