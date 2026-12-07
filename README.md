# Licoy Homebrew Tap

Homebrew casks maintained by Licoy. Releases are checked automatically every 4 hours via GitHub Actions (`.github/workflows/update-casks.yml`).

## Huncrow

Install [Huncrow](https://huncrow.com/) (also links the `huncrow` CLI into your Homebrew `bin` directory):

```bash
brew install --cask licoy/tap/huncrow
```

Upgrade through Homebrew:

```bash
brew upgrade --cask --greedy huncrow
```

Uninstall the app while keeping its settings and state, or add `--zap` to remove Huncrow settings and caches as well:

```bash
brew uninstall --cask huncrow
brew uninstall --cask --zap huncrow
```

Huncrow requires macOS 13 (Ventura) or later, and its releases are signed with an Apple Developer ID and notarized.

## Quosparr

Install [Quosparr](https://quosparr.com/) (formerly Codex Runway; existing `codex-runway` installations migrate via `cask_renames.json`):

```bash
brew install --cask licoy/tap/quosparr
```

Upgrade through Homebrew:

```bash
brew upgrade --cask --greedy quosparr
```

Uninstall the app while keeping its data, or add `--zap` to remove Quosparr data under `~/.quosparr` as well:

```bash
brew uninstall --cask quosparr
brew uninstall --cask --zap quosparr
```

Quosparr requires macOS 12 (Monterey) or later, and its releases are signed with an Apple Developer ID and notarized.

## StrokeMouse

Install [StrokeMouse](https://strokemouse.com/):

```bash
brew install --cask licoy/tap/strokemouse
```

Upgrade through Homebrew:

```bash
brew upgrade --cask --greedy strokemouse
```

Uninstall the app while keeping its settings:

```bash
brew uninstall --cask strokemouse
```

Remove the app and its settings:

```bash
brew uninstall --cask --zap strokemouse
```

StrokeMouse requires macOS 14 (Sonoma) or later, and releases since `0.0.40` are signed with an Apple Developer ID and notarized.
