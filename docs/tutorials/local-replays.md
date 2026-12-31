# Prepare a local replay package

Use [the project development profile](local-setup.md) with a trusted local DEM, classic ZIP or supported RAR5 file. Confirm [permission](source-review.md) to copy, inspect and store each package at the intended destination. Preserve the original package and its private provenance. This command never opens a browser, contacts a provider, launches CS2 or registers a source.

In PowerShell from the repository root, replace the example file with your actual package. List more local files as additional arguments. The default destination is `demos/inbox`.

```powershell
.\.venv\Scripts\python.exe -B scripts/prepare_replays.py ".\demos\packages\match.rar"
```

To copy to the game instead, use the existing replay directory on the project volume. A placeholder or missing directory fails closed.

```powershell
$destination = Read-Host "Full path to your existing csgo\replays folder"
.\.venv\Scripts\python.exe -B scripts/prepare_replays.py ".\demos\packages\match.zip" --replays $destination
```

## What gets copied

The [reader](../../src/synapse/acquisition/adapters/replays.py) streams into temporary files. It checks lengths, archive CRCs, the Source 2 header and a SHA-256 reread before publishing any member of that package. It names each copy `synapse-<sha256>.dem`. Verified duplicates are skipped. A conflicting destination fails without replacement. Rerun after an interrupted copy to finish any remaining members. Keep the originals. Confirmed copies are preserved across retries.

- Classic ZIP uses the [intake bounds](demo-intake.md). Use demo-only packages. A rejected member can prevent the whole package from being copied.
- RAR requires the separately installed, hash-checked Windows x64 UnRAR 7.23 reader. The script supports English technical listings for simple, single-volume, unencrypted RAR5 archives with flat ASCII DEM names, CRC32 and dictionaries up to 256 MiB. Unsupported formats and reader changes stop processing. No native code is bundled.
- Limits include 2 GiB per archive, 1.5 GiB per member, 128 members, 100× expansion, 4 GiB per package output and a 180-second processing budget checked between blocks. Use trusted packages only. A separate process does not sandbox native code.

After copying into the inbox, follow [local intake](demo-intake.md) and retain separate decisions for analysis and training. Real replay playback and gameplay validity are unverified.
