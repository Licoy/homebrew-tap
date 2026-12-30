cask "huncrow" do
  arch arm: "arm64", intel: "amd64"

  version "0.16.1"
  sha256 arm:   "bbb11e2b3af71dbb0767310692807f94158151621c13d07786e711a572fbce64",
         intel: "80c794da3b2a4788ffbe5b95dd6f3b3644632d0870bc64291da557631730dc1d"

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
