# O1-C safety overlay notes

Option O1-C, "Ultra-Crisp Reference Minimalism + Clock Decision Table + Tightened Joint-Conformance Overlay". This is a candidate. It has no source acceptance and no review verdict. Paths:

- Neutral chapter: [basics/uuid.adoc](basics/uuid.adoc)
- Overlay: [safety/requirements/up-rust/basics/uuid.adoc](safety/requirements/up-rust/basics/uuid.adoc)
- Baselines: O1 `shape2a-overlay-demos/o1-explicit-may/uuid.adoc` (draft predecessor) and the sealed v3 corpus `stitched-stage5-sealed-v3` (release baseline for lineage).

## 1. How O1-C closes the six unanimous stress-audit edits

| Edit (Astra findings) | Where O1-C closes it |
|---|---|
| 1. Close the clock exception (B1 / B3 / B1) | `=== Clock readings`: four atomic rules on **issue**: current `MUST` (`dsn~uuid-unix-ms~3`), baseline `MUST NOT` with a linked carve-out (`dsn~uuid-unix-ms-required~2`), `MAY` issue on a retained reading (`dsn~uuid-unix-ms-fallback~2`), and conditional `MUST` set exactly that reading (`dsn~uuid-unix-ms-retained~1`). The terms *current reading* and *latest retained reading* are defined per attempt and **by observation order**, so retaining 100 after observing 90 leaves the generator with no latest retained reading. The informative decision table sits right under the rules. |
| 2. Define the source and the value separately (M2 / M2 / M1) | `def~uuid-generator~2` gives source identity independent of calls, values and storage, so per-call wrappers of one source count as one source, and the issue order follows non-overlapping calls. Scope and lifetime (`dsn~uuid-generator-scope~2`) and overlapping-call order (`dsn~uuid-generator-concurrency~1`) are separate `SHOULD`s with `dsn,uman`. Increase is `dsn~uuid-monotonic~3`. |
| 3. Close the representation contract (B3 / B2 / B3) | `def~uuid-read~2` takes **candidate** input (any string, any message, any byte sequence). Each of the string, message and wire forms has one owner for each outcome: success with exact bits, malformed, invalid, and no delivery on failure. The wire read and write may be composed with the protobuf runtime, and any direct byte entry point the library offers is bound by the same rules. The standalone-scope note opens §3. |
| 4. Separate recovery from validation (B2 / B1 / B2) | §3.3 defines *recoverable operation* and *explicitly selected convenience operation* locally, so no link into `error_model.adoc` can break. Read and write availability are separate (`dsn~uuid-read-recoverable~1`, `dsn~uuid-write-recoverable~1`), recoverable reporting is the default `MUST` (`dsn~uuid-recoverable-default~1`), and the convenience `MAY` (`dsn~uuid-convenience-ops~1`) is its linked exception. Because `def~uuid-read~2` and `def~uuid-write~2` make every offered form a read or write of that kind, every leaf binds both forms to the same acceptance, the same bits and no delivery. |
| 5. Restore one owner per test (M4 / M4 / M4–M5) | The duplicate `MUST` umbrellas (`req~uuid-read~1`, `req~uuid-read-failure~1`, `req~uuid-write~1`, `req~uuid-write-failure~1`) are replaced by informative outcome tables that link every leaf. Failure status and no delivery are paired leaves for every read and write. Trace needs follow the profile: `MUST` gets `impl,utest`, `SHOULD` gets `dsn,uman`, `MAY` gets `uman`. The lineage is in §5. |
| 6. Clean up the reading path (M6, m1–m3) | Cut: `req~uuid-storage~1`, `req~uuid-prevent-invalid~1` (ungrounded `MAY`s), the "does not mandate" sentence, the "protobuf runtime writes and parses" mechanism, "never fail" and the inference about an unset field. Fixed: `(lsb >> 62) & 0x3` on unsigned halves, and a duplicate-field claim scoped to occurrences within one field number. The Mermaid diagram now sits outside the definition with an informative caption. Nine Style A `[TIP#example-…,caption="Example"]` boxes are anchored. Short adjacent bit, string and wire illustrations are added, plus the §4 gallery. The wrong-version vector changes only `7d3e` to `4d3e`. |

## 2. Why the neutral boundary leaks nothing

- **Deletion invariance (C1).** If the whole `safety/` tree is deleted, every rule, term, example and test oracle in `basics/uuid.adoc` still decides its cases. The automated grep finds no match in `basics/uuid.adoc` for `safety|asil|seooc|rust|up-rust|panic|heap|no_std|abort`, and the chapter has no link into `safety/` or `error_model.adoc`.
- **Neutral choices stay neutral.** The base leaves three genuine freedoms. A library may carry a retained reading or decline. It may follow or depart from the increase recommendation. It may offer or omit convenience operations. The overlay fixes the element's choice for each one in its own items, and the base never names the element.
- **One-way imports.** Every overlay refinement links the exact neutral anchor it imports (25 links to 17 distinct anchors, all resolving). No `oft-covers` runs from `safety/` to `basics/`, and each neutral item keeps its own `impl,utest` or `dsn,uman` needs.
- **Concepts that sound like safety are ordinary library terms.** "Current reading", "latest retained reading", "recoverable operation" and "terminating error" all apply to any language library. Routes, setup samples, 64-bit periods and refusal counting appear only in the overlay.

## 3. Overlay changes made in this deliverable

### MUST change (done here)

| Change | Overlay location |
|---|---|
| Stale `dsn~uuid-spec~2` changed to `~3` and linked to `#dsn-uuid-spec` | §"Uniqueness and UUIDv7 format", intro paragraph |
| The "governs UUIDv7 format only" parenthetical now says what the neutral generation rules govern (layout, carried `unix_ts_ms`, recommended order) and keeps "no non-reissue rule" | `def~ssr-ids-generator-input~2` body, *Restarts* (informative parenthetical, no change in meaning, SID kept) |
| Preamble boundary now links `#uuid-overview`, `#uuid-generation`, `#uuid-representations` and the new joint section | Preamble |
| `req~ssr-ids-uuidv7~1` now links `#dsn-uuid-spec` (cosmetic, SID kept) | Uniqueness section |
| **Direct output binding.** Bits 0–47 equal the carried time, which is the current reading or else the full-width last good time as the latest retained reading | `req~ssr-ids-emitted-timestamp~1` |
| **Last good time is the latest observed reading,** including a reading taken on a refused call, never a greater earlier reading | `req~ssr-ids-last-good-time-latest-observed~1` |
| **Sequence advance on the emitted ID,** independent of carried time | `req~ssr-ids-emitted-sequence-advance~1` |
| **Output distinctness within a period.** Different sequence values give different `rand_a`/`rand_b` bits. This closes the gap between input inequality and output inequality (S56–58) | `req~ssr-ids-emitted-suffix-distinct~1` |
| **Setup-clock range bridge.** A setup reading outside `[0, 2^48 − 1]` ms counts as unreadable for the runtime-entry check | `req~ssr-ids-setup-clock-range~1` |
| **Runtime range.** A runtime reading outside that range counts as unreadable and is never wrapped or clamped | `req~ssr-ids-runtime-clock-range~1` |
| **Scoped dispositions for the neutral `SHOULD`s.** Scope and lifetime, and overlapping-call order, are each strengthened to a stated `MUST`. The increase disposition records trigger, reason, consequences and controls for each non-increasing case | `req~ssr-ids-generator-scope-stated~1`, `req~ssr-ids-generator-concurrency-stated~1`, `req~ssr-ids-monotonic-disposition-stated~1` and the disposition table |
| **Recoverable-only API.** The element declines the neutral convenience `MAY` | `req~ssr-ids-conversions-recoverable-only~1` |
| **32-bit bucket model excluded.** A WARNING with the `100 → 90 → outage → 36 ms` trace, plus a normative ban on configuring it on supported profiles | `[[sec-ssr-ids-seq32-exact-carry-exclusion]]`, `req~ssr-ids-seq32-not-configured~1` |
| **Cross-layer pointer.** The TTL lag equals sample age (`1,000 → 61,001` gives `60,001 ms`). Issuer-wide uniqueness across restarts belongs to `dsn~up-attributes-id~3`. At most `2^10` disjoint `2^64` periods fit at one timestamp | `[[sec-ssr-ids-joint-conformance-boundaries]]` (informative) |
| Verification cases JC1–JC6 with positive controls | `[[sec-ssr-ids-joint-conformance-verification]]` |

All 47 sealed SIDs and all sealed anchors are preserved byte for byte. Only four sealed lines changed, all listed above. The verify script checks this.

## 4. Sibling safety and corpus edits

Each edit below is a defect or cohesion gap that O1-C exposes or inherits. Each is assigned to a home and must be fixed in the same acceptance batch. This deliverable's write scope is limited to the three files above, so these edits are specified here instead of being applied.

### MUST change

| Home | Edit | Why |
|---|---|---|
| `up-l1/route-observation/servicing-period-and-ttl-admission.adoc`, informative paragraph after `req~ssr-qos-ttl~1` (L532) | Replace "by up to the time the clock was unreadable" with the carried-sample age, quiet interval included, citing `req~ssr-qos-ttl-not-early~2` as the single source | It contradicts the L496 bound. The case `1,000 → 61,000 → 61,001` gives a shift of `60,001 ms` for a `1 ms` outage |
| `elements/up-rust/assumptions-of-use/timing-budgets-and-fit.adoc`, `aou~seooc-allow-ttl-early-last-good-time~1` (L379–382) | Same correction in the normative body, so `~1 → ~2` | The integrator budget otherwise understates the early-expiry allowance |
| `up-l1/bindings/cloudevents.adoc` L177, L282, L1140 | Keep `#req-uuid-hex-and-dash-read` (the O1-C alias resolves). Repoint the L282 "UUID version enforcement" text from `#uuid-overview` to `#uuid-standalone-scope`. Confirm that the outbound rule depends on v7-only reads | The sealed version-enforcement table is gone. Its standalone row is now §3's scope note |
| `basics/uattributes.adoc` L348 and L817 | Anchors `#req-uuid-hex-and-dash-read`, `#req-uuid-proto-read` and `#data-model-definition` resolve through aliases. Check that the surrounding text does not claim that standalone reads accept v4 | Standalone reads become v7-only (deliberate base break, Synthesis Finding 3) |
| `basics/uattributes_uuid_validation.feature` | `Given a UMessage whose UAttributes.id has MSB <msb> and LSB <lsb>` builds the invalid bits directly. Keep a valid v7 control row | A v7-only public reader fails the current `parsed from <uuid_string>` Given step before send validation runs |
| `basics/uuid_string_serialization.feature` | Retag `req~uuid-hex-and-dash-write~1` → `dsn~uuid-hex-and-dash-write~1` and `req~uuid-hex-and-dash-read~1` → `dsn~uuid-hex-and-dash-read~2` / `-malformed~1`. Add v4 and wrong-variant rows (`-read-invalid~1`), an uppercase round trip (exact bits), and an invalid-write row with no delivery for permissive types | New SIDs, new rejection domain, canonical lowercase output |
| `basics/uuid_protobuf_serialization.feature` | Retag to `dsn~uuid-wire-write~1` / `dsn~uuid-wire-read~1` (the scenario uses wire bytes) and add `dsn~uuid-proto-read~1` for message reads. Add the §4 wire rows: reversed, unknown field, duplicate `msb` (last wins), truncated (fails), empty (Nil, fails), and v4 halves (fails) | Malformed and invalid wire input gain owners. Byte comparison stays forbidden |

### SHOULD change

| Home | Edit | Why |
|---|---|---|
| `up-l1/runtime/mode-entry.adoc` case ME21 | Add the out-of-range setup readings `-1` and `2^48` with neighbors `0` and `2^48 − 1`, or cross-reference JC3 | Shared evidence for `req~ssr-ids-setup-clock-range~1` |
| Overlay cases UF1 and UF3 (this file, kept verbatim for now) | Cite JC1/JC2 as output-level evidence beside the input-tuple checks | Makes the gap closure visible in the original cases. Text change only, no change of SID |
| `basics/error_model/serialized-release-and-error-format.adoc` `ssr-runtime-input-domain` (L482–487) | Move the input domain from exterior prose into a linked `def~` item | `req~ssr-refuse-no-panic~1` / `no-abort~1` import it. Prose has no import force (Synthesis §3.2). Outside UUID ownership, but in the same overlay family |
| `up-l2` RPC server response production | Separate attempt-to-construct, submit, and single-count-unsent duties when the response route's generator is exhausted | Synthesis §3.4 composition gap. It belongs to the RPC server chapter, not to UUID |

### MAY change

- Add descriptive `Refines::` rows in the overlay pointing to neutral anchors. These are navigation only and add no force.
- Add JC1–JC6 to the `safety/profiles/up-rust-asil-b` platform journey index.
- Rename the overlay's own term "last good time" to "latest retained reading". This is not needed, because `req~ssr-ids-emitted-timestamp~1` already equates them.

### Out of scope or non-defect

- **Up-spec `dsn~up-attributes-id~3` categorical uniqueness versus probabilistic residual.** This is a base content question owned by `uattributes.adoc`. The overlay pointer states the bound and the owner. O1-C does not change UAttributes.
- **The neutral increase `SHOULD` is not a safety mechanism.** Correlation relies on equality only, so a recorded disposition is sufficient and no safety deviation exists.

## 5. SID lineage

Release baseline: sealed v3 `basics/uuid.adoc` (six SIDs). Draft predecessor: O1 (34 SIDs, never released). O1-C revision policy: a SID changes revision exactly once for any change in meaning relative to the latest tracked text (sealed or O1), so no SID-revision pair ever carries two meanings. An editorial change keeps the SID. New concepts start at `~1`.

### basics/uuid.adoc

| Sealed | O1 | O1-C | Change |
|---|---|---|---|
| `dsn~uuid-spec~2` | `~3` | `dsn~uuid-spec~3` | Bound to issue by *UUID generation* **for** UAttributes. Same obligation as O1, clarified |
| `req~uuid-type~2` | `~3` | `req~uuid-type~3` | Bit-for-bit exposure of a candidate. Same as O1 |
| `req~uuid-proto-read~1` | `dsn~uuid-proto-read~1` | `dsn~uuid-proto-read~1` (+ `-invalid~1`, `-no-delivery~1`) | v4 acceptance removed (deliberate). Alias anchor `req-uuid-proto-read` kept |
| `req~uuid-hex-and-dash-read~1` | `dsn~…-read~1` | `dsn~uuid-hex-and-dash-read~2` (+ `-malformed~1`, `-invalid~1`, `-no-delivery~1`) | Exact bits added, so `~2`. v4 rejected. Alias kept |
| `req~uuid-proto-write~1` | `dsn~uuid-proto-write~1` | `dsn~uuid-proto-write~1` (+ `-invalid~2`, `-no-delivery~1`) | Invalid write split into status and no delivery. Alias kept |
| `req~uuid-hex-and-dash-write~1` | `dsn~…-write~1` | `dsn~uuid-hex-and-dash-write~1` (+ `-invalid~2`, `-no-delivery~1`) | Canonical lowercase (deliberate). Alias kept |
| none | `def~uuid~1` | withdrawn | Contradicted invalid candidates (M1). Replaced by three tiers |
| none | `def~uuid-data-model~1` | `def~uuid-candidate~1` | Renamed. Alias anchor `def-uuid-data-model` kept |
| none | `def~uuid-valid~1` | `def~uuid-valid~1` | Same predicate, term now "valid uProtocol UUID" |
| none | `req~uuid-storage~1`, `req~uuid-prevent-invalid~1` | withdrawn | Ungrounded `MAY`s (M6). Silence leaves storage open. The guard "can hold" remains |
| none | `def~uuid-generator~1` | `def~uuid-generator~2` | Source identity independent of calls. Issue order follows non-overlapping calls |
| none | `def~uuid-wall-clock-reading~1` | `def~uuid-wall-clock-reading~1` | RFC 9562 Unix-time citation only |
| none | none | `def~uuid-generation~1`, `def~uuid-current-reading~1`, `def~uuid-retained-reading~1` | New definitions (attempt, issue, current, latest by observation) |
| none | `dsn~uuid-unix-ms~2` | `dsn~uuid-unix-ms~3` | Trigger is now the attempt's current reading on issue |
| none | `dsn~uuid-unix-ms-required~1` | `dsn~uuid-unix-ms-required~2` | Now the baseline `MUST NOT` on **issue**, with a linked exception |
| none | `dsn~uuid-unix-ms-fallback~1` | `dsn~uuid-unix-ms-fallback~2` | The permission now governs issuance, not the field value |
| none | none | `dsn~uuid-unix-ms-retained~1` | New conditional `MUST` on the exact field value |
| none | `dsn~uuid-generator-scope~1` | `dsn~uuid-generator-scope~2` + `dsn~uuid-generator-concurrency~1` | Split. Needs `uman` → `dsn,uman` |
| none | `dsn~uuid-monotonic~2` | `dsn~uuid-monotonic~3` | Compares adjacent issues of one source. Needs `impl,utest` → `dsn,uman` |
| none | `def~uuid-hex-and-dash~1`, `def~uuid-proto-message~1` | same | Mechanism clause cut (editorial) |
| none | `def~uuid-read~1`, `def~uuid-write~1` | `def~uuid-read~2`, `def~uuid-write~2` | Candidate inputs, wire form, and every offered form included |
| none | `req~uuid-read~1`, `req~uuid-read-failure~1`, `req~uuid-write~1`, `req~uuid-write-failure~1` | withdrawn → informative outcome tables | Duplicate umbrellas (M4). Each case is owned by its leaf |
| none | `dsn~uuid-proto-read-malformed~1` | `dsn~uuid-wire-read-malformed~1` | Unparsable bytes belong to the wire read |
| none | none | `dsn~uuid-wire-read~1`, `-invalid~1`, `-no-delivery~1`; `dsn~uuid-wire-write~1`, `-invalid~1`, `-no-delivery~1` | New. Direct or composed wire conversion |
| none | `dsn~uuid-hex-and-dash-write-invalid~1`, `dsn~uuid-proto-write-invalid~1` | `~2` each + `-no-delivery~1` each | Status split from delivery (M3) |
| none | `req~uuid-checked-ops~1` | `dsn~uuid-read-recoverable~1` + `dsn~uuid-write-recoverable~1` + `dsn~uuid-recoverable-default~1` | Split read and write. The default made explicit. Broken `error_model` links removed |
| none | `req~uuid-unchecked-ops~1` | `dsn~uuid-convenience-ops~1` | Renamed. A real exception to the recoverable default |

Kept incoming anchors: `uuid-overview` (now §1 Overview), `data-model-definition`, `uuid-data-model`, `def-uuid-data-model`, `dsn-uuid-spec`, `req-uuid-type`, `req-uuid-proto-read`, `req-uuid-hex-and-dash-read`, `req-uuid-proto-write`, `req-uuid-hex-and-dash-write`, `uuid-representations`.

### safety/requirements/up-rust/basics/uuid.adoc

All 47 sealed SIDs unchanged. Eleven new SIDs in the `ssr-ids-*` family, all `ASIL B`, allocated to the element:

| New SID | Needs | Imports |
|---|---|---|
| `req~ssr-ids-emitted-timestamp~1` | `impl,utest` | `#dsn-uuid-unix-ms`, `#dsn-uuid-unix-ms-retained`, `#def-uuid-current-reading`, `#def-uuid-retained-reading` |
| `req~ssr-ids-last-good-time-latest-observed~1` | `impl,utest` | `#def-uuid-wall-clock-reading` |
| `req~ssr-ids-emitted-sequence-advance~1` | `impl,utest` | none (generator input) |
| `req~ssr-ids-emitted-suffix-distinct~1` | `impl,utest` | none (generator input) |
| `req~ssr-ids-setup-clock-range~1` | `impl,utest` | `#def-uuid-wall-clock-reading`, mode-entry check |
| `req~ssr-ids-runtime-clock-range~1` | `impl,utest` | `#def-uuid-current-reading` |
| `req~ssr-ids-generator-scope-stated~1` | `uman` | `#dsn-uuid-generator-scope` |
| `req~ssr-ids-generator-concurrency-stated~1` | `uman` | `#dsn-uuid-generator-concurrency` |
| `req~ssr-ids-monotonic-disposition-stated~1` | `uman` | `#dsn-uuid-monotonic` |
| `req~ssr-ids-conversions-recoverable-only~1` | `impl,utest` | `#def-uuid-read`, `#def-uuid-write`, `#def-uuid-convenience-operation` |
| `req~ssr-ids-seq32-not-configured~1` | `impl,utest` | none (the exclusion WARNING cites `#dsn-uuid-unix-ms-retained`) |

## 6. Deliberate base changes that need an explicit owner record at acceptance

1. Standalone reads become v7-only, reversing the sealed v4 acceptance (Synthesis Finding 3, carried from Shape 2A/O1).
2. The hex-and-dash write emits canonical lowercase (stronger than the sealed reference to RFC syntax).
3. A wire read and a wire write are required, either directly or composed with the protobuf runtime.

Each change is classified as an intentional versioned change with the fixture migrations in §4. None is left open.
