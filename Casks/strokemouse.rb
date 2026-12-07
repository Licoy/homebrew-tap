cask "strokemouse" do
  arch arm: "arm64", intel: "x86_64"

  version "0.0.42"
  sha256 arm:   "7e4a33497047bce35b78b8b3c30628dbb892acefaeac168e160ddb7e45e9ddb6",
         intel: "439b2d1d5d93026206dbfe1916c45fe105d95bcfc719984864290f8d4036564e"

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
