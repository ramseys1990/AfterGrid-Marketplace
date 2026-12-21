# Offline routing package trial

Run **Verify offline routing packages** on GitHub Actions. The job builds a small Liechtenstein graph and a combined North Carolina, South Carolina and Georgia graph. It requires matching Geofabrik snapshots, checks each extract against its provider checksum and checks the merged road references. The source build runs under 4 GiB with swap disabled. The one-day artifact contains tiles, manifests, source checksums and attribution. It is not a public Marketplace package.

Two clean runners receive the same artifact. Each verifies its manifest against a separate digest from the build job, checks each part, and streams ordinary tile files into a temporary directory. They use the v2.0.1 slot selector, keep the old graph during staging, and check directions after activation and after rollback. The service restarts for each switch. Neither receiver builds tiles or needs a PBF.

The reader test uses a separate checkout with one service thread and a 32 MiB cache. Its 512 MiB limit applies to the reader alone. The importer runs on the runner host. No whole-device memory minimum or concurrent-load result follows from this test.

The importer is for private disposable test directories only. Before household use, bind the manifest digest to a reviewed catalog entry, provide durable downloads and attribution, and test the worker's recovery and backup paths. A hosted graph does not establish that the appliance has the original PBF. No production service, release or catalog is changed.
