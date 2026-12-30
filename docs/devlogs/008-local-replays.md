# Replaying an import twice

**2026-12-30 · P3-M01-T003**

The supplied automation assumed a fixed game directory. The local game uses a different volume. The [offline adaptation](../tutorials/local-replays.md) uses the project inbox by default and accepts an existing replay folder explicitly.

On Windows x64, the installed UnRAR 7.23 executable passed Authenticode verification. In a disposable directory RAR created a two-member RAR5 package using `a -cfg- -inul -ma5`. One generated header had a payload of 50,000 deterministic bytes (Python random seed 17) and 26,000 zero bytes. The other used the default test envelope. Both copies matched their inputs. A repeat copied zero and skipped two. A password-protected variant failed with `unsupported_rar`.

The [regression tests](../../tests/acquisition/test_prepare_replays.py) exercise conflicts, malformed members and replay destinations without any native installation. No real match package was supplied. Neither the active game directory nor the private registry received a demo.
