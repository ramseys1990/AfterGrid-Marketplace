# Geographic discovery snapshots

This directory contains a data-only snapshot of the official public Geofabrik geographic index, including original geographic boundaries and approved PBF discovery paths. It does not contain routing datasets or map tiles.

Source: https://download.geofabrik.de/index-v1.json
Technical details: https://download.geofabrik.de/technical.html
Clipping polygons: https://github.com/geofabrik/polygons_download.geofabrik.de

Data and polygons: © Geofabrik GmbH and OpenStreetMap contributors; ODbL 1.0 for OpenStreetMap-derived database data and its applicable produced works. See https://www.openstreetmap.org/copyright and https://opendatacommons.org/licenses/odbl/1-0/. The repository's MIT code license does not replace source-data rights. The snapshot removes nonessential metadata; exact official geometry is retained.

Weekly/manual refresh fetches the official public index using a pinned reviewed Core validator, validates the compact result again and proposes changed bytes in a pull request. Publication requires review; if network access or GitHub PR permission fails, the last published snapshot remains untouched. The artifact can be reviewed and published manually. No snapshot exists until the first successful data PR is merged. Clients must verify the manifest digest, size, retrieval date and native geographic validation at a single resolved Marketplace commit. A snapshot is discovery metadata only: native routing metadata and publisher checksums are still fetched directly from Geofabrik on explicit acquisition.
