# Retain browser extension

A tiny Manifest V3 extension that sends the current page to your self-hosted
Retain instance.

## Install (Chrome / Edge / Brave)

1. Open `chrome://extensions`
2. Enable **Developer mode** (top right)
3. Click **Load unpacked** and select this `extension/` folder
4. Click the Retain icon, set your server URL (default `http://localhost:8000`)
5. On any article, click the icon → **Save current page**

## Install (Firefox)

1. Visit `about:debugging#/runtime/this-firefox`
2. Click **Load Temporary Add-on…** and pick `manifest.json` in this folder

The extension only talks to the server URL you configure. No telemetry, no
third-party calls.