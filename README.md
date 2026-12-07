# Licoy Homebrew Tap

Homebrew casks maintained by Licoy.

## Codex Runway

Install [Codex Runway](https://github.com/Licoy/codex-runway):

```bash
brew install --cask licoy/tap/codex-runway
```

Upgrade through Homebrew:

```bash
brew upgrade --cask --greedy codex-runway
```

Uninstall the app while keeping its data, or add `--zap` to remove Codex Runway data under `~/.codex-runway` as well:

```bash
brew uninstall --cask codex-runway
brew uninstall --cask --zap codex-runway
```

Codex Runway is ad-hoc signed and not notarized. On first launch, macOS may require approval in **System Settings → Privacy & Security**.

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

StrokeMouse is currently self-signed and not notarized. On first launch, macOS may require approval in **System Settings → Privacy & Security**.
