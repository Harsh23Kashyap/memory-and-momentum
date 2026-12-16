# Memory and Momentum

A bounded transfer study inspired by Erev, Cohen & Yakobi (2022), *On the descriptive value of the reliance on small-samples assumption*. Paper: https://sjdm.org/~baron/journal/21/210226b/jdm210226b.html

Actual released second-experiment observations:161people,322conditions,31,878held-out choices. An exact k=1 sampling model plus explicit repetition beats the same fixed-k baseline for127people,ties11,loses23. Mean participant log-score change+79.777989nats,95%participant-bootstrapCI[67.723768,91.987991]. This does not reproduce the paper's complete model comparison or establish a cognitive mechanism. Repetition is established prior modeling practice, not claimed novel.

Live application: https://harsh23kashyap.github.io/memory-and-momentum/

## Reproduce

Python3, standard library only. No paid service or training needed.

1. Download the paper-linked original archive: https://journal.sjdm.org/18/18722/data-and-code.zip . SHA256 is recorded in STUDY_FREEZE.json. The paper is CC-BY4.0; the archive has no license file. Original code/data are not bundled here. Respect the source terms; retain attribution.
2. For an execution checkout, make sources/released/, put the archive at sources/data-and-code.zip and extract its four files into sources/released/. Do not publish its participant/session/demographic metadata. Saved outputs here use only numbered aliases and derived decisions/probabilities.
3. The exact original frozen-input set is listed in STUDY_FREEZE.json; original HTML can be acquired from the paper URL. The private first execution retained original source bytes. To perform a fresh run, use a separate checkout with no first-results directory, then `python3 study/collect.py`. Never overwrite first results to refresh the site.
4. `python3 study/validate.py` independently reconstructs distributions, exhaustively reselects322transferredfits and checks every held-out probability. It requires the complete frozen input set and generated predictions.json. Existing source-reader extraction files listed in the freeze are provenance; acquisition scripts may differ, so compare bytes and do not silently alter the seal.
5. Public checks: `python3 scripts/check_saved.py`, `node --check site/app.js`, `python3 scripts/build_site.py`.
6. Serve `_site` with `python3 -m http.server 4746 --directory _site`.

first-results/ contains original aggregate/participant/fit JSON. site/people/ contains all322condition projections,198scoredrows per alias. The original full predictions are represented without raw identifier fields across those161files. Public runtime allowlist excludes methodology, tests, local QA and original metadata.

Conditional predictions use actual earlier choices and full-feedback outcomes. The exploratory control changes only displayed probabilities, not the registered results. No tax policy or person-level psychological diagnosis follows. Protocol, first findings and independent checks are retained, including narrower initial audit scope.

Independent study by Harsh Kashyap. No affiliation or endorsement by the paper's authors. Necessary third-party research attribution retained.
