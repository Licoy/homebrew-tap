cask "quosparr" do
  arch arm: "arm64", intel: "x86_64"

  version "1.13.7"
  sha256 arm:   "48951c56da239d910aad9b8a8839f0dba60814bb180bb694689ade3784b7ceb1",
         intel: "3bd92b91825c4ea4e97361a55ecb5e774eaac2e220d3e0e7e0792e8908d8d256"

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
