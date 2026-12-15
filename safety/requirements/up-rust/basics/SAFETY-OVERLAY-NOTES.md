# O1-C3 safety overlay notes

Option O1-C3, "Rust-Reference Ultra-Scannable O1-C + Inline Worked Examples + Streamlined Hardened Safety Overlay". This is a candidate. It has no source acceptance and no review verdict. Paths:

- Neutral chapter: [basics/uuid.adoc](basics/uuid.adoc)
- Overlay: [safety/requirements/up-rust/basics/uuid.adoc](safety/requirements/up-rust/basics/uuid.adoc)
- Direct baseline: O1-C `o1-v2-options-20261215/o1c-crisp-table-boundary/` (the Owner's preferred base). Release baseline for lineage: sealed v3 `stitched-stage5-sealed-v3`.

## 1. Owner feedback and how O1-C3 closes it

| Owner point | Where O1-C3 closes it |
|---|---|
| "`UUID type` vs. `Valid uProtocol UUID` read fuzzy" | The jargon "UUID candidate" is gone. §1 now has three concrete names. **128-bit value** (`def~uuid-128-bit-value~1`) is the data, with `msb` bits 0–63 and `lsb` bits 64–127. **Valid uProtocol UUID** (`def~uuid-valid~2`) is a property of that data: version `0b0111`, variant `0b10`. Its new final clause says explicitly that a `UUID` type value is valid when the 128-bit value it denotes is. The **`UUID` type** (`req~uuid-type~3`) is the code. An informative table in Overview gives each name's kind of thing: *Data*, *Property of data*, *Code*. The two-row table `[[uuid-type-designs]]` sits right after `req~uuid-type~3` and contrasts a valid-only type with a permissive 128-bit container, such as a type generated from `uuid.proto`. It shows where validity is checked and why the invalid-value write rules bind only the permissive design. |
| Keep O1-C's self-contained local reporting and Clock Decision Table | Kept unchanged in force: `=== Clock readings` with its four issue rules and decision table, `=== Issue order`, the standalone-scope note, §3.1 Reading, §3.2 Writing and §3.3 Reporting. §3.3 keeps local `recoverable` and `convenience` definitions, with no link to `error_model.adoc`. Each status leaf and its no-delivery leaf stay paired. The no-delivery read leaves now say "a failed … read", in place of "a … read that fails", so each pair scans in parallel. |
| Put worked examples right under the rules they illustrate | §1 has the bit layout with the `unix_ts_ms` decode (`example-uuid-bit-layout`) and a four-row version and variant check table (`example-uuid-version-variant`). §2.1 has the rollback and outage trace right under the Clock Decision Table (`example-uuid-generation-trace`). §3.1.1 has malformed strings and well-formed invalid, valid and uppercase strings (`example-uuid-malformed-strings`, `example-uuid-invalid-strings`). §3.1.2 has wire vectors for field order, unknown fields, a duplicate tag in both orders, truncation and empty input (`example-uuid-wire-encodings`). The string and wire grammar boxes stay right after their definitions. |
| Replace the closing §4 dump | §4 "End-to-end quick reference" is a single lookup table: situation, outcome, owning rules and a link to the worked example. It repeats no vector. Each row restates its rules faithfully and adds no obligation. |
| Matching section numbers | Reading and Writing now come in the order string, wire, message, so wire bytes are §3.1.2 and §3.2.2. Both outcome tables use the same row order. |

## 2. Why the neutral boundary leaks nothing (C1, Charter v3)

- **Deletion invariance.** If the whole `safety/` tree is deleted, every rule, term, example and test oracle in `basics/uuid.adoc` still decides its cases. The strict case-insensitive grep for `safety|asil|seooc|rust|up-rust|panic|heap|no_std|abort` finds nothing in `basics/uuid.adoc`. The chapter has no link into `safety/` or `error_model.adoc`, and contains no em dash.
- **Force placement.** The BCP 14 keywords appear only inside `req~`/`dsn~` items, one keyword per item. Trace needs follow the profile: `MUST`/`MUST NOT` take `impl,utest`, `SHOULD` takes `dsn,uman` and `MAY` takes `uman`. The verify script checks this.
- **Neutral choices stay neutral.** The base leaves three freedoms: retaining a reading or not, following the increase recommendation or not, and offering convenience operations or not. It never names the element. The overlay fixes the element's choice for each, in its own items.
- **One-way imports.** The overlay has 34 cross-doc `xref:../../../../basics/uuid.adoc#…` links to 20 distinct anchors, and all of them resolve. No `oft-covers` runs from `safety/` to `basics/`.

## 3. Overlay changes (streamlined from O1-C)

| Change | Location |
|---|---|
| **Neutral-to-safety disposition table up front.** New `== Neutral-to-safety disposition` (`[[sec-ssr-ids-neutral-dispositions]]`) before the first technical section. It has 12 rows in two groups. Generation rows: UUIDv7, current-reading value, the no-reading prohibition met through the exception, the outage `MAY` taken, the retained-reading value, the setup and runtime range bridges, scope `SHOULD`, concurrency `SHOULD`, the increase `SHOULD` disposition, and the 32-bit model exclusion. Representation rows: reads and writes taken as stated, and the convenience `MAY` declined. Each row names the overlay item and its evidence case. It replaces O1-C's five-row table inside the joint section | Section after the preamble |
| Preamble boundary sentence links the new disposition section | Preamble |
| Joint section intro points to the disposition table instead of repeating it | `[[sec-ssr-ids-joint-conformance]]` |
| Kept verbatim from O1-C: emitted timestamp, latest-observed update, sequence advance, emitted suffix distinctness, setup and runtime range bridges, scope, concurrency and increase statements, recoverable-only lock, `req~ssr-ids-seq32-not-configured~1`, the 32-bit exclusion WARNING, the cross-layer boundary note and JC1–JC6 | Joint section, seq32 section |

The safety SID set is identical to O1-C: 58 SIDs, comprising the 47 sealed SIDs verbatim plus O1-C's 11 `ssr-ids-*` joint-conformance SIDs. All sealed anchors survive. Exactly four sealed lines differ from the sealed text, the same four that O1-C changed: the preamble boundary, the `dsn~uuid-spec~3` intro, the *Restarts* parenthetical and the `req~ssr-ids-uuidv7~1` link. No SID changes revision in the overlay.

## 4. Sibling corpus edits (same acceptance batch)

The write scope here is limited to these three files, so these edits are specified for the acceptance batch rather than applied. Each is a defect or cohesion gap with a named home. None is deferred to a later round.

### MUST change

| Home | Edit | Why |
|---|---|---|
| `up-l1/route-observation/servicing-period-and-ttl-admission.adoc`, paragraph after `req~ssr-qos-ttl~1` | Replace "by up to the time the clock was unreadable" with the age of the carried sample, quiet interval included, citing `req~ssr-qos-ttl-not-early~2` | Contradicts the sample-age bound. `1,000 → 61,000 → 61,001` shifts by `60,001 ms` after a `1 ms` outage |
| `elements/up-rust/assumptions-of-use/timing-budgets-and-fit.adoc`, `aou~seooc-allow-ttl-early-last-good-time~1` | Same correction in the normative body, so the item bumps from `~1` to `~2` | Otherwise the integrator budget understates the early-expiry allowance |
| `up-l1/bindings/cloudevents.adoc` | Keep `#req-uuid-hex-and-dash-read` (the alias resolves). Repoint the "UUID version enforcement" text from `#uuid-overview` to `#uuid-standalone-scope` | The sealed version-enforcement table is gone. Its standalone row is now §3's scope note |
| `basics/uattributes.adoc` | Anchors `#req-uuid-hex-and-dash-read`, `#req-uuid-proto-read` and `#data-model-definition` resolve through aliases. Check that no surrounding text claims that standalone reads accept v4 | Standalone reads become v7-only |
| `basics/uattributes_uuid_validation.feature` | Build invalid IDs from `MSB <msb>`/`LSB <lsb>` directly, and keep a valid v7 control row | A v7-only reader otherwise fails the Given step before send validation runs |
| `basics/uuid_string_serialization.feature` | Retag to `dsn~uuid-hex-and-dash-write~1`, `dsn~uuid-hex-and-dash-read~2` and `-malformed~1`. Add rows for v4 and wrong variant (`-read-invalid~1`), the uppercase baseline (exact bits) and the `9`-variant value, and an invalid-write row with no delivery for permissive types | New SIDs, new rejection domain, canonical lowercase output |
| `basics/uuid_protobuf_serialization.feature` | Retag to `dsn~uuid-wire-write~1`/`dsn~uuid-wire-read~1` and add `dsn~uuid-proto-read~1`. Add the §3.1.2 rows: reversed, unknown field, duplicate `msb` in both orders, truncated, empty | Malformed and invalid wire input gain owners. Tests compare decoded halves, not bytes |

### SHOULD change

| Home | Edit | Why |
|---|---|---|
| `up-l1/runtime/mode-entry.adoc` case ME21 | Add setup readings `-1` and `2^48` with neighbors `0` and `2^48 − 1`, or cross-reference JC3 | Shared evidence for `req~ssr-ids-setup-clock-range~1` |
| Overlay cases UF1 and UF3 | Cite JC1/JC2 as output-level evidence beside the input-tuple checks. This changes text only; the SIDs stay | Makes the gap closure visible in those cases |
| `basics/error_model/serialized-release-and-error-format.adoc`, `ssr-runtime-input-domain` | Move the input domain into a linked `def~` item | Imported by `req~ssr-refuse-no-panic~1` and `no-abort~1`, and prose has no import force |
| `up-l2` RPC server response production | Separate the attempt-to-construct, submit and count-unsent duties when the response route's generator is exhausted | A composition gap that belongs to the RPC server chapter |

### Out of scope or non-defect

- **Categorical uniqueness in `dsn~up-attributes-id~3` versus the probabilistic residual.** This is a base content question owned by `uattributes.adoc`. The overlay's boundary note states the bound and names the owner. O1-C3 does not change UAttributes.
- **The neutral increase `SHOULD` is not a safety mechanism.** Correlation relies on equality only, so a recorded disposition is enough and no safety deviation exists.

## 5. SID lineage

Revision policy (unchanged from O1-C): a SID changes revision exactly once for any change in meaning relative to the latest tracked text, an editorial change keeps the SID, and new concepts start at `~1`.

### O1-C3 delta relative to O1-C

| O1-C | O1-C3 | Change |
|---|---|---|
| `def~uuid-candidate~1` | `def~uuid-128-bit-value~1` | Concept renamed to "128-bit value", with the same denotation. New SID because the SID name carried the dropped term. Alias anchors `def-uuid-candidate` and `def-uuid-data-model` are kept on its rule-id line |
| `def~uuid-valid~1` | `def~uuid-valid~2` | Same set of valid 128-bit values. Adds the clause that a `UUID` type value is valid when its denoted 128-bit value is. The rules already relied on this reading, but it was implicit |
| All other 44 basics SIDs | Unchanged | Editorial only: "UUID candidate" became "128-bit value", "candidate input" became "input", read leaves now say "a failed … read", and Reading and Writing are reordered |
| `uuid-examples` gallery and anchors `example-uuid-valid`, `-wrong-version`, `-wrong-variant` | §4 quick reference and `example-uuid-version-variant`, `example-uuid-invalid-strings` | Informative only. Vectors moved inline. None of these anchors was sealed and none has an incoming link |

### Sealed v3 to O1-C3 (basics/uuid.adoc)

| Sealed | O1-C3 | Change |
|---|---|---|
| `dsn~uuid-spec~2` | `dsn~uuid-spec~3` | Bound to issue by UUID generation for UAttributes |
| `req~uuid-type~2` | `req~uuid-type~3` | Bit-for-bit exposure of a 128-bit value |
| `req~uuid-proto-read~1` | `dsn~uuid-proto-read~1` + `-invalid~1`, `-no-delivery~1` | v4 acceptance removed (deliberate). Alias `req-uuid-proto-read` kept |
| `req~uuid-hex-and-dash-read~1` | `dsn~uuid-hex-and-dash-read~2` + `-malformed~1`, `-invalid~1`, `-no-delivery~1` | Exact bits required, v4 rejected. Alias kept |
| `req~uuid-proto-write~1` | `dsn~uuid-proto-write~1` + `-invalid~2`, `-no-delivery~1` | Status split from delivery. Alias kept |
| `req~uuid-hex-and-dash-write~1` | `dsn~uuid-hex-and-dash-write~1` + `-invalid~2`, `-no-delivery~1` | Canonical lowercase (deliberate). Alias kept |
| none | `def~uuid-128-bit-value~1`, `def~uuid-valid~2`, `def~uuid-generation~1`, `def~uuid-generator~2`, `def~uuid-wall-clock-reading~1`, `def~uuid-current-reading~1`, `def~uuid-retained-reading~1`, `def~uuid-hex-and-dash~1`, `def~uuid-proto-message~1`, `def~uuid-read~2`, `def~uuid-write~2`, `def~uuid-recoverable-operation~1`, `def~uuid-convenience-operation~1` | Definitions, with lineage through O1 and O1-C as recorded in O1-C §5 |
| none | `dsn~uuid-unix-ms~3`, `-required~2`, `-fallback~2`, `-retained~1`; `dsn~uuid-generator-scope~2`, `-concurrency~1`, `dsn~uuid-monotonic~3` | Generation rules, as in O1-C |
| none | `dsn~uuid-wire-read~1`, `-malformed~1`, `-invalid~1`, `-no-delivery~1`; `dsn~uuid-wire-write~1`, `-invalid~1`, `-no-delivery~1` | Direct or composed wire conversion, as in O1-C |
| none | `dsn~uuid-read-recoverable~1`, `dsn~uuid-write-recoverable~1`, `dsn~uuid-recoverable-default~1`, `dsn~uuid-convenience-ops~1` | Local reporting, as in O1-C |

Incoming anchors kept: `uuid-overview`, `data-model-definition`, `uuid-data-model`, `def-uuid-data-model`, `dsn-uuid-spec`, `req-uuid-type`, `req-uuid-proto-read`, `req-uuid-hex-and-dash-read`, `req-uuid-proto-write`, `req-uuid-hex-and-dash-write`, `uuid-generation`, `uuid-representations`, `uuid-standalone-scope`, plus all O1-C rule anchors and section anchors (`uuid-clock-readings`, `uuid-issue-order`, `uuid-reading`, `uuid-writing`, `uuid-failure-reporting`).

## 6. Deliberate base changes needing an explicit owner record at acceptance

1. Standalone reads become v7-only, reversing the sealed v4 acceptance.
2. The hex-and-dash write emits canonical lowercase.
3. A wire read and a wire write are required, either directly or composed with the protobuf runtime.

Each is classified as an intentional versioned change, with the fixture migrations listed in §4. None is left open.

## 7. Verification run (2026-12-15)

- `asciidoctor -S secure -v --failure-level=WARN`, standard and `-a env-github`, on both `.adoc` files: exit 0 with no warnings. The only diagnostic is the DEBUG "unknown style for listing block: mermaid", which also appears for O1-C and sealed v3.
- Python (`TMPDIR=/var/tmp python3 -B`), all checks pass:
  - zero duplicate IDs (basics 80, overlay 110);
  - all internal `<<…>>` targets resolve (57 and 93);
  - all 34 cross-doc basics xrefs resolve;
  - 13 legacy and incoming anchors survive;
  - the 47 sealed SIDs and all sealed anchors survive;
  - one keyword per item, with profile trace needs;
  - no keyword outside items;
  - the strict C1 grep is clean;
  - bit, shift and caret checks pass: version index 14, variant index 19, hyphens at 8/13/18/23, `+2^60`, two's complement;
  - timestamp `0x0190f0a41b2c = 1722024205100 ms = 2024-07-26T20:03:25.100Z`;
  - all six wire vectors decode as stated with `libprotoc 35.1` against the sealed `uuid.proto`: truncated fails, empty gives Nil, and the last `msb` wins in both orders;
  - the 32-bit exclusion `k = −1 → 36 ms`, the TTL lag `60,001 ms` and the `2^10` period bound check out.
