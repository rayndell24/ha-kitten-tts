# Kitten TTS for Home Assistant

A Home Assistant app that runs [KittenTTS](https://github.com/KittenML/KittenTTS) on your Home Assistant
box (CPU only) and gives Home Assistant a local, English text-to-speech voice over the Wyoming protocol.

> [!NOTE]
> **Disclaimer:** This app was built entirely by [Claude Code](https://claude.com/claude-code), Anthropic's
> AI coding assistant, and is maintained for my own personal use. It is not affiliated with or endorsed
> by KittenML, Home Assistant or Anthropic. It is shared as-is, with no warranty or support; use it at
> your own risk.

## Install

1. In Home Assistant, go to **Settings → Apps → App store**, open the **⋮** menu, choose **Repositories**,
   and add this repository's address: `https://github.com/rayndell24/ha-kitten-tts`
2. Find **Kitten TTS** in the store, click **Install**, then **Start**.
3. Go to **Settings → Devices & services**. A discovered **Wyoming Protocol** device appears; click **Add**.
4. Choose **kitten-tts** as the voice in your automations (`tts.kitten_tts`).

Options (model, voice, speed) are on the app's **Configuration** tab. See [kitten_tts/DOCS.md](kitten_tts/DOCS.md).

## How updates work

You don't need to edit version numbers or run anything by hand.

1. **Dependabot** checks once a week for new versions of the Python packages (KittenTTS, ONNX Runtime,
   Wyoming, ...), and once a month for the Python base image and GitHub Actions. When it finds one,
   it opens a pull request.
2. The **Check** workflow builds the app on that pull request and makes it speak a test sentence.
   A green check mark means the update works.
3. You click **Merge** on the pull request.
4. The **Release** workflow builds and tests again, raises the version number (for example 1.0.0 → 1.0.1),
   adds a line to the changelog, and publishes a GitHub release.
5. Home Assistant shows **Update available** for Kitten TTS (within a few hours, or right away if you
   click **Check for updates** in the app store). Click **Update**. Your options and downloaded model are kept.

If a check fails (red ✗), don't merge. Close the pull request; Dependabot will try again with the next version.

## Making your own change

Edit any file in `kitten_tts/` on GitHub (the pencil icon) and commit to `main`. The Release workflow
publishes it as the next version automatically. Leave `version:` in `config.yaml` alone; the workflow
handles it.

For a bigger version jump, use **Actions → Release → Run workflow** and pick `minor` or `major`.

## Going back to an earlier version

In Home Assistant, a **full or partial backup** taken before an update can restore the app.
On GitHub, every release is tagged (`v1.0.0`, `v1.0.1`, ...), so you can see exactly what changed.

## Files

| Path | What it is |
|---|---|
| `repository.yaml` | Tells Home Assistant this is an app repository. |
| `kitten_tts/config.yaml` | App name, version, options. |
| `kitten_tts/Dockerfile` | How the app container is built. |
| `kitten_tts/requirements*.txt` | Pinned Python packages (updated by Dependabot). |
| `kitten_tts/server.py` | The Wyoming server that turns text into speech. |
| `kitten_tts/DOCS.md` | Shown on the app's **Documentation** tab in Home Assistant. |
| `kitten_tts/CHANGELOG.md` | Shown when Home Assistant offers an update. |
| `.github/` | Dependabot settings and the Check and Release workflows. |

## License

This repository's code is MIT licensed. KittenTTS and its model weights carry their own licenses;
see the [KittenTTS repository](https://github.com/KittenML/KittenTTS).
