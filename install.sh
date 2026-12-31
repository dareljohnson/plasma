#!/bin/sh
# Per-user installer for Plasma on macOS (15+, arm64 or Intel x64) and Linux (x64, arm64).
#
# Downloads plasma-<ver>-<target>.tar.gz and SHA256SUMS.txt from GitHub Releases, verifies the
# SHA-256 fail-closed, installs under <root>/<ver>/plasma with a ~/.local/bin/plasma symlink,
# creates a launcher with the Plasma icon (Linux: ~/.local/share/applications/plasma.desktop;
# macOS: ~/Applications/Plasma.app), and (unless --no-modify-path) writes one managed block into
# the user's shell rc file:
#   # >>> plasma >>>  ... export PLASMA_HOME=...; PATH includes ~/.local/bin ... # <<< plasma <<<
# Re-running is safe (the block and the launcher are replaced, never duplicated).
set -eu

say() { printf '%s\n' "$*"; }
die() { printf 'plasma-install: %s\n' "$*" >&2; exit 1; }

usage() {
    cat <<'EOF'
usage: install.sh [options]
  --version VER        Release version X.Y.Z (default: PLASMA_VERSION or "latest")
  --repo OWNER/REPO    GitHub repository (default: dareljohnson/plasma)
  --root DIR           Install root (default: PLASMA_HOME or $HOME/.local/plasma)
  --archive FILE       Install from a local .tar.gz instead of downloading
  --checksums FILE     Local SHA256SUMS.txt for --archive
  --no-modify-path     Do not write the shell rc block
  --no-launcher        Do not create the desktop launcher (plasma.desktop / Plasma.app)
  --launcher-dir DIR   Create the launcher under DIR instead of the default location
  --force              Install even if this version is already present
  --accept-policies    Accept the Terms of Use, Privacy Policy (incl. GDPR) and Data Usage Policy
                       without prompting (for automated installs)
  -h, --help           Show this help

Before anything is downloaded or installed you are asked to accept the Plasma Terms of Use,
Privacy Policy (incl. GDPR) and Data Usage Policy. Acceptance is recorded locally in
<root>/consent.txt and is never transmitted.
EOF
}

version="${PLASMA_VERSION:-latest}"
repo="dareljohnson/plasma"
root="${PLASMA_HOME:-$HOME/.local/plasma}"
archive=""
checksums=""
modify_path=1
force=0
accept_policies=0
no_launcher=0
launcher_dir=""

while [ $# -gt 0 ]; do
    case "$1" in
        --version) [ $# -ge 2 ] || die "--version needs a value"; version="$2"; shift 2 ;;
        --version=*) version="${1#*=}"; shift ;;
        --repo) [ $# -ge 2 ] || die "--repo needs a value"; repo="$2"; shift 2 ;;
        --root) [ $# -ge 2 ] || die "--root needs a value"; root="$2"; shift 2 ;;
        --archive) [ $# -ge 2 ] || die "--archive needs a value"; archive="$2"; shift 2 ;;
        --checksums) [ $# -ge 2 ] || die "--checksums needs a value"; checksums="$2"; shift 2 ;;
        --no-modify-path) modify_path=0; shift ;;
        --no-launcher) no_launcher=1; shift ;;
        --launcher-dir) [ $# -ge 2 ] || die "--launcher-dir needs a value"; launcher_dir="$2"; shift 2 ;;
        --force) force=1; shift ;;
        --accept-policies) accept_policies=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) die "unknown option: $1 (try --help)" ;;
    esac
done

# --- Policy opt-in: nothing is downloaded or installed until the user accepts.
policy_version="1.0"
say "Plasma asks you to accept its policies before installing:"
say "  Terms of Use:          https://github.com/$repo/blob/main/legal/TERMS_OF_USE.md"
say "  Privacy Policy (GDPR): https://github.com/$repo/blob/main/legal/PRIVACY_POLICY.md"
say "  Data Usage Policy:     https://github.com/$repo/blob/main/legal/DATA_USAGE.md"
say "Plasma runs locally, collects no telemetry, and contacts only the model endpoint and GitHub features you configure."
if [ "$accept_policies" -eq 0 ]; then
    if [ -t 0 ]; then
        printf 'Do you accept the Terms of Use, Privacy Policy (incl. GDPR) and Data Usage Policy? [y/N] '
        reply=""
        read reply || reply=""
        case "$reply" in
            y|Y|yes|YES) accept_policies=1 ;;
        esac
    fi
    [ "$accept_policies" -eq 1 ] || die "policies were not accepted; nothing was installed (re-run interactively or pass --accept-policies)"
fi

# --- host target
os="$(uname -s)"
arch="$(uname -m)"
case "$os" in
    Darwin)
        case "$arch" in
            arm64) target="macos-arm64" ;;
            x86_64|amd64) target="macos-x64" ;;
            *) die "macOS on $arch is not supported (macOS 15+ arm64 or x64 only)" ;;
        esac ;;
    Linux)
        case "$arch" in
            x86_64|amd64) target="linux-x64" ;;
            aarch64|arm64) target="linux-arm64" ;;
            *) die "Linux on $arch is not supported (x64 or arm64 only)" ;;
        esac ;;
    *) die "unsupported OS: $os (Windows: use install.ps1)" ;;
esac

tmp="$(mktemp -d "${TMPDIR:-/tmp}/plasma-install.XXXXXX")"
cleanup() { rm -rf "$tmp"; }
trap cleanup EXIT INT TERM

# --- download or use the local archive
if [ -z "$archive" ]; then
    if ! command -v curl >/dev/null 2>&1 && ! command -v wget >/dev/null 2>&1; then
        die "curl or wget is required"
    fi
    fetch() { # url dest
        if command -v curl >/dev/null 2>&1; then
            curl -fsSL -A plasma-install -o "$2" "$1"
        else
            wget -q -U plasma-install -O "$2" "$1"
        fi
    }
    if [ "$version" = "latest" ]; then
        api="${PLASMA_GITHUB_API:-https://api.github.com}"
        api="${api%/}"
        fetch "$api/repos/$repo/releases/latest" "$tmp/release.json" || die "could not resolve the latest release from $api"
        version="$(sed -n 's/.*"tag_name"[[:space:]]*:[[:space:]]*"v\{0,1\}\([^"]*\)".*/\1/p' "$tmp/release.json" | head -n 1)"
        [ -n "$version" ] || die "could not read tag_name from the latest release"
    fi
    ver="${version#v}"
    asset="plasma-$ver-$target.tar.gz"
    base="https://github.com/$repo/releases/download/v$ver"
    archive="$tmp/$asset"
    fetch "$base/$asset" "$archive" || die "download failed: $base/$asset"
    if [ -z "$checksums" ]; then
        checksums="$tmp/SHA256SUMS.txt"
        fetch "$base/SHA256SUMS.txt" "$checksums" || die "download failed: $base/SHA256SUMS.txt"
    fi
else
    [ -f "$archive" ] || die "archive not found: $archive"
    if [ "$version" = "latest" ] || [ -z "$version" ]; then
        base_name="$(basename "$archive")"
        case "$base_name" in
            plasma-*-"$target".tar.gz) version="${base_name#plasma-}"; version="${version%-"$target".tar.gz}" ;;
            *) die "--version is required with --archive (could not read it from the file name)" ;;
        esac
    fi
    if [ -z "$checksums" ]; then
        checksums="$(dirname "$archive")/SHA256SUMS.txt"
    fi
    [ -f "$checksums" ] || die "checksums file not found: $checksums"
fi

ver="${version#v}"
asset="plasma-$ver-$target.tar.gz"

# --- SHA-256 verification, fail-closed
expected="$(awk -v name="$asset" '{ f=$2; sub(/^\*/, "", f); if (f == name) { print tolower($1); exit } }' "$checksums")"
[ -n "$expected" ] || die "SHA256SUMS.txt has no entry for $asset"
if command -v sha256sum >/dev/null 2>&1; then
    actual="$(sha256sum "$archive" | awk '{ print tolower($1) }')"
elif command -v shasum >/dev/null 2>&1; then
    actual="$(shasum -a 256 "$archive" | awk '{ print tolower($1) }')"
else
    die "sha256sum or shasum is required"
fi
[ "$actual" = "$expected" ] || die "checksum mismatch for $asset (expected $expected, got $actual); nothing was installed"

# --- extract and install
mkdir -p "$tmp/x"
tar -xzf "$archive" -C "$tmp/x" || die "could not extract $asset"
bin="$(find "$tmp/x" -type f -name plasma | head -n 1)"
[ -n "$bin" ] || die "the archive does not contain the plasma binary"
ver_dir="$root/$ver"
mkdir -p "$ver_dir" "$HOME/.local/bin"
if [ "$force" -eq 0 ] && [ -x "$ver_dir/plasma" ]; then
    say "plasma $ver is already installed at $ver_dir (use --force to reinstall)"
fi
cp "$bin" "$ver_dir/plasma"
chmod 755 "$ver_dir/plasma"
link="$HOME/.local/bin/plasma"
ln -sf "$ver_dir/plasma" "$link"
[ -x "$link" ] && "$link" --version >/dev/null || die "the installed binary did not start ($link --version)"
# keep the docs beside the binary when present
for doc in README.md LICENSE; do
    d="$(find "$tmp/x" -type f -name "$doc" | head -n 1)"
    [ -n "$d" ] && cp "$d" "$ver_dir/$doc"
done
if [ -d "$tmp/x/legal" ]; then
    mkdir -p "$ver_dir/legal"
    cp "$tmp/x/legal/"* "$ver_dir/legal/" 2>/dev/null || true
fi
# local record of the policy opt-in (never transmitted)
mkdir -p "$root"
{
    printf 'plasma-policies-version=%s\n' "$policy_version"
    printf 'accepted-at=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    printf 'accepted-via=install.sh\n'
    printf 'accepted-version=%s\n' "$ver"
    printf 'policies=TERMS_OF_USE.md,PRIVACY_POLICY.md,DATA_USAGE.md\n'
} > "$root/consent.txt"

# --- desktop launcher with the Plasma icon (per-user; replaced on every install)
if [ "$no_launcher" -eq 0 ]; then
    if [ "$os" = "Linux" ]; then
        apps_dir="${launcher_dir:-$HOME/.local/share/applications}"
        icons_dir="$HOME/.local/share/icons/hicolor/256x256/apps"
        png="$(find "$tmp/x" -type f -name plasma.png | head -n 1)"
        icon_line="utilities-terminal"
        if [ -n "$png" ]; then
            cp "$png" "$ver_dir/plasma.png"
            if mkdir -p "$icons_dir" 2>/dev/null && cp "$png" "$icons_dir/plasma.png" 2>/dev/null; then
                icon_line="$icons_dir/plasma.png"
            else
                icon_line="$ver_dir/plasma.png"
            fi
        fi
        if mkdir -p "$apps_dir" 2>/dev/null && printf '[Desktop Entry]\nType=Application\nVersion=1.0\nName=Plasma\nComment=Plasma - an AI coding agent harness\nExec="%s"\nIcon=%s\nTerminal=true\nCategories=Development;Utility;\nStartupNotify=false\n' "$link" "$icon_line" > "$apps_dir/plasma.desktop" 2>/dev/null; then
            chmod 644 "$apps_dir/plasma.desktop" 2>/dev/null || true
            if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database "$apps_dir" >/dev/null 2>&1 || true; fi
            say "application launcher: $apps_dir/plasma.desktop"
        else
            say "warning: could not create the application launcher in $apps_dir"
        fi
    elif [ "$os" = "Darwin" ]; then
        app_root="${launcher_dir:-$HOME/Applications}"
        app_dir="$app_root/Plasma.app"
        if mkdir -p "$app_dir/Contents/MacOS" "$app_dir/Contents/Resources" 2>/dev/null; then
            icns="$(find "$tmp/x" -type f -name plasma.icns | head -n 1)"
            if [ -n "$icns" ]; then cp "$icns" "$app_dir/Contents/Resources/Plasma.icns"; fi
            cat > "$app_dir/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>CFBundleName</key>
	<string>Plasma</string>
	<key>CFBundleDisplayName</key>
	<string>Plasma</string>
	<key>CFBundleIdentifier</key>
	<string>com.dareljohnson.plasma</string>
	<key>CFBundleVersion</key>
	<string>${ver}</string>
	<key>CFBundleShortVersionString</key>
	<string>${ver}</string>
	<key>CFBundlePackageType</key>
	<string>APPL</string>
	<key>CFBundleExecutable</key>
	<string>Plasma</string>
	<key>CFBundleIconFile</key>
	<string>Plasma.icns</string>
	<key>NSHighResolutionCapable</key>
	<true/>
</dict>
</plist>
PLIST
            cat > "$app_dir/Contents/MacOS/Plasma" <<'LAUNCHER'
#!/bin/sh
# Opens Plasma in a new Terminal window: the TUI needs a terminal.
exec /usr/bin/open -a Terminal "$HOME/.local/bin/plasma"
LAUNCHER
            chmod 755 "$app_dir/Contents/MacOS/Plasma"
            touch "$app_dir" 2>/dev/null || true
            say "application: $app_dir"
        else
            say "warning: could not create the Plasma application in $app_root"
        fi
    fi
fi

# --- shell environment: one managed block, idempotent
if [ "$modify_path" -eq 1 ]; then
    begin="# >>> plasma >>>"
    end="# <<< plasma <<<"
    block="$begin
export PLASMA_HOME=\"$root\"
case \":\$PATH:\" in *\":\$HOME/.local/bin:\"*) ;; *) export PATH=\"\$HOME/.local/bin:\$PATH\" ;; esac
$end"
    rc=""
    if [ -f "$HOME/.zshrc" ]; then rc="$HOME/.zshrc"; fi
    if [ -f "$HOME/.bashrc" ]; then rc="${rc:-$HOME/.bashrc}"; fi
    [ -n "$rc" ] || rc="$HOME/.profile"
    if [ -f "$rc" ] && grep -q "^$begin\$" "$rc"; then
        # replace the existing block in place
        awk -v b="$begin" -v e="$end" -v blk="$block" '
            $0 == b { print blk; skip = 1; next }
            skip && $0 == e { skip = 0; next }
            skip { next }
            { print }' "$rc" > "$rc.plasma-tmp" && mv "$rc.plasma-tmp" "$rc"
    else
        printf '\n%s\n' "$block" >> "$rc"
    fi
    say "PLASMA_HOME=$root and ~/.local/bin on PATH exported in $rc (open a new shell)"
else
    say "environment not changed (--no-modify-path); add ~/.local/bin to PATH and set PLASMA_HOME=$root"
fi

say "plasma $ver installed: $ver_dir/plasma (command: $link)"
say "Alpha: Plasma is alpha software - use with caution; features and behaviour may change or break between releases."
