# DARKOS X86 Installation Guide (বাংলা ও English)

## ১. USB Pendrive তৈরি করা (Bootable USB)

Linux Host থেকে নিরাপদভাবে `DARKOS-X86.iso` পেনড্রাইভে লিখতে:

```bash
# প্রথমে পেনড্রাইভের ডিভাইস নাম দেখুন (যেমন /dev/sdb)
lsblk -d -o NAME,SIZE,TRAN,RM,MODEL

# Checksum যাচাই করুন
sha256sum -c out/DARKOS-X86.iso.sha256

# নিরাপদ DARKOS USB Writer চালান
sudo ./live/scripts/darkos-usb-flash.sh out/DARKOS-X86.iso /dev/sdX
```

> **সতর্কতা:** Windows-এ Rufus ব্যবহার করলে **MBR partition scheme** এবং **BIOS (or UEFI-CSM)** সিলেক্ট করে **DD Image mode** ব্যবহার করুন।

## ২. HP Compaq nx7300-এ Boot করা

1. USB Pendrive ল্যাপটপে লাগান।
2. Power অন করে সাথে সাথে **F9** (Boot Device Menu) অথবা **F10** (BIOS Setup) চাপুন।
3. Legacy BIOS Boot Order-এ USB Drive নির্বাচন করুন।
4. DARKOS Boot Menu থেকে **1. Start DARKOS X86 Live Session** অথবা **2. Install DARKOS X86 to HDD/SSD** নির্বাচন করুন।

## ৩. HDD/SSD-তে Install করা

1. ডেস্কটপে থাকা **Install DARKOS X86** আইকন খুলুন (বা বুট মেনু থেকে সরাসরি Install বেছে নিন)।
2. ভাষা (`English` বা `বাংলা`), Keyboard Layout ও Time Zone (`Asia/Dhaka`) নির্বাচন করুন।
3. Internal HDD/SSD (`lsblk`) সিলেক্ট করুন। Automatic (MBR + ext4 + 2 GB swap) অথবা Manual partitioning ব্যবহার করুন।
4. User Account, Hostname এবং Password সেট করুন।
5. Summary পেজে **confirmation checkbox**-এ টিক না দিলে কোনো ডিস্ক ফরম্যাট হবে না।
6. Install শেষ হলে পেনড্রাইভ খুলে **Reboot Now** চাপুন।
