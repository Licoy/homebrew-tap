cask "quosparr" do
  arch arm: "arm64", intel: "x86_64"

  version "1.13.6"
  sha256 arm:   "677f83848b16f422ada0cf2a146cf01de3e213c17e77aba7f0e31f58774aac3b",
         intel: "09190440ef54901c272f3a4bc9ccbb761037901c890d5ab3999f4c689ccea315"

  url "https://github.com/Licoy/Quosparr/releases/download/v#{version}/Quosparr-macos-#{arch}.dmg"
  name "Quosparr"
  desc "Native menu bar monitor for quota, usage, and managed accounts"
  homepage "https://quosparr.com/"

  livecheck do
    url :url
    strategy :github_latest
  end

  auto_updates true
  depends_on macos: :monterey

  app "Quosparr.app"

  uninstall quit: "com.quosparr.app"

  zap trash: [
    "~/.quosparr",
    "~/Library/Application Support/Quosparr",
    "~/Library/Caches/com.quosparr.app",
    "~/Library/Caches/Quosparr",
    "~/Library/HTTPStorages/com.quosparr.app",
    "~/Library/Logs/Quosparr",
    "~/Library/Preferences/com.quosparr.app.plist",
    "~/Library/Saved Application State/com.quosparr.app.savedState",
  ]
end
