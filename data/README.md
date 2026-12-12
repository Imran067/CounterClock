# Local data

The kit does not include Open Bandit Dataset data. Store explicitly acquired real files under `data/raw/obd` and keep their original bytes and license information. See [the OBD protocol](../docs/05_OBD_PROTOCOL.md) for the expected layout, shared item mapping, fixed recommendation position, time windows, and empirical reference interpretation.

Keep derived tables under `data/processed` and caches under `data/cache`; these are ignored by Git. Every processed dataset must have a source/transform manifest and hashes. No data file should be labeled OBD unless it actually comes from the declared real source.

The synthetic generator writes its observations and separate oracle bundle into the selected run directory under `artifacts`, so a simulation can be reproduced from its own manifest. Small educational fixtures remain in `fixtures` and must not be presented as experiments.
