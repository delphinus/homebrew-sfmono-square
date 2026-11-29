# typed: strict
# frozen_string_literal: true

# Formula to install the font: SF Mono Square
class SfmonoSquare < Formula
  desc "Square-sized SF Mono + Japanese fonts + nerd-fonts"
  homepage "https://github.com/delphinus/homebrew-sfmono-square"
  url "https://github.com/delphinus/homebrew-sfmono-square/archive/63d3b9c318e1d452d4585620e8d434575f0b728f.tar.gz"
  version "4.0.0-testing"
  sha256 "d330695c81878c9e22844dfd25b78c5af713e25485199166b4205002b26c4500"
  head "https://github.com/delphinus/homebrew-sfmono-square.git"

  depends_on "fontforge" => :build
  depends_on "fonttools" => :build
  depends_on "pod2man" => :build

  # The fonts taken out of the dmg. The dmg is pinned by its own sha256, so
  # these are fixed too, and they are checked to make sure the fonts the build
  # reads are the fonts the dmg carries. See _stage.
  SFMONO_OTFS = {
    "SF-Mono-Light.otf"          => "47e2469a7439209ae3611cc798779c21c9c98ca124022c8976f7d4aa82558431",
    "SF-Mono-LightItalic.otf"    => "c3f6477be40037d59ae73c16dcc592768e09788cc9b7a31d53913aec92da82f7",
    "SF-Mono-Regular.otf"        => "d7186273849a922b3eafbbdd8289d1e708a2c7f7893ec90961d382353c872d49",
    "SF-Mono-RegularItalic.otf"  => "9fe5176e31a1ba9ba685ea3c3fab97f76c51574829bb06f2ab47c561a55dbecc",
    "SF-Mono-Medium.otf"         => "f1826e890cfa89da5a3d0908a0ae6f10656fafe177b4de34317d5a432ffa8e89",
    "SF-Mono-MediumItalic.otf"   => "3b022a1a297f1ac918e1c6fe08b60352e324e65de53549dac04bf0220772cc2e",
    "SF-Mono-Semibold.otf"       => "ed5c7934c102d382ecee3406197ad3c74fbd1ba969d838698b0b74a80ea2021b",
    "SF-Mono-SemiboldItalic.otf" => "5cb2de9ddbdf41faba67d04c76f984db540d05069b41c0f2bb56d5921f82bc81",
    "SF-Mono-Bold.otf"           => "88ba41467bea5c3f29273b6b2f630a95aa03589536de54ef41ac4db250d6a0a3",
    "SF-Mono-BoldItalic.otf"     => "e177ffe6d3a27f513b54fea41a6e76c6c3d4b31a15d982a84bdc1b41972c093c",
    "SF-Mono-Heavy.otf"          => "12f70e641d64625f6ff06ee6e6189527d6931918aa6b17bce09c241e0a2c78e8",
    "SF-Mono-HeavyItalic.otf"    => "a514ed643a34711e8e5f745248dc2fb442b41874f88ba062e5338cc034fd832e",
  }.freeze

  # The first four bytes of a xar archive, which "SF Mono Fonts.pkg" is.
  XAR_MAGIC = "xar!"

  resource "migu1mfonts" do
    output = `#{Utils::Curl.curl_executable} --version`
    curl_name_and_version = output.sub(/^.*?lib(?=curl)/, "").sub(/\s+.*/m, "")
    url "https://github.com/itouhiro/mixfont-mplus-ipa/releases/download/v2020.0307/migu-1m-20200307.zip",
        user_agent: curl_name_and_version
    sha256 "e4806d297e59a7f9c235b0079b2819f44b8620d4365a8955cb612c9ff5809321"
  end

  # The kanji Migu 1M lacks in the BMP are taken from Source Han Sans. See
  # src/cjkfill.py for the weights each of them fills.
  SOURCE_HAN_SANS_OTFS = {
    "SourceHanSans-Normal.otf"  => "2e2875e2028430aaeb4c467a4b2a86ffde774243996556ba0769615caaa4e503",
    "SourceHanSans-Regular.otf" => "6fe3b72967986ccdef600128752d1ade57c13c68129a548cdebe4c7d3c0f8543",
    "SourceHanSans-Medium.otf"  => "377372ded6fd6958c971cc69e8ac5ae2f97140a014f14f3dfc2f281cfb3d2a1b",
    "SourceHanSans-Bold.otf"    => "371a9376a7c4293cfc7dcd9b09ea29084ceb71abea494350b6d3d8825bb71700",
  }.freeze

  SOURCE_HAN_SANS_OTFS.each do |otf, sha256|
    resource otf do
      url "https://github.com/adobe-fonts/source-han-sans/raw/2.005R/OTF/Japanese/#{otf}"
      sha256 sha256
    end
  end

  # The extensions B and later are made into fonts of their own from Plangothic.
  PLANGOTHIC_TTFS = {
    "PlangothicP1-Regular.ttf" => "550b5d0775b15405946b18f4843df439a51e69508d7e6778d94c1f7a53dc5ad6",
    "PlangothicP2-Regular.ttf" => "681933370adfe0fc7253f77735275a82fea09fe4f8adba907bdeb46c110daf8f",
  }.freeze

  PLANGOTHIC_TTFS.each do |ttf, sha256|
    resource ttf do
      url "https://github.com/Fitzgerald-Porthmouth-Koenigsegg/Plangothic_Project/releases/download/V2.9.5795/#{ttf}"
      sha256 sha256
    end
  end

  # NOTE: The dmg is staged as it is. Homebrew opens a dmg by mounting it,
  # which the build sandbox no longer lets through. See _stage.
  resource "sfmono" do
    url "https://developer.apple.com/design/downloads/SF-Mono.dmg", using: :nounzip
    sha256 "6d4a0b78e3aacd06f913f642cead1c7db4af34ed48856d7171a2e0b55d9a7945"
  end

  def install
    _stage
    _compile

    (share / "fonts").install Dir["build/*.otf"]
    (share / "fonts").install Dir["SFMonoSquareExt-*.ttf"]
    # The fonts taken as they are from the others are not installed again.
    sources = SOURCE_HAN_SANS_OTFS.keys + PLANGOTHIC_TTFS.keys
    (share / "fonts/src").install Dir["*.otf"] - sources
    (share / "fonts/src").install Dir["*.ttf"] - sources

    dir = "script/convert_codepoints"
    system "#{formula_opt_bin("pod2man")}/pod2man", "#{dir}/convert_codepoints", "#{dir}/convert_codepoints.1"
    bin.install "#{dir}/convert_codepoints"
    man1.install "#{dir}/convert_codepoints.1"
  end

  def _stage
    resource("migu1mfonts").stage { buildpath.install Dir["*"] }
    (SOURCE_HAN_SANS_OTFS.keys + PLANGOTHIC_TTFS.keys).each do |file|
      resource(file).stage { buildpath.install file }
    end

    resource("sfmono").stage do
      # NOTE: The dmg cannot be mounted. Homebrew denies mach-lookup in the
      # build sandbox since 2026-09-09, so `hdiutil attach` dies with "Device
      # not configured" without the Mach services it needs. `hdiutil convert`
      # only decodes the image, needs none of them and still works, so the
      # image is turned into a plain one and read without a filesystem.
      system "/usr/bin/hdiutil", "convert", "-quiet", "SF-Mono.dmg", "-format", "UDTO", "-o", "raw"
      _carve_pkg Pathname("raw.cdr"), Pathname("SF Mono Fonts.pkg")

      system "/usr/bin/xar", "-xf", "SF Mono Fonts.pkg"
      system "/bin/bash", "-c", "cat SFMonoFonts.pkg/Payload | gunzip -dc | cpio -i"
      SFMONO_OTFS.each do |otf, sha256|
        path = Pathname("Library/Fonts/#{otf}")
        actual = path.sha256
        odie "#{otf} is not the one the dmg carries: #{actual}" if actual != sha256

        buildpath.install path
      end
    end
  end

  # Copies "SF Mono Fonts.pkg" out of a plain disk image, without a filesystem
  # driver. The pkg is the only xar archive on the image, so it is found by its
  # magic, and everything after it is handed to xar, which reads the ranges its
  # own table of contents points at and ignores the rest. A wrong offset or a
  # pkg that is not in one piece does not pass quietly: xar carries a SHA-1 of
  # every file it holds, and the fonts are checked against SFMONO_OTFS as well.
  def _carve_pkg(image, pkg)
    offsets = _xar_offsets(image)
    odie "expected 1 xar archive on the image, found #{offsets.length}" if offsets.length != 1

    image.open("rb") do |src|
      src.seek offsets.fetch(0)
      pkg.open("wb") { |dst| IO.copy_stream(src, dst) }
    end
    image.unlink
  end

  # Where XAR_MAGIC sits in the image. The image is read in chunks, keeping the
  # last 3 bytes of each one so that a magic split across two of them is found.
  def _xar_offsets(image)
    offsets = []
    image.open("rb") do |f|
      base = 0
      tail = +""
      while (buf = f.read(8 * 1024 * 1024))
        window = tail + buf
        pos = 0
        while (i = window.index(XAR_MAGIC, pos))
          offsets << (base - tail.bytesize + i)
          pos = i + 1
        end
        base += buf.bytesize
        tail = window[-(XAR_MAGIC.bytesize - 1)..] || +""
      end
    end
    offsets
  end

  def _compile
    # Uncomment and change this value to enlarge glyphs from Migu1M.
    # See https://github.com/delphinus/homebrew-sfmono-square/issues/9
    # ENV["MIGU1M_SCALE"] = "82"

    # NOTE: fontforge is a C extension and loads only on the Python it was
    # built for, so take the Python from fontforge's own dependency instead of
    # pinning a version here. homebrew-core moves it without notice (3.14 ->
    # 3.15 on 2026-10-14).
    python_dep = Formula["fontforge"].deps.map(&:name).find { |name| name.start_with?("python@") }
    odie "fontforge does not depend on python@3.x" unless python_dep
    python_version = python_dep.delete_prefix("python@")
    python = formula_opt_bin(python_dep) / "python#{python_version}"
    fontforge_lib = Formula["fontforge"].libexec / "lib/python#{python_version}/site-packages"
    # NOTE: fonttools does not always use the same Python as fontforge (it
    # moved to python@3.15 on 2026-10-12, two days before fontforge), so find
    # its site-packages by globbing. fontTools runs on any Python 3 as it
    # falls back to pure Python where the compiled modules do not match.
    fonttools_lib = Dir[Formula["fonttools"].libexec / "lib/python3.*/site-packages"].first

    system python, "-c", <<~PYTHON
      import sys
      sys.path.append('#{buildpath / "src"}')
      sys.path.append('#{fontforge_lib}')
      sys.path.append('#{fonttools_lib}')
      import build
      sys.exit(build.build('#{version}'))
    PYTHON
  end
end
