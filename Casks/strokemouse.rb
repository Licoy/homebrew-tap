cask "strokemouse" do
  arch arm: "arm64", intel: "x86_64"

  version "0.0.43"
  sha256 arm:   "91c407a7b9fb5cd6c66e64cddcdab14a9b3933dcc3be0eb2c0e62af7d0ac9b9f",
         intel: "93bb5d4f780555c6b43cefb9a8a0f436703fccb1c749af465f01fe8118245ee7"

  url "https://github.com/Licoy/StrokeMouse/releases/download/v#{version}/StrokeMouse-macos-#{arch}.dmg"
  name "StrokeMouse"
  desc "Customise mouse and trackpad gestures"
  homepage "https://strokemouse.com/"

  livecheck do
    url :url
    strategy :github_latest
  end

  auto_updates true
  depends_on macos: :sonoma

  app "StrokeMouse.app"

  uninstall quit: "com.strokemouse.app"

  zap trash: [
    "~/Library/Application Support/StrokeMouse",
    "~/Library/Preferences/com.strokemouse.app.plist",
  ]
end
