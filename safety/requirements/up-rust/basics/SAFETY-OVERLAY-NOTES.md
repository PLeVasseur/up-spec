# O1-C1 safety overlay notes

Option O1-C1, "Tightened O1-C + Crystal-Clear Type Model + Crisp O1 Opening". This is a candidate. It has no source acceptance and no review verdict.

- Neutral chapter: [basics/uuid.adoc](basics/uuid.adoc)
- Overlay: [safety/requirements/up-rust/basics/uuid.adoc](safety/requirements/up-rust/basics/uuid.adoc)
- Direct baseline: O1-C (`o1-v2-options-20261215/o1c-crisp-table-boundary/`). Release baseline for lineage: sealed v3 (`stitched-stage5-sealed-v3`).

## 1. The type model: three plain terms

This answers the Owner's question: *"What's the true distinction between `UUID type` and `Valid uProtocol UUID`?"*

| Term | What it is | Where defined |
|---|---|---|
| **128-bit value** | Any 128 bits, numbered 0 to 127, viewed as `msb` (bits 0–63) and `lsb` (bits 64–127) | `def~uuid-data-model~2` |
| **Valid uProtocol UUID** | A 128-bit value whose version field holds `0b0111` (7) and whose variant field holds `0b10` | `def~uuid-valid~1` |
| **`UUID` type** | The library's in-memory data type. Each value denotes one 128-bit value and exposes its `msb` and `lsb` | `req~uuid-type~3` |

The NOTE beside `req~uuid-type~3` states the distinction: a `UUID` type value is valid only if the 128-bit value it denotes is valid. A library's `UUID` type either holds only valid uProtocol UUIDs (typically by checking validity at construction), or, like a generated protobuf struct, can hold any 128-bit value. The guard "whose `UUID` type can hold a value that is not a valid uProtocol UUID" marks the rules that bind only the second kind of library.

The abstract term "UUID candidate" is gone from rendered text. Wherever a rule needs an invalid value, it says "a 128-bit value that is not a valid uProtocol UUID". No term is defined in terms of itself.

## 2. O1-C → O1-C1 delta

### basics/uuid.adoc (741 → 689 lines)

| Change | Detail |
|---|---|
| Crisp opening restored | Two sentences plus the `UAttributes` NOTE (`id`, `requestId` as a copy of the request's `id`, positive `ttl` counted from the time in the message's own `id`) sit above the TOC. Anchor `uuid-overview` now marks the opening paragraph. The `== Overview` section and its three-tier table are cut |
| Sections | 1 Data model · 2 Generation (2.1 Clock readings with the decision table, 2.2 Issue order) · 3 Representations (scope note, 3.1 Reading, 3.2 Writing, 3.3 Failure reporting with local `recoverable` / `convenience` definitions) · 4 Examples |
| Data model order | Data-model definition → diagram → validity definition → bit-layout example → `UUID` type rule with the type-model NOTE and the bit-for-bit NOTE. Validity is now defined before the type rule that the NOTE explains |
| `def~uuid-candidate~1` → `def~uuid-data-model~2` | Same denotation under the plain term "128-bit value". The primary anchor is `def-uuid-data-model`, the sealed-era name. `def-uuid-candidate` stays as a hidden alias |
| Terminology in 8 kept items | `def~uuid-valid~1`, `req~uuid-type~3`, `def~uuid-hex-and-dash~1`, `def~uuid-proto-message~1`, `def~uuid-read~2` ("from an input" in place of "from a candidate input"), and the three `-read-invalid~1` leaves. The verify script normalizes the term swap and finds each body otherwise byte-identical to O1-C. SIDs, titles, needs and keywords are unchanged |
| Tightened informative text | Clock table, read table and write table use one source line per row, with shorter cells. The scope note, wire NOTE, increase NOTE, round-trip NOTE, convenience NOTE and the example prose are shortened. Every claim, link, value and vector is kept |

No normative item was added, removed, split, merged or changed in force. All 9 Style A example boxes and all their vectors are kept.

**Line count, stated plainly.** The trim is 52 lines, not the 120–160 the brief targeted. 46 items × 9 source lines (the house `[.rule-id]` plus `[.specitem]` block) account for about 414 of the 689 lines. Nearly all the rest is the nine verified examples, the three outcome tables, the diagram and short notes, all of which the brief protects. Cutting further would mean dropping `[.rule-id]` lines, examples or sub-headings. Charter v3 Part II.6 also forbids line-count ceilings, so I stopped at the point where only prose was cut.

### safety/requirements/up-rust/basics/uuid.adoc (1419 → 1419 lines)

| Line | Change |
|---|---|
| Preamble boundary | `#uuid-overview` is now labeled "the UUID chapter". New link to `#data-model-definition` for validity. The generation and representation links are kept |
| Joint-conformance intro | Two sentences tightened. Same meaning: the items bind generator state to issued bits and record each neutral choice, and none covers a neutral item |
| Boundaries NOTE | "records" → "carries". "exclude equal outputs within one period … only" → "exclude equal IDs only within one period …" |

All 58 item blocks are byte-identical to O1-C. All 47 sealed SIDs are present. Relative to sealed, only O1-C's two documented cosmetic item edits differ (`req~ssr-ids-uuidv7~1` link, and the `def~ssr-ids-generator-input~2` *Restarts* parenthetical). All 26 cross-doc links (18 distinct anchors) resolve into O1-C1.

Two sealed items, `def~ssr-ids-generator-input~2` and `def~ssr-ids-collision-exposure-basis~1`, have multi-paragraph bodies. That breaks Charter II.1 (OFT exports only the first paragraph). They are kept verbatim because the SIDs must stay byte-stable. The fix is assigned below as a MUST.

## 3. Sibling edits (same acceptance batch; outside this write scope)

### MUST

| Home | Edit | Why |
|---|---|---|
| `up-l1/route-observation/servicing-period-and-ttl-admission.adoc`, paragraph after `req~ssr-qos-ttl~1` (L532) | Replace "by up to the time the clock was unreadable" with the carried-sample age, citing `req~ssr-qos-ttl-not-early~2` | Contradicts L496. `1,000 → 61,000 → 61,001` gives a `60,001 ms` shift after a `1 ms` outage |
| `elements/up-rust/assumptions-of-use/timing-budgets-and-fit.adoc`, `aou~seooc-allow-ttl-early-last-good-time~1` | Same correction, `~1 → ~2` | Integrator budget understates early expiry |
| `up-l1/bindings/cloudevents.adoc` L177, L282, L1140 | Keep `#req-uuid-hex-and-dash-read` (alias resolves). Repoint L282 "UUID version enforcement" from `#uuid-overview` to `#uuid-standalone-scope` | The sealed enforcement table is gone, and `#uuid-overview` now marks the opening paragraph |
| `basics/uattributes.adoc` L348, L817 | Confirm `#req-uuid-hex-and-dash-read`, `#req-uuid-proto-read` and `#data-model-definition` resolve (they do). Remove any claim that standalone reads accept v4 | Standalone reads are v7-only |
| `basics/uattributes_uuid_validation.feature` | Build invalid `id` bits from `msb`/`lsb` directly. Keep a valid v7 control row | A v7-only reader fails the string Given step before send validation runs |
| `basics/uuid_string_serialization.feature` | Retag to `dsn~uuid-hex-and-dash-write~1`, `dsn~uuid-hex-and-dash-read~2`, `-malformed~1`, `-invalid~1`. Add v4, wrong-variant, uppercase round-trip and invalid-write no-delivery rows | New SIDs and the canonical lowercase output |
| `basics/uuid_protobuf_serialization.feature` | Retag to `dsn~uuid-wire-write~1` / `dsn~uuid-wire-read~1`, add `dsn~uuid-proto-read~1`, and add the §4 wire rows (reversed, unknown field, last `msb` wins, truncated, empty, v4) | Malformed and invalid wire input gain owners. Compare decoded halves, never bytes |
| Overlay, sealed `def~ssr-ids-generator-input~2` and `def~ssr-ids-collision-exposure-basis~1` | Make each body one paragraph, moving the extra paragraphs to linked informative text or a new item, with a SID bump and a lineage entry | Charter II.1 export integrity. OFT drops everything after the first paragraph |

### SHOULD

| Home | Edit | Why |
|---|---|---|
| `up-l1/runtime/mode-entry.adoc` ME21 | Add setup readings `-1` and `2^48` with neighbors `0` and `2^48 − 1`, or cross-reference JC3 | Shared evidence for `req~ssr-ids-setup-clock-range~1` |
| Overlay cases UF1, UF3 | Cite JC1/JC2 as output-level evidence | Makes the input-to-output closure visible |
| `basics/error_model/serialized-release-and-error-format.adoc` `ssr-runtime-input-domain` | Move the input domain into a linked `def~` item | Prose cannot be imported by `req~ssr-refuse-no-panic~1` / `no-abort~1` |
| `up-l2` RPC server response production | Separate the construct, submit and single-count-unsent duties when the route generator is exhausted | Composition gap owned by the RPC server chapter |

### MAY

- Descriptive `Refines::` rows in the overlay pointing to neutral anchors (navigation only).
- Add JC1–JC6 to the `safety/profiles/up-rust-asil-b` journey index.

### Out of scope or not a defect

- `dsn~up-attributes-id~3` categorical uniqueness versus the probabilistic residual is owned by `uattributes.adoc`. The overlay pointer states the bound and the owner.
- The neutral increase `SHOULD` is not a safety mechanism. Correlation relies on equality only, so a recorded disposition is enough.
- The overlay term "last good time" is not renamed. `req~ssr-ids-emitted-timestamp~1` already equates it with the latest retained reading.

## 4. Neutral boundary (C1)

- If the `safety/` tree is deleted, every rule, term, example and test oracle in `basics/uuid.adoc` still decides its cases. The strict grep (`safety|asil|seooc|rust|up-rust|panic|heap|no_std|abort|—|governed by`) finds nothing, and the chapter has no link into `safety/` or `error_model.adoc`.
- The base leaves three freedoms open: retaining a reading, following the increase recommendation, and offering convenience operations. The overlay fixes the element's choice for each in its own items. Imports run one way only, with no `oft-covers` from `safety/` to `basics/`.

## 5. SID lineage (basics/uuid.adoc, 46 SIDs)

The revision policy is unchanged from O1-C: a SID's revision changes once per change in meaning, editorial edits keep the SID, and new concepts start at `~1`.

| Sealed | O1 | O1-C | O1-C1 | Change |
|---|---|---|---|---|
| none | `def~uuid-data-model~1` | `def~uuid-candidate~1` | **`def~uuid-data-model~2`** | O1-C1: plain term "128-bit value". Alias `def-uuid-candidate` kept |
| `dsn~uuid-spec~2` | `~3` | `~3` | `dsn~uuid-spec~3` | Issue by UUID generation for UAttributes |
| `req~uuid-type~2` | `~3` | `~3` | `req~uuid-type~3` | Bit-for-bit exposure. O1-C1 adds the type-model NOTE (informative) |
| none | `def~uuid-valid~1` | `~1` | `def~uuid-valid~1` | Same predicate over a 128-bit value |
| `req~uuid-hex-and-dash-read~1` | `dsn~…~1` | `~2` | `dsn~uuid-hex-and-dash-read~2` + `-malformed~1`, `-invalid~1`, `-no-delivery~1` | Exact bits, v7-only. Alias kept |
| `req~uuid-proto-read~1` | `dsn~…~1` | `~1` | `dsn~uuid-proto-read~1` + `-invalid~1`, `-no-delivery~1` | v7-only. Alias kept |
| `req~uuid-hex-and-dash-write~1` | `dsn~…~1` | `~1` | `dsn~uuid-hex-and-dash-write~1` + `-invalid~2`, `-no-delivery~1` | Canonical lowercase. Alias kept |
| `req~uuid-proto-write~1` | `dsn~…~1` | `~1` | `dsn~uuid-proto-write~1` + `-invalid~2`, `-no-delivery~1` | Status split from delivery. Alias kept |
| none | various | as O1-C | unchanged | `def~uuid-generation~1`, `def~uuid-generator~2`, `def~uuid-wall-clock-reading~1`, `def~uuid-current-reading~1`, `def~uuid-retained-reading~1`, `dsn~uuid-unix-ms~3`, `-required~2`, `-fallback~2`, `-retained~1`, `dsn~uuid-generator-scope~2`, `-concurrency~1`, `dsn~uuid-monotonic~3`, `def~uuid-hex-and-dash~1`, `def~uuid-proto-message~1`, `def~uuid-read~2`, `def~uuid-write~2`, the six `dsn~uuid-wire-*`, `def~uuid-recoverable-operation~1`, `def~uuid-convenience-operation~1`, `dsn~uuid-read-recoverable~1`, `dsn~uuid-write-recoverable~1`, `dsn~uuid-recoverable-default~1`, `dsn~uuid-convenience-ops~1` |

Withdrawn before O1-C and still withdrawn: `def~uuid~1`, `req~uuid-storage~1`, `req~uuid-prevent-invalid~1`, the four `req~uuid-read/write(-failure)~1` umbrellas (now informative outcome tables), `req~uuid-checked-ops~1`, and `req~uuid-unchecked-ops~1`. Full per-SID rationale is in O1-C's notes §5.

### Forces and trace needs (basics)

| Force | Count | `oft-needs` |
|---|---|---|
| `MUST` / `MUST NOT` | 28 (21 + 7) | `impl,utest` |
| `SHOULD` | 3 (`dsn~uuid-generator-scope~2`, `dsn~uuid-generator-concurrency~1`, `dsn~uuid-monotonic~3`) | `dsn,uman` |
| `MAY` | 2 (`dsn~uuid-unix-ms-fallback~2`, `dsn~uuid-convenience-ops~1`) | `uman` |
| `def~` | 13 | omitted |

Kept incoming anchors: `uuid-overview`, `data-model-definition`, `uuid-data-model`, `def-uuid-data-model`, `def-uuid-candidate`, `dsn-uuid-spec`, `req-uuid-type`, `req-uuid-proto-read`, `req-uuid-hex-and-dash-read`, `req-uuid-proto-write`, `req-uuid-hex-and-dash-write`, `uuid-representations`, `uuid-standalone-scope`, plus every other O1-C anchor.

### Overlay

All 47 sealed SIDs are unchanged. O1-C's 11 `ssr-ids-*` additions are unchanged (see O1-C notes §5 for their needs and imports). Every import resolves into O1-C1.

## 6. Deliberate base changes needing an Owner record at acceptance (unchanged from O1-C)

1. Standalone reads are v7-only, reversing the sealed v4 acceptance.
2. The hex-and-dash write emits canonical lowercase.
3. A wire read and a wire write are required, either directly or composed with the protobuf runtime.
