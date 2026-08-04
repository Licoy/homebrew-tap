cask "codex-runway" do
  arch arm: "arm64", intel: "x86_64"

  version "0.0.40"
  sha256 arm:   "3d518faac082ad97fdccca6301253ef0d9d0a40d2d846e55632a009d8ae52310",
         intel: "abb52496365c4b03c0502c35e81884da3466ada0d8f4bedf38a8f8f0865a2cbf"

  url "https://github.com/Licoy/codex-runway/releases/download/v#{version}/CodexRunway-macos-#{arch}.dmg",
      verified: "github.com/Licoy/codex-runway/"
  name "Codex Runway"
  desc "Track Codex and Grok quota, usage, and accounts from the menu bar"
  homepage "https://github.com/Licoy/codex-runway"

  livecheck do
    url :url
    strategy :github_latest
  end

  auto_updates true
  depends_on macos: :monterey

  app "CodexRunway.app"

  uninstall quit: "com.github.codex-runway"

  zap trash: [
    "~/.codex-runway",
    "~/Library/Application Support/Codex Runway",
    "~/Library/Preferences/com.github.codex-runway.plist",
  ]

  caveats <<~EOS
    Codex Runway is ad-hoc signed and not notarized. On first launch, macOS may
    require approval in System Settings > Privacy & Security.
  EOS
end
