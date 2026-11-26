#!/usr/bin/env python3
"""Static guards for the Android 7 (API 25) compatibility port."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "app" / "src"
failures = []


def text(relative):
    path = ROOT / relative
    return path.read_text(encoding="utf-8") if path.exists() else ""


def require(condition, message):
    if not condition:
        failures.append(message)


build = text("build.sh")
require("--min-sdk-version 25" in build, "build.sh must link with minSdk 25")
require("--min-api 25" in build, "build.sh must dex with min API 25")

java_files = list(SRC.rglob("*.java"))
require(java_files, "no Java sources found")
for path in java_files:
    body = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT)
    require("java.nio.file" not in body, f"{rel}: java.nio.file is unavailable on API 25")
    require("java.util.Base64" not in body, f"{rel}: java.util.Base64 is unavailable on API 25")
    require("String.join(" not in body, f"{rel}: String.join is unavailable on API 25")

sleep = text("app/src/io/freemytv/SleepOverlay.java")
require("c.startService(i)" in sleep, "SleepOverlay needs the pre-26 startService path")
require("WindowManager.LayoutParams.TYPE_PHONE" in sleep, "SleepOverlay needs a pre-26 overlay window type")
require("new Notification.Builder(this)" in sleep, "SleepOverlay needs the legacy Notification.Builder constructor")
require("final class Api26" in sleep, "SleepOverlay must isolate API 26 notification calls")

ui = text("app/src/io/freemytv/Ui.java")
require("Build.VERSION.SDK_INT >= 26" in ui, "Ui must guard the variable-font builder on API 26+")
require("final class VariableFont" in ui, "Ui must isolate Typeface.Builder to avoid old-runtime verification failures")

apps = text("app/src/io/freemytv/HomeApps.java")
require("import android.graphics.drawable.AdaptiveIconDrawable;" not in apps, "HomeApps must not link AdaptiveIconDrawable on API 25")
require("Build.VERSION.SDK_INT >= 26 && Api26.isAdaptive(icon)" in apps, "HomeApps must gate adaptive icons on API 26+")
require("final class Api26" in apps, "HomeApps must isolate adaptive-icon calls")

backdrop = text("app/src/io/freemytv/Backdrop.java")
require("Build.VERSION.SDK_INT < 26" in backdrop, "Backdrop needs a software-bitmap fallback before API 26")
require("final class Api26" in backdrop, "Backdrop must isolate hardware-bitmap calls")

watch = text("app/src/io/freemytv/WatchNext.java")
require("Build.VERSION.SDK_INT >= 26" in watch, "WatchNext must be disabled before API 26")
require("final class Api26" in watch, "WatchNext must isolate WatchNextPrograms")

home = text("app/src/io/freemytv/HomeView.java")
require("connectivity.registerDefaultNetworkCallback(networkCallback);" in home, "HomeView needs the API 24 network callback overload")

workflow = text(".github/workflows/android-7.yml")
require("workflow_dispatch" in workflow, "the cloud build must be manually triggerable")
require("actions/upload-artifact" in workflow, "the cloud build must publish the APK")
require("tools/check_api25.py" in workflow, "the cloud build must run the API 25 guards")

if failures:
    print("API 25 compatibility checks FAILED:")
    for failure in failures:
        print(" -", failure)
    raise SystemExit(1)

print(f"API 25 compatibility checks passed ({len(java_files)} Java files).")
