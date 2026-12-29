cask "huncrow" do
  arch arm: "arm64", intel: "amd64"

  version "0.16.0"
  sha256 arm:   "51fcaaba6f282ada7d5fb94faec0c51c050cc467b67e6315990591faacb24b79",
         intel: "5b9338213c1d6bcd43a6341c0879961fa6bb99d6b04d0d60df9f1ed4dd01b749"

  url "https://github.com/Licoy/huncrow/releases/download/v#{version}/huncrow-#{version}-#{arch}.dmg"
  name "Huncrow"
  desc "Fast, lightweight native code editor"
  homepage "https://huncrow.com/"

  livecheck do
    url :url
    strategy :github_latest
  end

  auto_updates true
  depends_on macos: :ventura

  app "Huncrow.app"
  binary "#{appdir}/Huncrow.app/Contents/MacOS/Huncrow", target: "huncrow"

  uninstall quit: "com.huncrow.app"

  zap trash: [
    "~/Library/Application Support/Huncrow",
    "~/Library/Caches/com.huncrow.app",
    "~/Library/Caches/Huncrow",
    "~/Library/HTTPStorages/com.huncrow.app",
    "~/Library/Logs/Huncrow",
    "~/Library/Preferences/com.huncrow.app.plist",
    "~/Library/Saved Application State/com.huncrow.app.savedState",
  ]
end
