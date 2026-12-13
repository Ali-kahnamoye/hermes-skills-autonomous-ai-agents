# Windows build chain for Python packages with Rust extensions

Needed for OpenJarvis' `openjarvis-rust` (`rust/crates/openjarvis-python`), and for any other `maturin`-built dependency on this machine.

## 1. MSVC Build Tools (provides `link.exe`)

`winget` needs a console and fails here with `stdin is not a tty`, so use the bootstrapper directly and let UAC prompt the user:

```powershell
Start-Process -FilePath '<path>\vs_buildtools.exe' `
  -ArgumentList '--quiet','--wait','--norestart','--nocache','--add','Microsoft.VisualStudio.Workload.VCTools','--includeRecommended' `
  -Verb RunAs -Wait
```

Download from `https://aka.ms/vs/17/release/vs_buildtools.exe`. Expect several GB and 20–50 min; the install is finished when vswhere reports a path:

```
"C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -find 'VC/Tools/MSVC/**/bin/Host*/**/link.exe'
```

The `setup`/`vs_setup_bootstrapper` processes finishing is not proof — check `vswhere` and `Test-Path 'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools'`.

## 2. Rust via rustup (mirror-tolerant)

`static.rust-lang.org` is unreliable from restricted networks (timeouts / partial downloads). Fetch the bootstrapper from a mirror and point rustup at the same mirror:

```bash
curl -fsSL --max-time 300 -C - -o rustup-init.exe \
  https://mirrors.ustc.edu.cn/rust-static/rustup/dist/x86_64-pc-windows-msvc/rustup-init.exe
export RUSTUP_DIST_SERVER=https://mirrors.ustc.edu.cn/rust-static
export RUSTUP_UPDATE_ROOT=https://mirrors.ustc.edu.cn/rust-static/rustup
./rustup-init.exe -y --default-toolchain stable --profile minimal
```

Installs to `~/.cargo/bin` (no admin). `maturin` will not bootstrap a working toolchain on its own when the linker is missing, so install Rust explicitly.

## 3. Cargo crate mirror (crates.io throttling)

Symptom: `cargo` retries forever with `transfer too slow ... transferred 0 bytes` then `failed to download from https://static.crates.io/crates/...`.

`~/.cargo/config.toml`:

```toml
[source.crates-io]
replace-with = "ustc"

[source.ustc]
registry = "sparse+https://mirrors.ustc.edu.cn/crates.io-index/"

[net]
retry = 10
git-fetch-with-cli = true
```

Pick the mirror by measuring an actual crate download, not the index handshake: the index `config.json` decides where binaries come from. TUNA's index still points `dl` at `static.crates.io` (useless when that host is throttled); USTC serves both index and crate files from its own host.

## 4. Build the extension into the venv

```bash
cd ~/OpenJarvis
export PATH="$HOME/.cargo/bin:$PATH"
./.venv/Scripts/maturin.exe develop --manifest-path rust/crates/openjarvis-python/Cargo.toml
```

`uv sync` installs `maturin` into the venv, so no separate install is needed. A successful run ends with `Installed openjarvis-rust-<ver>`; verify with:

```bash
./.venv/Scripts/python.exe -c "import openjarvis_rust; print(openjarvis_rust.__file__)"
./.venv/Scripts/jarvis.exe doctor | grep -i "Rust extension"   # -> ✓ Rust extension: ready
```

`jarvis memory index <dir>` / `jarvis memory search <query>` only work after this step (they import the BM25 store from the extension).
