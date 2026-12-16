cask "huncrow" do
  arch arm: "arm64", intel: "amd64"

  version "0.10.2"
  sha256 arm:   "215b3c8b201b3cb8107d847b5b87b063972f0f92b5c06fc7c3b6e06bf4119f02",
         intel: "8a2764f1264ec901eef485d440fd5602dd757a402b7c1d8ade7c01633d0431cd"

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
