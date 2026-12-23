#!/usr/bin/env python3
"""Offline ROM checks and read-only Android identification. Python 3.9+, no pip."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

VENDOR = "SUNMI/p681x/p681x:11/761/761:user/release-keys"
TARGET = "20260928.001"
# Only these property names may be sent to the USB transport.
FIELDS = (
    "ro.vendor.build.fingerprint", "ro.product.vendor.model", "ro.board.platform",
    "ro.product.cpu.abi", "ro.build.version.release", "ro.build.version.sdk",
    "ro.lineage.version", "ro.build.id", "ro.crypto.state", "ro.crypto.type",
    "ro.boot.slot_suffix", "ro.boot.flash.locked", "sys.boot_completed", "ro.bootmode",
)
SAMPLE = (VENDOR, "TOSS_Front", "rk3399", "arm64-v8a", "11", "30",
          "18.1-20240121-UNOFFICIAL-arm64_bvS", "sample", "unsupported", "",
          "", "0", "1", "normal")
# Local byte-level references. No vendor or publisher signature is asserted.
IMAGES = {
    "boot.img": (41943040, "e1c0db56016806a5fd09eb206a6326579ec371e7457e82ffed06450f2e86c26e"),
    "recovery.img": (125829120, "2520d82db879f6452423c3f1b3ba3b95b61dc1a33e821eeb8d79de63534a7a00"),
    "super.img": (2147483648, "70eefe49d865314423a2e6ae18d2eb39ea21cc8e3e798dc1daa1ea16849a2c03"),
}
ARCHIVE = (942468350, "48e301ea240b99a7f3e8f2e2fc73c101c4a32c2766b7a162ecdc878df25bdac9")
MESSAGES = {
    "BASELINE_ONLY": "출발 기기와 일부 속성이 같습니다. 실제 파티션과 복구 가능성은 확인하지 않았습니다.",
    "TARGET_PRESENT": "목표 빌드가 보입니다. 재설치하지 말고 정상 부팅과 홈 설정을 확인하세요.",
    "REVIEW": "기준과 다르거나 정보가 부족합니다. 기록을 멈추고 일치하지 않는 항목을 확인하세요.",
    "FILES_MATCH": "세 이미지가 기준과 일치합니다. 기기 호환성이나 배포자 신원은 별도로 확인하세요.",
    "USB_REQUIRED": "유선 기기 한 대와 이 컴퓨터의 USB 디버깅 승인을 확인하세요. 다른 연결은 해제하세요.",
    "ADB_MISSING": "Android SDK Platform-Tools의 adb를 PATH에 추가하세요.",
    "ADB_FAILED": "ADB 응답을 확인하지 못했습니다. 포트와 USB 연결을 확인하세요.",
}


class Stop(Exception):
    pass


def classify(values):
    if len(values) != len(FIELDS):
        raise Stop("ADB_FAILED")
    vendor, model, chip, abi, android, api, lineage, build, crypto, kind, slot, lock, done, mode = values
    common = {
        "vendor_p681x_761": vendor == VENDOR,
        "rk3399": chip == "rk3399",
        "arm64": abi == "arm64-v8a",
        "normal_boot": done == "1" and mode == "normal",
    }
    if android == "13" or build == TARGET:
        checks = dict(common, front_model=model in ("Toss Front", "TOSS_Front"),
                      android13=android == "13" and api == "33",
                      lineage20=lineage == "20" or lineage.startswith("20-"),
                      target_build=build == TARGET, file_encryption=crypto == "encrypted" and kind == "file")
        match = "TARGET_PRESENT"
    else:
        checks = dict(common, front_model=model == "TOSS_Front",
                      android11=android == "11" and api == "30",
                      lineage18_1=lineage == "18.1-20240121-UNOFFICIAL-arm64_bvS",
                      original_encryption=crypto == "unsupported", empty_slot_suffix=not slot,
                      original_lock_flag=lock == "0")
        match = "BASELINE_ONLY"
    return (match if all(checks.values()) else "REVIEW"), checks


def transport(raw):
    rows = [s.split() for s in raw.splitlines() if s.strip() and
            not s.startswith(("List of devices attached", "* daemon"))]
    if len(rows) != 1 or len(rows[0]) < 3 or rows[0][1] != "device":
        raise Stop("USB_REQUIRED")
    attrs = rows[0][2:]
    ids = [v.partition(":")[2] for v in attrs if v.startswith("transport_id:")]
    if (not any(v.startswith("usb:") and len(v) > 4 for v in attrs)
            or len(ids) != 1 or not re.fullmatch(r"[1-9][0-9]{0,9}", ids[0])):
        raise Stop("USB_REQUIRED")
    return ids[0]


def inspect(port, run=subprocess.run):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("ADB_", "ANDROID_ADB_", "ANDROID_SERIAL"))}
    def adb(*args):
        try:
            result = run(["adb", "-H", "127.0.0.1", "-P", str(port), *args],
                         capture_output=True, timeout=12, check=True, env=env)
            return result.stdout.decode("utf-8", errors="replace")
        except FileNotFoundError:
            raise Stop("ADB_MISSING") from None
        except (OSError, subprocess.SubprocessError):
            raise Stop("ADB_FAILED") from None

    tid = transport(adb("devices", "-l"))
    values = [adb("-t", tid, "shell", "getprop", key).strip() for key in FIELDS]
    if transport(adb("devices", "-l")) != tid:
        raise Stop("USB_REQUIRED")
    return classify(values)


def file_matches(path, reference):
    size, expected = reference
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
            return False
        digest = hashlib.sha256()
        with path.open("rb") as data:
            for chunk in iter(lambda: data.read(4 * 1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest() == expected
    except OSError:
        return False


def verify(folder):
    required = dict(IMAGES)
    archive = TARGET + ".zip"
    if (folder / archive).exists() or (folder / archive).is_symlink():
        required[archive] = ARCHIVE
    checks = {name: file_matches(folder / name, ref) for name, ref in required.items()}
    return ("FILES_MATCH" if all(checks.values()) else "REVIEW"), checks


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("demo", "inspect", "rom"):
        task = sub.add_parser(name)
        task.add_argument("--json", action="store_true")
        if name == "inspect":
            task.add_argument("--port", type=int, default=5037)
        if name == "rom":
            task.add_argument("folder", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            status, checks = classify(SAMPLE)
        elif args.command == "inspect":
            if not 1 <= args.port <= 65535:
                raise Stop("ADB_FAILED")
            status, checks = inspect(args.port)
        else:
            status, checks = verify(args.folder)
    except Stop as err:
        status, checks = str(err), {}
    report = dict(schema=1, source=args.command, status=status, checks=checks,
                  write_authorized=False, note=MESSAGES[status])
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("[예시 · USB 미사용]" if args.command == "demo" else "[" + args.command + "]")
        print(status, MESSAGES[status])
        for label, value in checks.items():
            print("  " + ("OK" if value else "확인 필요") + "  " + label)
        print("기기에 쓰지 않았습니다. 어떤 결과도 설치 허가를 뜻하지 않습니다.")
    return 0 if status in ("BASELINE_ONLY", "TARGET_PRESENT", "FILES_MATCH") else 2


if __name__ == "__main__":
    sys.exit(main())
