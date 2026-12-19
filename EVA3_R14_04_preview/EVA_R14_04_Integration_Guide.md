# EVA R14.04 — PDF reading comparison

Active product: product-r1404. Backend remains pdf-service-r1304. Active tools: deployment-r1404, acceptance-r1404, integrated-r1404.

Read service reading state. If page, zoom, mode or thumbnails differ, a comparison is staged without changing local reading or enabling writes. Adopt service explicitly replaces reading and clears current search/source. Keep local retains reading, enables verified remote resource paths and acquires the service revision; no write until Save. Cancel clears the stage and revision. Identical reading preserves transient search/source. Local snapshot restore clears the comparison. A read arriving after a local reading change is rejected. Stale or unconfirmed writes require a new read. No automatic merge or queue.

Tests: node product-r1404/test_workspace.cjs; node product-r1404/test_transport.cjs. From each tool directory run python -m unittest -v test_deployment, test_acceptance test_review, or test_integrated respectively. 203 targeted checks: 164 mock/source, 12 transport, 8 integrated, 5 deployment, 14 acceptance. Nine live HTTP client checkpoints within one integrated test, not counted separately. Strict state/API TypeScript check passed. Combined real local HTTP/SQLite restart test passed. Temporary synthetic dist used for test harness, not a product build.

External acceptance: prepare a reviewed real npm lock and build bundle with deployment-r1404/bundle.py. Run integrated-r1404/integrated.py --target windows-x64 --bundle <bundle> --out <new evidence dir> on Windows x64; use kylin-arm64 on the matching Kylin machine. Verify with integrated-r1404/verify_integrated.py. Browser plan updated to compare and adopt reading after restart. 26 planned checkpoints and four captures per target; zero executed this round.

No full historical regression, full React production build, real browser run, production Core/PostgreSQL/S3, or matched native pixel measurement. Historical dependency blockers unresolved. Static previews rendered from mock component trees using fixed geometry and explicit SVG paint fallback; not browser screenshots. No release approval.
