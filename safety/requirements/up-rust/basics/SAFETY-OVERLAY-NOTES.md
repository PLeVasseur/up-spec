# O1-C2 safety overlay notes

Option O1-C2: O1-C with the shared `error_model.adoc` failure contract, a leaner §3, and the exact-carry fix for the 32-bit model. It is a candidate. It has no source acceptance and no review verdict.

| Deliverable | Role |
|---|---|
| [basics/uuid.adoc](basics/uuid.adoc) | Neutral UUID chapter (O1-C structure, plainer terms, shared failure contract) |
| [basics/ERROR-MODEL-ADDENDUM.adoc](basics/ERROR-MODEL-ADDENDUM.adoc) | Section to append to `basics/error_model.adoc` after "Local frame refusal and runtime diagnostics" |
| [safety/requirements/up-rust/basics/uuid.adoc](safety/requirements/up-rust/basics/uuid.adoc) | O1-C overlay with an overlay contract matrix at the top and exact carry in place of the 32-bit ban |
| this file | Rationale, the comparison with O1-C1/C3, sibling edits and lineage |

Baselines: O1-C (`o1-v2-options-20261215/o1c-crisp-table-boundary`), O1-B (`o1b-shared-errormodel-inline`, which supplies the shared-contract pattern and the exact-carry text), and the sealed v3 corpus (`stitched-stage5-sealed-v3`, the release baseline for lineage).

## 1. Owner feedback: `UUID` type versus valid uProtocol UUID

Pete found the line between "`UUID` type" and "valid uProtocol UUID" fuzzy. O1-C2 fixes the cause, which was the coined term "UUID candidate", and not the symptom.

| Before (O1-C) | After (O1-C2) |
|---|---|
| "UUID candidate", a coined term for any 128 bits | **128-bit value** (`def~uuid-128-bit-value~1`): any 128 bits, numbered from the most significant, viewed as `msb` and `lsb` |
| "Valid uProtocol UUID" defined on a candidate | **Valid uProtocol UUID** (`def~uuid-valid~1`, unchanged predicate): a 128-bit value with version `7` and variant `0b10` |
| "`UUID` type value ... denotes one UUID candidate" | **`UUID` type** (`req~uuid-type~3`, unchanged duty): the library's type for passing a UUID. One plain sentence in the Overview contrasts the two kinds: a valid-only newtype, every value of which is valid, and a permissive 128-bit container such as a generated protobuf struct, which can also hold values that are not valid. Only the second kind can hand a write an invalid value, which is why the write rules say "whose `UUID` type can hold a value that is not valid" |

The chapter now opens with two sentences that say what a uProtocol UUID is (a 128-bit RFC 9562 UUIDv7: 48-bit Unix millisecond timestamp, version, variant, 74 further bits) and what the chapter covers. A `NOTE` follows straight away: `id`, `requestId` and `ttl` and their rules belong to UAttributes.

The word "candidate" no longer appears anywhere in the neutral chapter (the verifier checks this).

## 2. What is kept from O1-C

- `=== Clock readings`: the four atomic rules (`dsn~uuid-unix-ms~3`, `-required~2`, `-fallback~2`, `-retained~1`) and the Clock Decision Table. The table's column headers now use the defined terms ("Current reading of the attempt", "Latest retained reading of its generator") in place of "sample".
- `=== Issue order`: the continuing logical source (`def~uuid-generator~2`) and the three `SHOULD` items with `dsn,uman` (`dsn~uuid-generator-scope~2`, `dsn~uuid-generator-concurrency~1`, `dsn~uuid-monotonic~3`), all bound to the Language Library.
- The standalone conversion scope note opens `== Representations`. "This section governs" became "This section specifies" (house style).
- Every read and write leaf for success, malformed input and invalid value, with its outcome table.
- The §4 gallery: wrong version, wrong variant, malformed strings, wire encodings, and the generation trace.

## 3. Shared failure contract and the leaner §3

### 3.1 What the addendum defines

| Item | Content |
|---|---|
| `def~operation-failure~1` | An invocation *fails* when it reports failure through the form the caller invoked. It is *required to fail* when a rule requires it to fail |
| `def~recoverable-operation~1` | A form that returns control together with a failure outcome, such as an error value or a failure status, that the caller can distinguish from every success outcome |
| `def~convenience-operation~1` | A form offered in addition to a recoverable one, which the caller selects by name or option in its place, and which reports failure through another channel, such as raising an exception or terminating the program |
| `req~failed-operation-no-output~1` | `MUST NOT`, `impl,utest`. For an invocation that fails or is required to fail, whatever status it reports and in whichever form, nothing reaches the caller or any destination supplied with the invocation. The rule names each kind of output: **a returned value**, **any part of a value such as a prefix of text or of bytes**, **any protobuf message or field of one**, and **any change to an out-parameter, buffer, message or other supplied destination**. The failure report and its diagnostics carry none of it |

O1-B's draft text is refined in three places. The "output" list is explicit, so the rule coins no new term inline. Diagnostics are excluded as a carrier, which closes a loophole where an exception payload could smuggle out a default value. "Explicitly selected" is made concrete as "by name or by option". The worked example shows both forms and says outright that the two rules are tested separately.

### 3.2 Entailment (Charter v3 Part I.4)

Each UUID failure leaf keeps only "*MUST* make ... fail", and its "fail" links `error_model.adoc#def-operation-failure`. The shared `req~failed-operation-no-output~1` supplies non-delivery. Because the shared rule fires on "fails **or is required to fail**, whatever status the invocation reports", the two duties stay independently testable:

| Witness | UUID failure leaf | Shared no-output rule |
|---|---|---|
| Reports failure, buffer still holds `P` | kept | kept |
| Reports failure after writing `0190f0a4` | kept | **broken** |
| Reports success, buffer still holds `P` | **broken** | kept |
| Reports success and writes 36 characters | **broken** | **broken** |

The table appears in prose as `example-uuid-failed-write` in the chapter and as a table in the addendum's example.

### 3.3 What §3 drops

- Six leaves removed: `dsn~uuid-{hex-and-dash,proto,wire}-{read,write}-no-delivery~1`.
- Two local definitions removed: `def~uuid-recoverable-operation~1` and `def~uuid-convenience-operation~1`. They are replaced by links to the shared definitions.
- Reads and writes: the "emits no character / sets no field / emits no byte" cells in the write outcome table, and the "a failed read delivers no `UUID`" sentence, are replaced by one paragraph at the top of `== Representations` (`#uuid-failure-contract`). That paragraph links the shared contract and lists what is not delivered.
- `=== Failure reporting` keeps O1-C's four items (`dsn~uuid-read-recoverable~1`, `dsn~uuid-write-recoverable~1`, `dsn~uuid-recoverable-default~1`, and `dsn~uuid-convenience-ops~1` as the `MAY` exception), now linked to the shared terms.
- The "Valid UUIDv7, end to end" example is folded into the earlier examples. The timestamp decode moved into `example-uuid-bit-layout`. The uppercase form and the `8 → 9` neighbour moved into `example-uuid-hex-and-dash`. Gallery references now point at `example-uuid-hex-and-dash`.

Result: 46 → 38 neutral SIDs, and 741 → 661 lines. The brief's ~540–600 figure was not reached. The difference is mostly the Overview explanation that fixes the fuzziness and the failed-write witness example. Under Charter v3 Part II.6 a count is telemetry only. A reader would lose either the type contrast or the witness that shows the two rules are tested separately, so both were kept.

### 3.4 Authority

The addendum adds a programme-wide rule whose scope covers every Language Library operation, beyond UUID. Its grounds are the O1 stress-audit consensus (B2 and M3 in all three Astra audits) and the owner's O1-C2 design direction. Adopting it needs the four-seat Council under `OWNER-DETERMINATIONS-UNDER-COUNCIL`. No other `error_model.adoc` item changes, and no anchor collides with the sealed file (verified).

## 4. Why the neutral boundary leaks nothing (C1)

- A strict grep for `safety|asil|seooc|rust|up-rust|panic|heap|no_std|abort` (case-insensitive) finds no match in `basics/uuid.adoc` or `basics/ERROR-MODEL-ADDENDUM.adoc`. Neither file links into `safety/`.
- The only new neutral dependency is `basics/uuid.adoc → basics/error_model.adoc`, which is neutral to neutral. The addendum links only `../languages.adoc`.
- The base leaves three genuine freedoms: retain a reading or not, follow or depart from the increase `SHOULD`, and offer convenience operations or not. The overlay fixes each choice for the element in its own items.
- No em dash and no "governed by" appear in either neutral file. BCP 14 keywords appear only inside `req~` and `dsn~` items. Every `MUST` item carries `impl,utest`, every `SHOULD` item `dsn,uman`, and every `MAY` item `uman` (verified).

## 5. Overlay changes

| Change | Location |
|---|---|
| **New `== Overlay contract matrix`** (`#sec-ssr-ids-overlay-contract`, `#tbl-ssr-ids-overlay-matrix`) right after the preamble. Its 15 rows map every neutral rule group and the shared failure contract to Inherited, Exercised, Declined, Strengthened, Stated disposition, Bridged, or One generator per route, naming the overlay items and JC/UF cases. It is navigation only: no `oft-covers`, and import happens through item bodies | Top of file |
| O1-C's in-section disposition table is replaced by a one-line pointer to the matrix, so the two cannot drift apart | `#sec-ssr-ids-joint-conformance` |
| Preamble now links the matrix and `error_model.adoc#sec-operation-failure` | Preamble |
| All O1-C joint-conformance bindings kept: `req~ssr-ids-emitted-timestamp~1`, `-last-good-time-latest-observed~1`, `-emitted-sequence-advance~1`, `-emitted-suffix-distinct~1`, `-setup-clock-range~1`, `-runtime-clock-range~1`, `-generator-scope-stated~1`, `-generator-concurrency-stated~1`, `-monotonic-disposition-stated~1`, and `-conversions-recoverable-only~1` | Joint conformance |
| `req~ssr-ids-conversions-recoverable-only~1` now links the shared `error_model.adoc#def-convenience-operation`. The concept is unchanged, so the SID is kept | Joint conformance |
| JC5 test strengthened. Writes of a permissive value are included, the caller-supplied destination must be unchanged, and the case cites the shared no-output rule | JC5 |
| **Exact carry** (section 6): `req~ssr-ids-seq32-last-good-time-precision~2 → ~3`, plus the rationale, outcome table rows 3 and 4, the code example, SB5 and SBG1 | `#sec-ssr-ids-seq32-bounds` |
| Removed from O1-C: `req~ssr-ids-seq32-not-configured~1`, its JC6 case, and the `#sec-ssr-ids-seq32-exact-carry-exclusion` WARNING. All three were new in O1-C, never sealed | 32-bit section |

Counts: 41 links to 27 distinct anchors in `basics/uuid.adoc`, and 7 links to 5 distinct anchors in `basics/error_model.adoc` (the addendum). All resolve.

## 6. 32-bit model: O1-C2 exact carry versus the O1-C1/C3 exclusion ban

| | O1-C1 / O1-C3 (exclusion ban) | **O1-C2 (exact carry)** |
|---|---|---|
| Defect | `~2` carries `max(0, t_setup_ms + 64·k)` on a failed read: setup `100`, good reading `90`, `k = floor(-10/64) = -1`, so it carries **36 ms**, a time the clock never gave. This contradicts `dsn~uuid-unix-ms-retained~1` | Same defect |
| Remedy | Keeps `~2` unchanged and adds `req~ssr-ids-seq32-not-configured~1` (`MUST NOT` configure a 32-bit sequence generator on a supported profile) plus a WARNING that excludes the model | `~3`: keep the exact `t_last_ms` and carry it on a failed read. Store `k = floor((t_last_ms − t_setup_ms)/64)` only for bucket accounting and saturation. `t_last_ms` lies in bucket `k` by construction, so the bucket budget, saturation guard and refusal order are unchanged, and no lower clamp is needed (`0 ms` → bucket `−2`, `90 ms` → bucket `−1`) |
| Applicability | Excluded by a new normative ban | Still non-applicable on every supported profile, by the sealed rationale (`#sec-ssr-ids-seq32-bounds-rationale`: full-width counter and last good time on all profiles, 32-bit atomic targets included). The sealed text adds: a target that cannot store the exact millisecond cannot adapt the model |
| SIDs | +1 new SID, 0 bumps | 0 new SIDs, 1 bump (`~2 → ~3`) |
| What the model still shows | An illustrative analysis that disagrees with the neutral rule off bucket floors | An illustrative analysis that agrees with the neutral rule in every case. The SB5 revisit now carries `163 ms` (key `0`, still refused on a depleted bucket) |
| Incoming links (`platform/narrowed-windows-and-sets.adoc`, TTL chapters) | Unchanged | Unchanged |

Recommendation: exact carry. It removes the contradiction at its source and adds no normative surface. Supported-profile behaviour is identical under both options.

## 7. Sibling corpus edits

Each edit below is a defect or cohesion gap that O1-C2 exposes or inherits. Each has a home and belongs in the same acceptance batch. They are specified here and not applied, because this deliverable may write only its four files.

### MUST change

| Home | Edit | Why |
|---|---|---|
| `basics/error_model.adoc` | Append `ERROR-MODEL-ADDENDUM.adoc` after `#sec-local-runtime-diagnostics` content. No existing item changes | The chapter's 5 links and the overlay's 7 links target its anchors |
| `up-l1/route-observation/servicing-period-and-ttl-admission.adoc` (informative paragraph after `req~ssr-qos-ttl~1`) | Replace "by up to the time the clock was unreadable" with the carried-sample age, quiet interval included, citing `req~ssr-qos-ttl-not-early~2` | Contradicts the sample-age bound: `1,000 → 61,000 → 61,001` gives a shift of `60,001 ms` after a `1 ms` outage |
| `elements/up-rust/assumptions-of-use/timing-budgets-and-fit.adoc`, `aou~seooc-allow-ttl-early-last-good-time~1` | Same correction in the normative body (`~1 → ~2`) | The integrator budget otherwise understates early expiry |
| `up-l1/bindings/cloudevents.adoc` | Keep `#req-uuid-hex-and-dash-read` (alias resolves). Repoint the "UUID version enforcement" text from `#uuid-overview` to `#uuid-standalone-scope` | The sealed version-enforcement table is gone |
| `basics/uattributes.adoc` | Anchors `#req-uuid-hex-and-dash-read`, `#req-uuid-proto-read` and `#data-model-definition` resolve through aliases. Check that no text claims standalone reads accept v4 | Standalone reads become v7-only |
| `basics/uattributes_uuid_validation.feature` | Build invalid `id` bits directly (`MSB <msb> and LSB <lsb>`). Keep a valid v7 control row | A v7-only reader fails the old `parsed from <uuid_string>` step |
| `basics/uuid_string_serialization.feature` | Retag to `dsn~uuid-hex-and-dash-write~1` / `dsn~uuid-hex-and-dash-read~2` / `-malformed~1` / `-invalid~1`. Add v4 and wrong-variant rows, an uppercase exact-bits row, and an invalid-write row for permissive types tagged `dsn~uuid-hex-and-dash-write-invalid~2` **and** `req~failed-operation-no-output~1` | New SIDs. Non-delivery now traces to the shared rule |
| `basics/uuid_protobuf_serialization.feature` | Retag to `dsn~uuid-wire-write~1` / `dsn~uuid-wire-read~1`, and add `dsn~uuid-proto-read~1`. Add the gallery wire rows. Tag every failure row also with `req~failed-operation-no-output~1`. Bytes are never compared | Malformed and invalid input gain owners |

### SHOULD change

| Home | Edit | Why |
|---|---|---|
| `up-l1/runtime/mode-entry.adoc` case ME21 | Add setup readings `-1` and `2^48` with neighbours `0` and `2^48 − 1`, or cross-reference JC3 | Shared evidence for `req~ssr-ids-setup-clock-range~1` |
| Overlay cases UF1 and UF3 | Cite JC1/JC2 as output-level evidence | Makes the closed gap visible. Text only |
| `safety/.../basics/error_model/serialized-release-and-error-format.adoc` (`ssr-runtime-input-domain`) | Move the input domain into a linked `def~` item | Imported by `req~ssr-refuse-no-panic~1` / `no-abort~1`, and prose has no import force |
| `up-l2` RPC server response production | Separate attempt-to-construct, submit, and single-count-unsent duties when the response route's generator is exhausted | Composition gap owned by the RPC server chapter |

### MAY change

- Add descriptive `Refines::` rows in the overlay pointing to neutral anchors. These are navigation only.
- Add JC1–JC5 to the `safety/profiles/up-rust-asil-b` journey index.

### Out of scope or non-defect

- **Categorical uniqueness in `dsn~up-attributes-id~3` versus the probabilistic residual.** UAttributes owns this. The overlay's boundaries note states the bound (at most `2^10` disjoint `2^64` periods per timestamp) and names the owner. Classified as out of scope for UUID, with no change needed here.
- **The neutral increase `SHOULD` is not a safety mechanism.** Correlation relies on equality only, so a stated disposition is enough. Non-defect.
- **Renaming the overlay's "last good time" to "latest retained reading".** Non-defect: `req~ssr-ids-emitted-timestamp~1` and `req~ssr-ids-last-good-time-latest-observed~1` already equate them.

## 8. SID lineage

Revision policy (same as O1-C): a SID changes revision exactly once for a change in meaning relative to the latest **tracked** text (sealed or O1). O1-B and O1-C are untracked candidates, so their new SIDs start at `~1` here, and an editorial change keeps the SID.

### basics/uuid.adoc (38 SIDs)

| Sealed | O1-C | O1-C2 | Change |
|---|---|---|---|
| none | `def~uuid-candidate~1` | `def~uuid-128-bit-value~1` | Renamed term "128-bit value". Same meaning. Alias anchor `def-uuid-data-model` kept; anchor `def-uuid-candidate` withdrawn (never released, no incoming link) |
| `req~uuid-type~2` | `req~uuid-type~3` | `req~uuid-type~3` | Text now says "128-bit value". Editorial |
| none | `def~uuid-valid~1` | `def~uuid-valid~1` | Editorial |
| none | 6 × `dsn~uuid-*-no-delivery~1` | withdrawn → `req~failed-operation-no-output~1` (addendum) | Entailed by the shared rule, which fires on "fails or is required to fail, whatever status". Witnesses in section 3.2 |
| none | `def~uuid-recoverable-operation~1`, `def~uuid-convenience-operation~1` | withdrawn → `def~recoverable-operation~1`, `def~convenience-operation~1` (addendum) | Same concepts, defined once for every operation |
| none | `dsn~uuid-read-recoverable~1`, `-write-recoverable~1`, `-recoverable-default~1`, `-convenience-ops~1` | same | Link targets moved to the shared definitions. Same obligations |
| none | read/write failure leaves (`-malformed~1`, `-invalid~1`, `-invalid~2`) | same | "fail" now links `def-operation-failure`. Same obligation |
| — | all other O1-C SIDs | same | Unchanged. See the O1-C ledger for sealed → O1 → O1-C |

Kept incoming anchors: `uuid-overview`, `data-model-definition`, `uuid-data-model`, `def-uuid-data-model`, `dsn-uuid-spec`, `req-uuid-type`, `req-uuid-proto-read`, `req-uuid-hex-and-dash-read`, `req-uuid-proto-write`, `req-uuid-hex-and-dash-write`, `uuid-representations`. New anchors: `uuid-failure-contract`, `example-uuid-failed-write`. Withdrawn O1-C-only anchors: `def-uuid-candidate` and `example-uuid-valid`; `uuid-failure-reporting` is kept.

### basics/ERROR-MODEL-ADDENDUM.adoc (4 SIDs, all new)

`def~operation-failure~1`, `def~recoverable-operation~1`, `def~convenience-operation~1`, `req~failed-operation-no-output~1`. Text refined from O1-B as section 3.1 describes. None of these was released, so all stay `~1`.

### safety/requirements/up-rust/basics/uuid.adoc (57 SIDs)

- All 47 sealed SID names are present. 46 are byte-identical. One is bumped: `req~ssr-ids-seq32-last-good-time-precision~2 → ~3` (exact carry).
- 10 new SIDs carried from O1-C, all `ASIL B`: the joint-conformance set listed in section 5.
- Withdrawn relative to O1-C: `req~ssr-ids-seq32-not-configured~1` (never sealed). It is replaced by the exact-carry repair.
- All 88 sealed anchors are present.

## 9. Deliberate base changes that need an explicit owner record at acceptance

1. Standalone reads become v7-only, reversing the sealed v4 acceptance.
2. The hex-and-dash write emits canonical lowercase.
3. A wire read and a wire write are required, directly or composed with the protobuf runtime.
4. **New in O1-C2:** a programme-wide failure contract in `error_model.adoc` that binds every Language Library operation, not only UUID conversions (Council adoption, section 3.4).

Each is classified as an intentional versioned change, with the fixture migrations in section 7. None is left open.

## 10. Verification run

- `asciidoctor -S secure -v --failure-level=WARN -o -`, plain and with `-a env-github`, on all three `.adoc` files: exit 0, with no warnings or errors. The only output is the informational DEBUG line for the `mermaid` block style in the plain render, which the sealed chapter also produces.
- Python verifier (`TMPDIR=/var/tmp python3 -B`), 0 failures:
  - no duplicate IDs in any file
  - every internal `<<>>` reference resolves
  - all 5 `xref:error_model.adoc#` targets resolve in the addendum, which collides with no sealed `error_model.adoc` ID
  - all 27 overlay → `basics/uuid.adoc#` anchors resolve, all 5 overlay → `basics/error_model.adoc#` anchors resolve, and every other overlay cross-document link resolves in the sealed tree
  - all 11 legacy neutral anchors and all 88 sealed safety anchors survive, and all 47 sealed safety SID names are present
  - format checks: one-paragraph items, keyword placement and trace needs
  - the strict C1 grep
  - recomputed bits, shifts, carets (indexes 8/13/18/23, 14, 19, and the bit-layout carets), the signed `lsb`, `unix_ts_ms = 1722024205100 = 2024-07-26T20:03:25.100Z`, the `+2^60` neighbour, and the little-endian wire bytes
  - `libprotoc 35.1 --decode=uprotocol.v1.UUID` on the sealed `uuid.proto`: `M L`, `L M`, `M L 18 01` and `M4 M L` decode to the valid halves, `M M4 L` decodes to version 4, the 17-byte truncation fails to parse, and empty input decodes to Nil
  - 32-bit arithmetic: `floor(-10/64) = -1`, `100 − 64 = 36`, `floor(-100/64) = -2`, and keys `0` and `1` at 163 and 164
