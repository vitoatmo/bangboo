# Bangboo

> A tiny desktop pet for macOS — floating eyes that live on their own and react
> via a local LLM (Ollama). Zero-dependency Python + tkinter.

Bangboo is just a pair of eyes that float on your screen, change expression, and
react — powered by a local LLM when one is available, and perfectly happy without
it. An offline-first AI desktop companion that runs comfortably on 8GB RAM.

Built with plain Python + tkinter, **zero required dependencies**.

![Bangboo icon](assets/icon.png)

## Features

- **Face-only, frameless window** that floats above other windows.
- **11 hand-made eye expressions**: default, senang, ceria, memelas, jahil,
  excited, datar, wink, sedih, marah, mati.
- **Lives on its own** — changes mood autonomously, blinks, and murmurs in
  *bangboo language* with a translation underneath.
- **Local LLM reactions** (optional, via [Ollama](https://ollama.com)) with a
  persona, random impulses, time-of-day awareness, and short-term mood memory
  so reactions form an emotional arc.
- **Needs system** — hunger, boredom, sleepiness, and clinginess rise over time
  and drive behaviour. Click to pet, right-click to feed.
- **Auto-manages the LLM** — starts Ollama when Bangboo opens, stops it when
  Bangboo closes, so RAM stays free.
- **Resizable from any corner**, draggable from anywhere, `Esc` to close.

## Requirements

- macOS (uses a few mac conveniences; core logic is cross-platform).
- Python 3 with tkinter (the python.org build includes it).
- *Optional:* [Ollama](https://ollama.com) for LLM-driven reactions.
- *Optional:* `pyobjc-framework-Cocoa` to swap the Dock icon at runtime,
  `Pillow` to regenerate the icon (see `requirements-optional.txt`).

## Run

```bash
python3 main.py
```

Controls: drag the middle to move, drag a corner to resize, `Esc` or
double-click to close. Single click = pet, right-click = feed.

### Enable LLM reactions (optional)

```bash
# install Ollama, then:
ollama pull gemma2:2b
```

Bangboo will start the Ollama server itself on launch and shut it down on exit.
Without Ollama, it falls back to built-in offline reactions.

## Configuration

Copy `.env.example` to `.env` and adjust. Everything is optional.

| Variable | Default | Purpose |
|---|---|---|
| `BANGBOO_USER` | *(empty)* | Your name, so bangboo can address you |
| `BANGBOO_MODEL` | `gemma2:2b` | Ollama model to use |
| `BANGBOO_OLLAMA_HOST` | `http://localhost:11434` | Ollama server URL |
| `BANGBOO_COLOR` | `#B4D63C` | Eye color |
| `BANGBOO_COLOR_DIM` | `#6f7d33` | Translation text color |
| `BANGBOO_BG` | `#1c1c20` | Face background |

`.env` is git-ignored, so your personalization never gets pushed.

## Build a macOS app

Generate a double-clickable `Bangboo.app` (icon + no Terminal window):

```bash
bash scripts/make_app.sh
```

The `.app` is machine-specific and git-ignored. Drag it to `/Applications`, or
double-click `scripts/bangboo.command` to launch without building anything.

## Project structure

```
main.py               entry point
bangboo/
  config.py           palette, geometry, model, timings (reads .env)
  eyes.py             the 11 eye expressions (drawing asset)
  speak.py            emoji stripping + bangboo language
  brain.py            persona, impulses, LLM, memory, Ollama lifecycle
  needs.py            hunger/boredom/sleep/attention drives
  face.py             tkinter window: move, resize, blink, render
  mac.py              runtime Dock icon (macOS)
assets/               eyes.svg, eyes-demo.html, icon.png
scripts/              launcher + app/icon builders
```

## How it works

Each cycle, Bangboo checks its needs; the most urgent one becomes a *drive*
that shapes the prompt sent to the local LLM. The LLM returns a mood and a short
line, which is rendered as eyes plus a booified murmur. Short-term memory nudges
the emotional flow (e.g. it softens after being angry). If the LLM is
unavailable, offline reactions keep it alive.

## License

MIT — see [LICENSE](LICENSE). Feel free to add your name to the copyright line.
