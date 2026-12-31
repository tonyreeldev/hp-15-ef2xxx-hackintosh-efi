#!/usr/bin/env python3
"""Builds the EFI for the HP 15-ef2xxx (Ryzen 7 5700U).

Downloads every component from its author, checks it, adds the settings in base/ and creates new serial numbers.
Needs Python 3.8 or later and an internet connection. It never writes to a disk's EFI partition.

Arma la EFI de la HP 15-ef2xxx (Ryzen 7 5700U): descarga cada componente de su autor, lo comprueba, añade la
configuración de base/ y crea números de serie nuevos. No escribe en la partición EFI de ningún disco.
"""
import argparse
import hashlib
import io
import json
import os
import platform
import plistlib
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "MacBookPro16,2"
# On the RTL8852AE, AirPort_RTW89 0.8.0 hangs macOS when it tries to create the AirDrop interface. Refuse the request.
WIFI = "OC/Kexts/AirPort_RTW89.kext/Contents/PlugIns/AirPortRTW89Front.kext/Contents/MacOS/AirPortRTW89Front"
WIFI_OFFSET = 25088
WIFI_OLD = bytes.fromhex("554889e54157")
WIFI_NEW = bytes.fromhex("b8c70200e0c3")  # mov eax, kIOReturnUnsupported; ret


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def download(item):
    error = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(item["url"], headers={"User-Agent": "build-efi"})
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
            break
        except OSError as problem:
            error = problem
            time.sleep(2 * (attempt + 1))
    else:
        sys.exit("ERROR: {}: {}".format(item["name"], error))
    if sha256(data) != item["sha256"]:
        sys.exit("ERROR: {}: the file has changed / el archivo cambió\n  {}".format(item["name"], item["url"]))
    print("  OK", item["name"])
    return data


def write(root, relative, data):
    path = os.path.abspath(os.path.join(root, *relative.split("/")))
    if not path.startswith(os.path.abspath(root) + os.sep):
        sys.exit("ERROR: unsafe path / ruta no segura: " + relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as file:
        file.write(data)


def add_kext(archive, name, efi, wanted):
    """Copies one kext, wherever it is inside the zip, keeping only the files of the tested EFI."""
    names = [n for n in archive.namelist() if not n.endswith("/") and "__MACOSX" not in n]
    roots = {n[:("/" + n).index("/" + name + "/")] for n in names if "/" + name + "/" in "/" + n}
    if not roots:
        sys.exit("ERROR: missing / falta " + name)
    prefix = min(roots, key=len)
    for entry in names:
        if entry.startswith(prefix + name + "/"):
            target = "OC/Kexts/" + entry[len(prefix):]
            if target in wanted:
                write(efi, target, archive.read(entry))


def new_serial(archive):
    """Returns (serial, board serial) from the macserial that comes with OpenCore."""
    tool = {"Darwin": "macserial", "Windows": "macserial.exe", "Linux": "macserial.linux"}.get(platform.system())
    if tool is None:
        sys.exit("ERROR: unsupported system / sistema no compatible")
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, tool)
        with open(path, "wb") as file:
            file.write(archive.read("Utilities/macserial/" + tool))
        os.chmod(path, 0o755)
        output = subprocess.run([path, "-g", "-m", MODEL, "-n", "1"], capture_output=True, text=True, check=True).stdout
    serial, board = (part.strip() for part in output.strip().splitlines()[-1].split("|"))
    if len(serial) != 12 or len(board) != 17:
        sys.exit("ERROR: macserial: " + output)
    return serial, board


def main():
    parser = argparse.ArgumentParser(description="Builds the EFI / Arma la EFI")
    parser.add_argument("-o", "--output", default=os.path.join(HERE, "output"), help="folder / carpeta (default: output)")
    output = parser.parse_args().output
    efi = os.path.join(output, "EFI")
    if os.path.exists(efi):
        sys.exit("ERROR: it already exists, move it first / ya existe, muévela antes:\n  " + efi)

    with open(os.path.join(HERE, "sources.json"), encoding="utf-8") as file:
        sources = json.load(file)
    wanted = sources["files"]

    print("Downloading / Descargando...")
    with ThreadPoolExecutor(4) as pool:
        files = list(pool.map(download, sources["downloads"]))

    os.makedirs(output, exist_ok=True)
    work = tempfile.mkdtemp(prefix=".efi-", dir=output)
    try:
        opencore = None
        for item, data in zip(sources["downloads"], files):
            if "driver" in item:
                write(work, "OC/Drivers/" + item["driver"], data)
                continue
            archive = zipfile.ZipFile(io.BytesIO(data))
            if "kexts" in item:
                for kext in item["kexts"]:
                    add_kext(archive, kext, work, wanted)
            else:
                opencore = archive
                for name in ("BOOT/BOOTx64.efi", "OC/OpenCore.efi", "OC/Drivers/OpenRuntime.efi",
                             "OC/Drivers/ResetNvramEntry.efi"):
                    write(work, name, archive.read("X64/EFI/" + name))

        for folder, _, names in os.walk(os.path.join(HERE, "base")):
            for name in names:
                path = os.path.join(folder, name)
                relative = os.path.relpath(path, os.path.join(HERE, "base")).replace(os.sep, "/")
                if relative == "config.plist" or "OC/" + relative in wanted:
                    with open(path, "rb") as file:
                        write(work, "OC/" + relative, file.read())

        with open(os.path.join(work, *WIFI.split("/")), "r+b") as file:
            file.seek(WIFI_OFFSET)
            if file.read(len(WIFI_OLD)) != WIFI_OLD:
                sys.exit("ERROR: unexpected Wi-Fi kext / kext de WiFi inesperado")
            file.seek(WIFI_OFFSET)
            file.write(WIFI_NEW)

        for name, expected in wanted.items():
            path = os.path.join(work, *name.split("/"))
            if not os.path.exists(path):
                sys.exit("ERROR: missing / falta " + name)
            with open(path, "rb") as file:
                if sha256(file.read()) != expected:
                    sys.exit("ERROR: different from the tested EFI / distinto de la EFI probada: " + name)

        config_path = os.path.join(work, "OC", "config.plist")
        with open(config_path, "rb") as file:
            config = plistlib.load(file)
        serial, board = new_serial(opencore)
        rom = bytes([(os.urandom(1)[0] & 0xFC) | 0x02]) + os.urandom(5)
        config["PlatformInfo"]["Generic"].update(SystemProductName=MODEL, SystemSerialNumber=serial, MLB=board,
                                                 SystemUUID=str(uuid.uuid4()).upper(), ROM=rom)
        with open(config_path, "wb") as file:
            plistlib.dump(config, file, sort_keys=False)
        os.rename(work, efi)
    finally:
        shutil.rmtree(work, ignore_errors=True)

    print("\nReady / Lista: {}\nSerial / Serie: {}".format(efi, serial))
    print("Do not share this folder: it has your serial numbers.\nNo compartas esta carpeta: lleva tus números de serie.")


if __name__ == "__main__":
    main()
