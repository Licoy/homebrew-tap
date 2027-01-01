cask "quosparr" do
  arch arm: "arm64", intel: "x86_64"

  version "1.13.10"
  sha256 arm:   "f24aa5a56d82168027992b186ae4667947321499c9c0d9be30a965a6e6691d34",
         intel: "a0210b817d7460eb84b4eeba178a5f8ceba843f7e0d8c41d1a9c99f15bdb5c87"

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
