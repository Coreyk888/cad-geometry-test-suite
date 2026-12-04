# Contributing fixtures

Open an issue or pull request with a single geometry case and its intended use. Use the generator and include the source geometry, units, expected values derived independently, tolerance, and any parser-specific behavior. Add an assertion that reopens the written file and fails if the intended feature is lost.

Contribute only files you authored or can redistribute under this repository's license. Exclude customer drawings, personal details, and production data. For third-party reference fixtures, link to their original distribution and explain their license separately. Run the validation command in the README before submitting.

For an additional case, document the exact input conditions, an independent geometric or structural derivation, the units and tolerance, the byte hash, and the source and redistribution license in `fixtures/manifest.json`. Add an executable check and explain why its coverage is distinct. Keep customer drawings and files without clear redistribution permission out of the repository.
