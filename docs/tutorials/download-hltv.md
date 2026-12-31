# Receive an approved demo package

The [download script](../../scripts/download_hltv.py) handles one provider-approved direct link in the project development environment. It runs outside the console. The default is a local URL format check.

**Current limit** · The [HLTV robots policy](https://www.hltv.org/robots.txt) checked on 2026-12-30 excluded the filtered results URL and standard demo download path. The script stops on a disallowed path. It does not search results or select matches. Request an approved delivery URL from the provider. If the grant permits manual transfer, keep the original in the private `demos/packages` directory.

## Run from the repository root

1. Follow the [source checklist](source-review.md). Verify the exact package, automated transfer permission, storage, retention and any expiry. Keep the written decision privately under a random 32-character lowercase hexadecimal reference. A reference identifies your record. The script cannot authenticate it.
2. Check a direct link offline. Paste it at the hidden prompt. Avoid putting signed URLs in shell history.

```powershell
.\.venv\Scripts\python.exe -B scripts/download_hltv.py
```

3. For a permitted transfer only, supply the actual private evidence reference. The download flag confirms the review for this link.

```powershell
$evidence = Read-Host "Reference for the written download permission"
.\.venv\Scripts\python.exe -B scripts/download_hltv.py --download --evidence $evidence
```

4. The script prints the package location, SHA-256 and byte count. Each successful transfer creates a fresh folder under `demos/packages` with a private receipt. Compare the digest with the provider's value if available. Magic bytes and a read-back checksum alone cannot certify the contents.
5. Review before copying a permitted DEM or ZIP to `demos/inbox` for [local intake](demo-intake.md). The downloader leaves RAR unopened. A [separate local command](local-replays.md) supports a restricted RAR5 profile. Intake, gameplay analysis, training and disclosure are separate decisions.

## Limits and recovery

The [adapter](../../src/synapse/acquisition/adapters/hltv.py) checks HTTPS hosts and robots rules before each request, including up to three redirects. It accepts the apex HLTV domain and the www, demo, demos and static subdomains. Rules are conservative. A blocked prefix wins even when a narrower allow exists. Missing or unreadable policy, challenges, non-200 responses, unknown lengths, excessive sizes and encoded responses stop the transfer. No cookies, login automation or challenge handling.

The limit is 2 GiB per package and 1.5 GiB for raw DEM. A disk reservation precedes streaming in blocks up to 1 MiB. The socket timeout is 15 seconds. The 180-second budget is checked between requests and reads. Cancel with Ctrl+C. After a handled interruption, retry from byte zero with current authorization. After a hard process exit inspect the private partial and reservation before recovery. No transfer has been verified against a live file.

Run the [offline HTTP tests](../../tests/acquisition/test_download.py) with `.\.venv\Scripts\python.exe -B -m pytest -q tests/acquisition/test_download.py`.
