# O1-B safety overlay notes

Option O1-B: shared `error_model.adoc` failure contract, inline mini-examples, exact-carry safety overlay.

This is a proposal set. It writes nothing in the corpus. Paths below are relative to this directory unless marked `SEALED:` (the `stitched-stage5-sealed-v3` tree).

| Deliverable | Role |
|---|---|
| [basics/uuid.adoc](basics/uuid.adoc) | Neutral UUID chapter, Shape 2A headings, single-owner leaves |
| [basics/ERROR-MODEL-ADDENDUM.adoc](basics/ERROR-MODEL-ADDENDUM.adoc) | Section to append to `SEALED:basics/error_model.adoc`, defining the shared failure contract |
| [safety/requirements/up-rust/basics/uuid.adoc](safety/requirements/up-rust/basics/uuid.adoc) | Sealed overlay plus overlay matrix, exact carry and new items |
| this file | Engineering breakdown, sibling changes and migration ledger |

## 1. Closure of the six Astra stress-audit edits

The three audits (`o1-stress-audit/astra-{1,2,3}/AUDIT.md`) agreed on six edits. Each is closed as follows.

| Edit | Finding IDs | Closed by |
|---|---|---|
| 1. Close the clock exception | B1 (A1, A3), B3 (A2) | `def~uuid-current-reading~1` binds "current" to the attempt, sampled or not, so skipping a readable clock cannot create an outage. `def~uuid-latest-observation~1` orders by occurrence, counts the initialization reading and readable refused attempts, and is never a numeric maximum. `dsn~uuid-unix-ms~3` (MUST, current reading), `dsn~uuid-unix-ms-required~2` (MUST NOT, except under the retained rule), `dsn~uuid-unix-ms-fallback~2` (MAY issue, as the named exception) and `dsn~uuid-unix-ms-retained~1` (MUST emit exactly the retained observation). A fabricated 91 or 101 and a stale 100 after 90 now fail. The trace `example-uuid-clock-trace` shows 100, 100, 101, 90, outage, out of range, refused 95, outage. |
| 2. Separate source from value | M1, M2 | `def~uuid-data-model~2` (UUID candidate), `def~uuid-valid~2` (predicate on a candidate), `def~uuid~2` (uProtocol UUID is the valid subset), `req~uuid-type~3` (the `UUID` type). `def~uuid-generator~2` identifies a continuing logical source independently of calls, wrappers, values and storage, defines attempts, issue order by commit, and a closed "scope". Scope documentation and increase stay SHOULD with `oft-needs="dsn,uman"`, scoped to UAttributes UUIDs. |
| 3. Close the representation contract | B3 (A1), B2 (A2), M3 (A3) | `def~uuid-candidate-input~1` defines candidate strings, messages and byte sequences before parsing, so malformed inputs are inside the read domain. Three read kinds and three write kinds, with wire bytes offered directly or by composition with the protobuf runtime. Whole-input syntax, exact 128-bit results on success in any letter case, and canonical lowercase writes. |
| 4. Separate recovery from validation | B2 (A1, A3), B1 (A2), M3 (A1, A2) | Shared `def~recoverable-operation~1`, `def~convenience-operation~1`, `def~operation-failure~1` and `req~failed-operation-no-output~1` in the addendum. UUID positive leaves bind "every form ... that it offers", so a convenience form cannot reject valid uppercase input or accept v4. `dsn~uuid-read-recoverable~1` and `dsn~uuid-write-recoverable~1` set the recoverable default, and the two convenience `MAY` items are named exceptions to it. Non-delivery comes from the shared rule, triggered whether the invocation reports failure or is required to fail, so failure status and non-delivery remain independently testable. |
| 5. One owner per test | M4, M5 (A2), M4 (A3) | The duplicated `req~uuid-read`, `req~uuid-read-failure`, `req~uuid-write` and `req~uuid-write-failure` umbrellas became informative summary tables under `3.1 Reading` and `3.2 Writing`. Each leaf owns one statement. MUST items carry `impl,utest`, SHOULD items `dsn,uman`, MAY items `uman`. No `oft-covers` remains. Lineage is in section 5. |
| 6. Clean up the reading path | m1 to m3, M6 | Diagram moved outside the definition and labelled as logical halves. Unsigned `(lsb >> 62) & 0x3`. Field-order claim qualified (last occurrence per field, with the `M Z L` witness). No "never fail" or "unset field" claim. The Nil observation sits with the wire example. Examples carry stable anchors and name the Language Library as the actor. `req~uuid-storage~1` and `req~uuid-prevent-invalid~1` cut as grants with no duty to relax. Sealed `[.rule-id]` stack restored, legacy anchors preserved. |

## 2. `error_model.adoc` integration rationale

* **Why shared.** The sealed `error_model.adoc` has no general failure contract, and the O1 targets `#def-checked-operation`, `#def-unchecked-operation` and `#sec-checked-unchecked` do not exist (B2). `languages.adoc` already uses "checked" for whether a validity rule governs an operation, so reusing "checked/unchecked" for the reporting channel would collide. The O3 names "recoverable" and "convenience" avoid the collision. The addendum's preamble says these terms concern only the reporting channel and links `def~up-language-checked-operation~1` for the other question.
* **Entailment.** Charter v3 Part I.4 lets a chapter keep "MUST fail" and link a shared clause that guarantees non-delivery. `req~failed-operation-no-output~1` is that clause. Its trigger "fails or is required to fail, whatever status the invocation reports" keeps the two witnesses independent. Failure with a leaked prefix breaks only the shared rule. Success with nothing delivered breaks only the UUID failure leaf. `def~operation-failure~1` separates "fails" (reported) from "required to fail" (by a rule), so no failure leaf becomes vacuous.
* **Parity without a folded duty.** The convenience definition only denotes a caller-selected alternative reporting form of the same operation. The parity follows from the UUID leaves, which quantify over every offered form. Charter v3 forbids folding the duty into the definition clause, so the addendum NOTE explains parity instead.
* **C1.** Neither neutral file mentions safety, ASIL, SEooC, Rust, `up-rust`, panic, heap or `no_std`. The convenience definition gives "raising an exception or terminating the program" as language-neutral examples.
* **Authority.** The addendum adds a programme-wide rule. Its authority is the O1 stress-audit consensus (B2, M3 in all three audits) together with the owner's O1-B design direction for this option. Adopting it into the corpus needs the four-seat Council under `OWNER-DETERMINATIONS-UNDER-COUNCIL`, because its scope reaches every Language Library operation, beyond UUID.

## 3. Changes made in `safety/requirements/up-rust/basics/uuid.adoc`

All 47 sealed safety SIDs and all sealed anchors are preserved. The automated check lists two version bumps and five additions.

| Change | Kind | Why |
|---|---|---|
| New `== Overlay contract and traceability matrix` (`#sec-ssr-ids-overlay-contract`, `#tbl-ssr-ids-overlay-matrix`) | informative | Maps every neutral O1-B SID to Inherited, Exercised, Declined, Satisfied or Scoped departure. All `xref:../../../../basics/uuid.adoc#...` targets resolve in the proposed neutral chapter. Navigation only: no `oft-covers`, import through item bodies. |
| `#ssr-ids-monotonic-departure` departure record | informative | BCP 14 disposition for `dsn~uuid-monotonic~3`: subject, triggers (backward good reading, equal carried time), alternatives (high-water clamp rejected, `rand_a` packing not claimed), consequences, controls, reassessment. |
| `def~ssr-ids-generator-input~2` → `~3` | bump | Carried time named as the neutral current reading. Last good time updated on every readable call "including a call that is then refused", equated with the neutral latest usable observation, with the usable-range bridge linked. The stale "governs UUIDv7 format only" sentence replaced. |
| `+dsn~uuid-spec~2+` → `+dsn~uuid-spec~3+` with a direct link | text | Stale reference. |
| `req~ssr-ids-emit-carried-time~1` | new MUST | Binds `unix_ts_ms` directly to carried time. Previously only implied by the input definition plus UF prose. UF5 now checks equality and UF1 lists the item. |
| `req~ssr-ids-unusable-reading-unreadable~1` | new MUST | Range-usability bridge. A result outside 0 to 2^48 − 1, including at runtime entry, is an unreadable clock. Closes the gap between "readable" (S40, mode entry L541) and neutral "usable". New case UF6 covers -1, 2^48, pre-epoch rounding, both endpoints and entry. |
| `req~ssr-ids-generator-scope-stated~1` | new MUST, `uman` | Satisfies the neutral scope SHOULD per route (IDG3). |
| `req~ssr-ids-order-departure-stated~1` | new MUST, `uman` | States the departure conditions to the integrator (IDG3). |
| `=== UUID reads and writes in runtime mode` with `req~ssr-ids-uuid-conversions-recoverable-only~1` | new MUST | Fixes the declined convenience `MAY` in a traced item, consistent with `req~ssr-refuse-no-panic~1` and `req~ssr-refuse-no-abort~1` (CV1). |
| `req~ssr-ids-seq32-last-good-time-precision~2` → `~3` | bump | Exact carry, bucketed accounting. See section 4. |
| 32-bit rationale, outcomes table rows 3 and 4, SB5, SBG1 | text | Follow the bump. The SB5 revisit now carries 163 ms (still key 0, still refused on a depleted bucket). |

## 4. The 32-bit model: exact-carry fix versus exclusion

* **Defect.** With `t_setup_ms = 100`, good reading 90 (`k = floor(-10/64) = -1`) and a failed read, the `~2` rule carried `max(0, 100 + 64·(-1)) = 36`, a time never sampled. That contradicts `dsn~uuid-unix-ms-retained~1`.
* **Fix applied.** The model now keeps `t_last_ms` exactly and stores `k` only for accounting and saturation. A failed read carries `t_last_ms`. Because `t_last_ms` lies in bucket `k` by construction, the bucket budget, the saturation guard and the refusal order are unchanged. No lower clamp is needed: 0 ms carries 0 ms in bucket -2, and 90 ms carries 90 ms in bucket -1.
* **Exclusion kept.** The model stays explicitly non-applicable on every supported profile, including 32-bit atomic targets. The rationale now says that a target unable to store the exact millisecond cannot adapt the model at all, so no integrator can reach a bucket-floor emission by adapting it.
* **Alternative not taken.** Deleting the model would remove SB1–SB7 and SBG1 and the eight incoming links from `platform/narrowed-windows-and-sets.adoc` and the TTL chapters. Fixing the model keeps those links and costs nothing on supported profiles.

## 5. SID lineage ledger (neutral)

The released baseline is `SEALED:basics/uuid.adoc`. O1 and Shape 2A SIDs were drafts and never released, but their predecessors are listed so reviewers can follow the bumps.

| Sealed or draft SID | O1-B SID | Change |
|---|---|---|
| `dsn~uuid-spec~2` | `dsn~uuid-spec~3` | "produces" → "generates a fresh"; the result is a uProtocol UUID |
| `req~uuid-type~2` | `req~uuid-type~3` | two-field implementation → bit-for-bit exposure of a candidate |
| `req~uuid-hex-and-dash-read~1` | `dsn~uuid-hex-and-dash-read-available~1`, `dsn~uuid-hex-and-dash-read~1` (anchor alias kept), `dsn~uuid-hex-and-dash-read-malformed~1`, `dsn~uuid-hex-and-dash-read-invalid~1` | split by outcome; **behavior change:** a standalone non-v7 read now fails |
| `req~uuid-proto-read~1` | `dsn~uuid-proto-read-available~1`, `dsn~uuid-proto-read~1` (alias), `dsn~uuid-proto-read-invalid~1`, plus wire `dsn~uuid-wire-read-available~1`, `dsn~uuid-wire-read~1`, `dsn~uuid-wire-read-malformed~1`, `dsn~uuid-wire-read-invalid~1` | message and wire paths separated; **behavior change:** non-v7 fails |
| `req~uuid-hex-and-dash-write~1` | `dsn~uuid-hex-and-dash-write-available~1`, `dsn~uuid-hex-and-dash-write~1` (alias), `dsn~uuid-hex-and-dash-write-invalid~1` | **behavior change:** canonical lowercase output; an invalid candidate fails |
| `req~uuid-proto-write~1` | `dsn~uuid-proto-write-available~1`, `dsn~uuid-proto-write~1` (alias), `dsn~uuid-proto-write-invalid~1`, plus `dsn~uuid-wire-write-available~1`, `dsn~uuid-wire-write~1`, `dsn~uuid-wire-write-invalid~1` | message and wire separated |
| O1 `def~uuid~1` | `def~uuid~2` | UUIDv7 universe → valid subset (M1) |
| O1 `def~uuid-data-model~1` | `def~uuid-data-model~2` (+ anchor `def-uuid-candidate`) | names the UUID candidate |
| O1 `def~uuid-valid~1` | `def~uuid-valid~2` | predicate on a candidate |
| O1 `def~uuid-generator~1` | `def~uuid-generator~2` | continuing logical source, attempts, commit order, scope |
| O1 `def~uuid-wall-clock-reading~1` | `def~uuid-wall-clock-reading~2` | RFC 9562 §5.7, rounding toward the past |
| (none) | `def~uuid-current-reading~1`, `def~uuid-latest-observation~1`, `def~uuid-candidate-input~1` | new definitions |
| O1 `dsn~uuid-unix-ms~2` | `dsn~uuid-unix-ms~3` | trigger is the attempt's current usable reading |
| O1 `dsn~uuid-unix-ms-fallback~1` | `dsn~uuid-unix-ms-fallback~2` | permission on issuance, with the latest observation |
| O1 `dsn~uuid-unix-ms-required~1` | `dsn~uuid-unix-ms-required~2` | baseline prohibition with a named exception |
| (none) | `dsn~uuid-unix-ms-retained~1` | exact-carry duty split from the permission |
| O1 `dsn~uuid-generator-scope~1` | `dsn~uuid-generator-scope~2` | one observable, needs `dsn,uman` |
| O1 `dsn~uuid-monotonic~2` | `dsn~uuid-monotonic~3` | UAttributes scope, needs `dsn,uman` |
| O1 `req~uuid-read~1`, `req~uuid-read-failure~1`, `req~uuid-write~1`, `req~uuid-write-failure~1` | informative summary tables | duplicate umbrellas removed (M4) |
| O1 `req~uuid-checked-ops~1`, `req~uuid-unchecked-ops~1` | `dsn~uuid-read-recoverable~1`, `dsn~uuid-write-recoverable~1`, `dsn~uuid-read-convenience~1`, `dsn~uuid-write-convenience~1` | split read from write, real shared targets |
| O1 `req~uuid-storage~1`, `req~uuid-prevent-invalid~1` | removed | grants with no duty to relax (M6); silence keeps both choices open |
| O1 `def~uuid-read~1`, `def~uuid-write~1`, `def~uuid-proto-message~1` | `~2` each | candidate-input domain, three kinds, whole-input wire bytes |

All sealed anchors survive: `uuid-overview`, `data-model-definition`, `uuid-data-model`, `dsn-uuid-spec`, `req-uuid-type`, and inline aliases `req-uuid-{hex-and-dash,proto}-{read,write}`. Anchor aliases preserve navigation only and do not imply that the old SID survives.

## 6. Sibling safety files: MUST, SHOULD and MAY changes

These files are outside this deliverable's write scope. Each change is classified now with a concrete remedy, under the no-deferral rule.

### MUST change

1. **TTL quiet-interval lag.** `SEALED:safety/requirements/up-rust/up-l1/route-observation/servicing-period-and-ttl-admission.adoc` `req~ssr-qos-ttl~1` (L520–533) and `SEALED:safety/elements/up-rust/assumptions-of-use/timing-budgets-and-fit.adoc` `aou~seooc-allow-ttl-early-last-good-time~1` (L380–382) bound early expiry by outage duration. The correct bound is carried-sample age, as `req~ssr-qos-ttl-not-early~2` (`ttl-judgement-and-rounding.adoc` L486–496) already states. Counterexample: sample at 1,000 ms, quiet to 61,000 ms, fault, issue at 61,001 ms carrying 1,000 ms; a 1 ms outage shifts expiry 60,001 ms early, and a 500 ms TTL is already expired at issue. Remedy: make `req~ssr-qos-ttl-not-early~2` the single owner, and restate the admission rule and the AoU budget as "age of the carried sample, including quiet time before the outage". Bump both SIDs.
2. **Issuer-wide output uniqueness.** `SEALED:basics/uattributes.adoc` `dsn~up-attributes-id~3` (L302) is categorical across restarts. `req~ssr-ids-unique~1` checks only per-generator input tuples, which proves neither injective packing of the 74 bits nor cross-route or cross-restart disjointness. At one fixed millisecond only 2^74 suffixes exist, which is room for at most 2^10 = 1,024 disjoint full 2^64 periods. Remedy, in two parts. (a) The neutral `uattributes.adoc` states whether the creator's rule is deterministic uniqueness or fresh generation with a stated residual. (b) The UUID overlay adds an item binding the 74-bit packing as an injective function of `(route sequence counter value, route seeded value)` and its route separation. Part (b) needs the actual packing from the implementation, so this deliverable does not invent it.
3. **Exterior prose input domain.** `SEALED:safety/requirements/up-rust/basics/error_model/serialized-release-and-error-format.adoc` `#ssr-runtime-input-domain` (L482) is bare prose that `req~ssr-refuse-no-panic~1` and `req~ssr-refuse-no-abort~1` import. Remedy: move it into a `def~ssr-runtime-input-domain~1` item and link it from both requirements. CV1 in the UUID overlay depends on that domain.
4. **Exhausted response generator.** An RPC server whose response route generator has issued its 2^64-th ID cannot also produce the error answer that the response rules demand. Remedy in the up-l2 server overlay: separate "attempt to construct", "submit a constructed answer" and "count one unsent answer", as the dispatcher and streamer chapters already do.

### SHOULD change

1. **Mode-entry range usability link.** `SEALED:safety/requirements/up-rust/up-l1/runtime/mode-entry.adoc` `req~ssr-mode-entry-clock-unreadable-refused~1` (L541) should link `req~ssr-ids-unusable-reading-unreadable~1` beside "cannot be read". This is SHOULD, not MUST, because the new UUID item already includes the runtime-entry read in its subject, so behavior is decided without the link. The link closes the reverse navigation only.
2. **TTL 64 ms remark.** `ttl-judgement-and-rounding.adoc` L497 and `servicing-period-and-ttl-admission.adoc` L533 say that a frame can be refused "by up to 64 ms more" in the narrowed model. With exact carry the extra early refusal is 0 ms. The bound stays true but is no longer tight. Reword to "no additional early refusal from carried time" and retitle the link text "Exact carry, bucketed accounting".
3. **README summary.** `SEALED:safety/requirements/up-rust/basics/README.adoc` L57 should mention the overlay matrix and the recoverable-only conversions.
4. **CloudEvents anchors.** `SEALED:up-l1/bindings/cloudevents.adoc` L282 links `#uuid-overview` as "UUID version enforcement", a table that O1-B removes. Retarget it to `#dsn-uuid-hex-and-dash-read-invalid` for inbound non-v7 rejection. L1140 and L282 rely on `#req-uuid-hex-and-dash-read` for case-insensitive exact reconstruction, which the alias keeps and `dsn~uuid-hex-and-dash-read~1` now states explicitly.

### MAY change

1. **Restore the increase within one millisecond.** Packing the route sequence counter into the leading `rand_a` bits would remove departure trigger (b). Trigger (a), a backward reading, remains, because the neutral current-reading duty forces it.
2. **Delete the 32-bit model.** This is possible now that it is fixed, but it costs SB1–SB7, SBG1 and eight incoming links. Not recommended.
3. **Joint review matrix location.** The safety-overlay triad (section 4.3) recommends keeping the joint matrix outside normative pages. This deliverable places it in the overlay as informative navigation, as Root's brief directs. Either location is consistent with the one-way import rule, since the neutral chapter has no back-link.

## 7. Corpus and fixture migration ledger

| Artifact | Current behavior | Required change |
|---|---|---|
| `SEALED:basics/uuid_string_serialization.feature` scenario 1 (`[utest->req~uuid-hex-and-dash-write~1]`, `read~1`) | round trip of a valid v7 | Retag to `dsn~uuid-hex-and-dash-write~1` and `dsn~uuid-hex-and-dash-read~1`. Add an uppercase input expecting identical bits and a lowercase write. |
| same file, scenario 2 (malformed strings) | tagged `req~uuid-hex-and-dash-read~1` | Retag to `dsn~uuid-hex-and-dash-read-malformed~1`. Cases match `example-uuid-malformed-strings`. Add a leading-space case. |
| new scenario | none | `dsn~uuid-hex-and-dash-read-invalid~1`: `0190f0a4-1b2c-4d3e-8f40-123456789abc` and `0190f0a4-1b2c-7d3e-4f40-123456789abc` fail. This reverses the sealed v4 acceptance. |
| `SEALED:basics/uuid_protobuf_serialization.feature` | wire round trip, external byte sequences | Retag to `dsn~uuid-wire-write~1` and `dsn~uuid-wire-read~1` (and the message pair). Add `M L 18 01` and `Z M L` (valid), plus `M Z L` and empty (invalid), plus `M L 09` (malformed), as in `example-uuid-wire-bytes` and `example-uuid-empty-wire`. |
| `SEALED:basics/uattributes_uuid_validation.feature` | "UAttributes.id is parsed from <uuid_string>" before `UTransport.send` | Under O1-B a v7-only read rejects these strings before the send under test. Build the invalid `msb` and `lsb` directly at the fixture boundary (raw candidate in the `UAttributes` message), keep a valid v7 send as the control, and keep malformed-wire failures separate from version mismatches. |
| new tests | none | Generation: the full `example-uuid-clock-trace`, a cold start with and without an initialization reading, and out-of-range readings. Reporting: a recoverable-only library passes; a library with both forms passes; a convenience form that rejects valid uppercase input fails `dsn~uuid-hex-and-dash-read~1`; a write that fails after touching the destination fails `req~failed-operation-no-output~1`. |
| Safety UF1, UF5, UF6, IDG3, CV1, SB5, SBG1 | see section 3 | Implement the new and updated cases. |

## 8. Verification performed

* `asciidoctor -S secure -o -`, default and `-a env-github`, on all three AsciiDoc deliverables: zero errors and zero warnings. The only verbose-mode diagnostic is the `mermaid` listing style at DEBUG level, which the sealed chapters share.
* Python check (`TMPDIR=/var/tmp python3 -B`). It found no duplicate IDs. Every internal `<<…>>` resolves. Every `xref:error_model.adoc#…` in the UUID chapter resolves in the addendum. Every `xref:../../../../basics/uuid.adoc#…` and `…/basics/error_model.adoc#…` in the overlay resolves. All sealed anchors are preserved in both chapters. All 47 sealed safety SIDs survive. Every rule-id label matches its `oft-sid`. Keyword and `oft-needs` pairing follows Charter Part II.3. Every item is one paragraph. No bold keyword appears outside an item, and no `oft-covers` appears anywhere. C1 grep, em-dash grep and "governed by" grep are clean on both neutral files.
* Numeric checks: version and variant shifts, the signed reading and the arithmetic shift of -2, the timestamp 1722024205100 = 2024-07-26T20:03:25.100Z, wrong-version and wrong-variant fields, the +2^60 digit change, the 36 ms counterexample, dash indexes and all 8 caret marks, the string grammar on every gallery case, and the wire bytes recomputed from `msb` and `lsb`.
* `libprotoc 35.1 --decode=uprotocol.v1.UUID` on the sealed `uuid.proto`: `M L`, `L M`, `M L 18 01` and `Z M L` decode to the listed halves; `M Z L` gives `msb = 0`; `M L 09` fails to parse; empty decodes to zeros.
