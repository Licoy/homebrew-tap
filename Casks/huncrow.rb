cask "huncrow" do
  arch arm: "arm64", intel: "amd64"

  version "0.9.0"
  sha256 arm:   "69ddd754055ed54baa29b9ca7efaf72aa6a795d7780d65d4d1407bc7c7163e59",
         intel: "76a76c17648d3f77d63ecb792773fc9b2af08af1b57af074da41057020d5be07"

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
