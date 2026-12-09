# Kitten TTS

Local text-to-speech for Home Assistant using [KittenTTS](https://github.com/KittenML/KittenTTS).
It runs on the CPU and talks to Home Assistant over the Wyoming protocol.

## Setup

1. Start the app. The first start downloads the model (about 80 MB for Mini).
2. Home Assistant finds it on its own: look under **Settings → Devices & services** for a discovered
   **Wyoming Protocol** device and click **Add**. If it doesn't show up, add the Wyoming Protocol
   integration by hand. Use this app's hostname (it looks like `xxxxxxxx-kitten-tts`) and port `10210`.
3. Pick **kitten-tts** as the voice wherever you choose a text-to-speech engine.

## Options

| Option | What it does |
|---|---|
| `model` | `kitten-tts-mini-0.8` sounds best. `micro` and `nano-0.8-int8` are smaller and faster. |
| `voice` | Default voice: Bella, Jasper, Luna, Bruno, Rosie, Hugo, Kiki or Leo. |
| `speed` | 0.5 to 2.0. 1.0 is normal speed. |

Restart the app after changing an option. Saved announcements stay in the old voice until you run
the **tts.clear_cache** action in Home Assistant.

English only.
