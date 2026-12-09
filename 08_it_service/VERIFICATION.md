# Verification scope

The local SQLite suite passed 16 tests. Seven canonical API examples matched their intended route, source category and expected text. The 100 scenario snapshots replayed successfully against the same calculation implementation. The explorer includes 20 recorded HTTP scenarios and two guided chapters, totaling 424 steps. A JavaScript rendering harness checked that every step selects a diagram node and highlights source lines.

The Next.js production export was built once for the shared interface. Each folder includes its own copy and reads its project configuration from the local gateway. API tests used in-process transport with a Windows test loop adaptation. Live browser connectivity, Docker, PostgreSQL and optional remote providers were not verified for this release. No real external actions are connected. The reference pages and examples are synthetic. Do not use the outputs for real decisions.
