# Open Questions for Next Iteration

These are the remaining high-impact decisions needed before implementation starts.

1. **Python baseline:** choose `3.10` or `3.11` as minimum supported version.
2. **Ansible fallback behavior:** if requested version install fails, should action fail hard (recommended) or fallback to latest?
3. **Default verbosity:** keep `verbosity=1` or lower to `0` for quieter logs?
4. **Artifact retention target:** recommend 14 days (CI cost friendly) vs 30 days.
5. **Reusable workflow shape:** should user repos prefer reusable workflow by default, with direct action as advanced option?
6. **Inventory checkout strategy:** sparse checkout for large repos needed in v0.1.0 or defer?
7. **Summary redaction list:** define exact sensitive key patterns (`password`, `token`, `secret`, etc.).
8. **Failure mode output:** should parser outputs remain partial when ansible exits early, or fail output generation entirely?
9. **Proxy and CA defaults:** should docs prescribe env vars only, or expose first-class action inputs for all proxy values?
10. **Release cadence:** do you want weekly patch cadence during v0.x stabilization?
