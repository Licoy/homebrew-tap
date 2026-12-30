cask "quosparr" do
  arch arm: "arm64", intel: "x86_64"

  version "1.13.9"
  sha256 arm:   "5e1155b90b5ce5097de2c20eb5d28bf1fbbf6f8a16e9d085bb0d8e149b3b49a8",
         intel: "cbd95c6c29d955344ddaebc5f19fc7a50e428612d93c531917b178b96f4bec57"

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
