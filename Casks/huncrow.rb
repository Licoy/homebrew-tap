cask "huncrow" do
  arch arm: "arm64", intel: "amd64"

  version "0.11.0"
  sha256 arm:   "afc49942353a76bbda7a6aa563dfa59082ea540cac819bafe30c80f4fdb5b038",
         intel: "65f8df0011e5eaecbeab7be1984cba4adef3af1727784a98796d09991f429171"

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
