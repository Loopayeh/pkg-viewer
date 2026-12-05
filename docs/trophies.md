# How the Trophies tab finds the NPWR ID

Every PlayStation trophy set has an ID like `NPWR13863_00`. People often assume PKG Viewer pulls these from the PlayStation Network. It does not — there is no API call, no token, and no login anywhere in this path. The ID comes out of the file you opened.

Line numbers below are from `pkgviewer.py` in v1.20.0.

## Why the ID is needed at all

PS4/PS5 trophy packs (`trophy00.trp`) do not store trophy names in the clear. They hold `TROP*.ESFM` files, which are AES-encrypted `TROP.SFM` XML.

The content key is derived from the trophy set ID:

```
content_key = AES128-CBC(Trophy_Key, IV = 0).encrypt(NPWR13863_00 + null padding)
xml         = AES128-CBC(content_key, IV = first 16 bytes).decrypt(rest)
```

`Trophy_Key` is public (`psdevwiki`), the per-title ID is not stored anywhere in the package. Without the ID there is no key, and without the key there are no trophy names.

## Where the ID comes from, per format

| Format | Where the ID lives | Code |
|---|---|---|
| PS3 package / folder | It is the folder name: `TROPDIR/NPWRxxxxx_00/TROPHY.TRP` | line 2140 |
| PS4 / PS5 `.trp` | Nowhere in the file — derived by trying candidates | line 4959 |
| PS5 `.ucp` | Stored in `tropmeta_*.json` as `trophyNpCommId` | line 5104 |

For PS3 the ID is simply part of the path, so nothing has to be decrypted to read it.

For PS5 `.ucp` archives the metadata is already plain JSON, so the ID is a field lookup.

For `.trp` the ID was stripped from the container, which leaves one option: try them.

## The brute force, step by step

`bruteforce_npid()` in line 4959:

1. Build a candidate: `NPWR%05d_00` for every number from 0 to 99999.
2. Derive the content key for that candidate (one AES-128 block encrypt).
3. Decrypt only the first ciphertext block and check whether the plaintext starts with `<`. Wrong IDs fail here, so the loop stays cheap.
4. On a `<` hit, run the full decrypt from `decrypt_esfm()` (line 4927) and validate: correct PKCS#7 padding, `trophy` present in the XML header, at least 70% printable bytes.
5. Return the ID and the XML.

The whole 0–99999 range costs about 0.7 s on a desktop CPU, and the loop exits at the first match, so a real package is usually done in well under a second. It runs in a background thread, so the window stays responsive.

Since the ID is a constant per title, the result never changes for a given game — cache it and it is a one-time cost.

## Functions involved

| Function | Line | Job |
|---|---|---|
| `_trophy_start` | 7634 | Entry point for the tab; picks the pack and spawns the worker thread |
| `parse_trp` | 4884 | Reads the `.trp` entry table (magic `DCA24D00`) to find the `TROP*.ESFM` blobs |
| `bruteforce_npid` | 4959 | Finds the ID for an ESFM blob |
| `decrypt_esfm` | 4927 | Decrypts and validates one ESFM blob with a known ID |
| `parse_trophy_xml` | 4987 | `TROP.SFM` XML → name, detail, grade, hidden |
| `carve_trp_icons` | 5007 | Pulls the PNG icons and banners out of the same `.trp` by magic |
| `parse_ucp` / `ucp_trophies` | 5043 / 5081 | PS5 `.ucp` container and its JSON metadata |

## Checking it yourself

Extract `trophy00.trp` from a package, then from the repository root:

```bat
python -c "import pkgviewer as P; d=open('trophy00.trp','rb').read(); [print(t['name'], P.bruteforce_npid(d[t['off']:t['off']+t['size']])[0]) for t in P.parse_trp(d) if t['name'].upper().startswith('TROP')]"
```

It prints the file name and the ID it resolved. No network access, no `prod.keys`-style secret, only the `cryptography` package.

## Why not the PSN API

- The unofficial PSN API needs an `NPSSO` cookie plus short-lived access tokens, and the whole surface is undocumented, so it breaks without notice.
- It cannot help with a package that is not on the account: dumps, pre-release builds, and discs that were never registered.
- The only thing it would return is a constant you can compute locally, so a token refresh cycle would be pure overhead.
- Asking the network for a value that is derivable offline also turns a local tool into a tracking surface.

The one place this path does touch the network is medal colour on some PS5 `.ucp` archives, where the JSON omits the grade. That is `fetch_exophase_grades()` (line 5138), and the offline fallback is the ring-colour heuristic in `_ucp_ring()` (line 5191). Neither one is needed to find the ID.
