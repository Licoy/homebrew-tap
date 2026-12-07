cask "quosparr" do
  arch arm: "arm64", intel: "x86_64"

  version "1.13.5"
  sha256 arm:   "b22d80dcb64cb57217a0a404770238403daa8ccb84ca8fb8a6e78d751d039203",
         intel: "dc521ce1085bbe993072e8f69af39d904dc58209d59c24c5629792bcf9a37fdf"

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
