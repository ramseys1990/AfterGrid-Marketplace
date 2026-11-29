# M2 content contract — draft v1

The marketplace will recommend useful offline resources using native AfterGrid content tools. It does not host multi-gigabyte files, accept arbitrary download URLs, run package scripts or install a second download service. This contract is an offline source-review format only; the current production catalog and core remain theme-only until a compatible content catalog and admission path are accepted.

## Supported initial acquisition types

| Kind | Category | Mode | Required native module | Meaning |
| --- | --- | --- | --- | --- |
| `kiwix-zim` | knowledge, education | exact | kiwix | One official immutable ZIM archive key, exact byte size, SHA-256 and upstream date. The marketplace and official metalink must agree before acquisition, and downloaded bytes must match before indexing. |
| `protomaps-extract` | maps | preset | maps | Build date, bounded west/south/east/north and max zoom for the existing Protomaps extraction tool. Native estimate, confirmation and generated archive validation required. Not a fixed file or promised byte count. |
| `geofabrik-routing` | routing | preset | routing | One region supported by the core's current Geofabrik downloader. Latest upstream PBF is mutable; native estimate, upstream MD5 integrity check and graph readiness are separate. Not a marketplace SHA-256 verified file. |

Education starts with educational ZIM content, not a fabricated Kolibri download API. Kolibri content remains available through its existing native import path. Additional formats can be proposed after a working vertical slice. No generic URL-based importer or executable metadata.

## Source submission

Exactly one regular UTF-8 `manifest.json` (at most 16 KiB), no symlinks or payload files. Schema: [content-manifest-v1.schema.json](../schemas/content-manifest-v1.schema.json). The manifest contains a stable community ID/version, readable metadata, category, license and attribution, informational HTTPS provenance, region label, ISO 639-3-style language codes (use `und` where no language applies), half-open core compatibility and typed acquisition object.

The informational source URL is never fetched by the validator or treated as download authority. Native provider URL construction remains in core. A region label is discovery metadata, not proof of local coverage. Map preset bounds describe requested extraction only; routing keys identify native source regions, not ready graphs. No package-declared storage location, permissions, scripts, arbitrary options or paths. Presets cannot declare a fixed size or checksum.

Source validation:

```sh
python tools/validate_content.py path/to/submission
python -m unittest discover -s tests -v
```

The schema and semantic validator mirror current supported native parameters, including Kiwix's 512 GiB ceiling, Protomaps bounds/zoom/date limits and seven routing region keys. Reconcile the contract with the actual target core before accepting a package; the target core retains final authority. A syntax-valid license or source URL is not evidence of redistribution permission or accurate content. Review actual upstream license/attribution and source date before publishing. Exact artifact records must be checked against official metadata; fixtures are never publication candidates.

## Next implementation slices

1. Add optional content-specific catalog capability without invalidating the existing theme catalog or M1 clients. Older clients must retain usable theme listings; never publish mixed types into the current v1 index.
2. Admit a selected exact Kiwix package through its existing download queue after current catalog identity, official size/hash, dependency and storage confirmation. Bind reviewed size/hash in the job across resume. Reuse native status/index/remove/restore, do not overwrite existing archives.
3. Route regional presets to existing estimate/review controls. Verify local archive and graph readiness separately; distinguish requested region from verified coverage. No automatic graph activation.
4. Add full-world discovery and accessible region list using existing map assets. Unsupported regions remain visible but unavailable; no fake downloaded coverage. Review actual licensed examples and test offline use/failure/recovery.

This draft does not change the live catalog, core or M2 checklist. No external packages are admitted until client-side validation and native acceptance pass.
