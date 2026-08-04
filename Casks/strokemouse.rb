cask "strokemouse" do
  arch arm: "arm64", intel: "x86_64"

  version "0.0.18"
  sha256 arm:   "c9f567cd66950be4390751f859c96d0ed22b37d8fcf20002a4b1282a70dd2984",
         intel: "e79b54090b95314ac223d3316a45770b7daea6476127b159b7891971b1a011cb"

  url "https://github.com/Licoy/StrokeMouse/releases/download/v#{version}/StrokeMouse-macos-#{arch}.dmg",
      verified: "github.com/Licoy/StrokeMouse/"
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

  caveats <<~EOS
    StrokeMouse is self-signed and not notarized. On first launch, macOS may
    require approval in System Settings > Privacy & Security.
  EOS
end
