#!/usr/bin/env python3
"""
Build Script for PGMY (PostgreSQL to MySQL Converter)

Usage:
    py build_exe.py                 # Build both portable exe and installer
    py build_exe.py --exe-only      # Build only portable pgmy.exe
    py build_exe.py --installer     # Build only Inno Setup installer wizard
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def find_iscc() -> Path:
    """Finds the Inno Setup Compiler executable (ISCC.exe) across all versions."""
    iscc_in_path = shutil.which("iscc") or shutil.which("ISCC.exe")
    if iscc_in_path:
        return Path(iscc_in_path)

    local_app_data = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    candidate_dirs = [
        local_app_data / "Programs/Inno Setup 7/ISCC.exe",
        local_app_data / "Programs/Inno Setup 6/ISCC.exe",
        local_app_data / "Programs/Inno Setup 5/ISCC.exe",
        Path(r"C:\Program Files\Inno Setup 7\ISCC.exe"),
        Path(r"C:\Program Files (x86)\Inno Setup 7\ISCC.exe"),
        Path(r"C:\Program Files\Inno Setup 6\ISCC.exe"),
        Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
        Path(r"C:\Program Files\Inno Setup 5\ISCC.exe"),
        Path(r"C:\Program Files (x86)\Inno Setup 5\ISCC.exe"),
    ]

    for p in candidate_dirs:
        if p.exists():
            return p

    return None


def build_portable_exe(root_dir: Path) -> Path:
    """Compiles pgmyUI.py into a single standalone executable (dist/pgmy.exe)."""
    icon_ico = root_dir / "img" / "icon.ico"
    main_script = root_dir / "pgmyUI.py"

    print("[*] Checking / Installing PyInstaller...")
    try:
        import PyInstaller
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconsole",
        "--onefile",
        f"--icon={str(icon_ico)}",
        f"--add-data={str(root_dir / 'img' / 'icon.png')};img",
        f"--add-data={str(root_dir / 'img' / 'icon.svg')};img",
        "--name=pgmy",
        "--clean",
        str(main_script)
    ]

    print("\n[*] Compiling standalone portable executable (dist/pgmy.exe)...")
    subprocess.check_call(cmd, cwd=str(root_dir))

    dist_exe = root_dir / "dist" / "pgmy.exe"
    if dist_exe.exists():
        print(f"[+] SUCCESS: Portable .exe created at:\n    {dist_exe}")
        print(f"    Size: {dist_exe.stat().st_size / (1024*1024):.2f} MB")
        return dist_exe
    else:
        print("[!] Error: dist/pgmy.exe was not created.")
        return None


def build_installer_wizard(root_dir: Path) -> Path:
    """Compiles installer.iss using Inno Setup Compiler."""
    iss_script = root_dir / "installer.iss"
    dist_exe = root_dir / "dist" / "pgmy.exe"

    if not dist_exe.exists():
        print("[!] Notice: dist/pgmy.exe does not exist. Building it first...")
        if not build_portable_exe(root_dir):
            return None

    iscc_path = find_iscc()
    if not iscc_path:
        print("\n[!] Inno Setup Compiler (ISCC.exe) not found on this system.")
        print("    To compile the installer wizard manually:")
        print("    1. Install Inno Setup (https://jrsoftware.org/isinfo.php)")
        print("    2. Open 'installer.iss' in Inno Setup and click 'Compile'")
        return None

    print(f"\n[*] Found Inno Setup Compiler at:\n    {iscc_path}")
    print("[*] Compiling Windows Setup Wizard from installer.iss...")
    try:
        subprocess.check_call([str(iscc_path), str(iss_script)], cwd=str(root_dir))
        setup_exe = root_dir / "dist_installer" / "PGMY_Setup_v1.0.0.exe"
        if setup_exe.exists():
            print(f"[+] SUCCESS: Setup Wizard created at:\n    {setup_exe}")
            print(f"    Size: {setup_exe.stat().st_size / (1024*1024):.2f} MB")
            return setup_exe
    except Exception as e:
        print(f"[!] Inno Setup compilation failed: {e}")
        return None


def main():
    root_dir = Path(__file__).parent.resolve()

    print("=" * 65)
    print("  PGMY - PostgreSQL to MySQL Converter Build Suite")
    print("=" * 65)

    args = sys.argv[1:]
    if "--installer" in args or "--installer-only" in args:
        build_installer_wizard(root_dir)
    elif "--exe-only" in args or "--exe" in args:
        build_portable_exe(root_dir)
    else:
        # Default: Build portable .exe first, then package into installer
        dist_exe = build_portable_exe(root_dir)
        setup_exe = build_installer_wizard(root_dir)

        if dist_exe or setup_exe:
            print("\n" + "=" * 65)
            print("  BUILD SUMMARY")
            print("=" * 65)
            if dist_exe and dist_exe.exists():
                print(f"1. Portable App:   {dist_exe} ({dist_exe.stat().st_size / (1024*1024):.2f} MB)")
            if setup_exe and setup_exe.exists():
                print(f"2. Setup Wizard:   {setup_exe} ({setup_exe.stat().st_size / (1024*1024):.2f} MB)")
            print("=" * 65)


if __name__ == "__main__":
    main()
