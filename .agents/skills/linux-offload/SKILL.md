---
name: linux-offload
description: >-
  Offload all Rust workloads and all Linux-testable checks (Python, Node/TypeScript/pnpm/Vitest/ESLint,
  architecture validation, static site builds, and portable repo gates) from macOS (floor-mac) to
  linux-opt-host over Rex ($UNPOLAR_LINUX_HOST), keeping only Apple-native work on Mac (ADR-0100).
---

# Linux Offload via Rex (`ADR-0100`)

Use this skill whenever running Rust commands or Linux-testable checks from
macOS (`floor-mac`) so `floor-mac` stays reserved exclusively for Apple-native
work (`xcodebuild`, Apple Swift/iOS/macOS SDKs, Safari extensions, Metal,
Simulator, physical `floor-mobile` devices, and Apple signing).

## Prerequisites

- On macOS, set the target Rex host outside git (for example in `~/.zshenv`):
  ```sh
  export UNPOLAR_LINUX_HOST="<rex-host-label>"
  ```
- Verify Rex reachability and remote toolchain availability:
  ```sh
  python3 .agents/skills/linux-offload/scripts/rex_offload.py --check
  ```
- Before running Apple-native builds/tests on macOS (`floor-mac`), run the
  local no-Rust + disk-space preflight (auto-prunes `> 12h` stale caches/builds
  when free space is `< 15 GiB`, fails closed if local Rust is installed or if
  free space remains `< 5 GiB`):
  ```sh
  python3 .agents/skills/linux-offload/scripts/rex_offload.py --mac-preflight
  ```

## Usage

Heavy Linux-testable `Makefile` targets (`make check`, `make check-fast-portable`,
`make check-ts`, `make check-all-portable`, `make test`) auto-offload on macOS
whenever `UNPOLAR_LINUX_HOST` is set (set `UNPOLAR_LOCAL_ONLY=1` only as an
offline emergency override). You can also invoke the helper directly:

```sh
python3 .agents/skills/linux-offload/scripts/rex_offload.py -- make check-local
python3 .agents/skills/linux-offload/scripts/rex_offload.py --repo-dir ../unpolar-inference -- make check-fast-portable-local
python3 .agents/skills/linux-offload/scripts/rex_offload.py --repo-dir ../unpolar-inference -- cargo test --workspace
python3 .agents/skills/linux-offload/scripts/rex_offload.py --repo-dir ../unpolar-sites -- pnpm test
```

Repository `Makefile` convenience targets wrap the same helper (`tools/rex-offload`):

- `unpolar-architecture`: `make offload-check`, `make offload-cmd CMD="..."`
- `unpolar-inference`: `make offload-fast`, `make offload-rust CMD="cargo ..."`, `make offload-cmd CMD="..."`
- `unpolar`: `make offload-ts`, `make offload-python`, `make offload-cmd CMD="..."`
- `unpolar-sites`: `make offload-fast`, `make offload-check`, `make offload-cmd CMD="..."`
- `unpolar-performance`: `make offload-build`, `make offload-check`, `make offload-cmd CMD="..."`
- `unpolar-website`: `make offload-check`, `make offload-test`, `make offload-cmd CMD="..."`

## Behavior Guarantees

1. **Direct local run on Linux:** When already executing on Linux, the script
   runs the command directly in the current repository without a Rex hop
   (unless `--force-remote` is passed).
2. **Fail-closed host resolution:** On macOS, missing `UNPOLAR_LINUX_HOST` (and
   no `--host`), unreachable Rex host, or failed sync fails loudly with a
   non-zero exit code. No private hostnames are hardcoded in git (`HYG-01`).
3. **Exact workspace fidelity with warm caches and hard post-sync verification:**
   Syncs local `HEAD` (via minimal `git bundle`) and dirty working-tree delta
   (`tar.gz` + deleted-file manifest) over `rex cp` into an `flock`-serialized
   cache directory (`$HOME/.cache/unpolar-offload/<repo>`) on `linux-opt-host`,
   preserving warm `target/`, `node_modules/`, `.venv/`, and `.pytest_cache/`
   without mutating `$HOME/repos/<repo>`. Before executing the remote command,
   a fail-closed post-sync verifier checks `sync_manifest.json` on the remote
   host: exact `HEAD` commit SHA, SHA-256 + executable bit of every synced
   regular file, symlink target SHA-256, absence of deleted paths (including
   file-to-directory replacements), and zero unexpected dirty/untracked paths.
4. **Clean teardown:** Returns the exact untruncated remote output and exit
   code and always closes its temporary Rex window and staging directory.
