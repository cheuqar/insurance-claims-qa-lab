# Browser evidence

The [verified run](verified-both/manifest.json) exposes the case results, browser-visible text and screenshots for both profiles. Each case has a `result.json` linking its checks, evidence filenames, account, URL path, and browser response metadata. The run manifest hashes every included file. The [SUT source checksums](sut-source-sha256.txt) pin the nine application files used for the replay, independently of subsequent documentation or evidence commits.

Two earlier run archives preserve the original output from the first baseline and the first complete baseline/challenge comparison. Extract an archive and open its `manifest.json` first.

- [First baseline run](baseline-first.zip) contains the original baseline browser observations and uncorrected runner labels.
- [First two-profile run](pinned-both.zip) contains the original challenge discovery evidence and its matching baseline.

Published screenshots, browser text and case results retain the bytes captured during the runs. The portable manifests omit host-specific server startup logs and retain their original hashes in `omitted_server_logs_sha256`. The browser response summary is still present in each case result. No persisted claim database is supplied. The replay creates a disposable database per case and derives its inputs from the checked-in materials and documented case data.
