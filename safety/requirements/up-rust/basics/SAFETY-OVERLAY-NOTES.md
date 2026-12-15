# O1-D1 safety overlay notes

Option O1-D1, "Natural `UUID` / `valid UUIDv7` / `UUID` Type Model + Local Reporting + §4 Gallery". This is a candidate. It has no source acceptance and no review verdict.

- Neutral chapter: [basics/uuid.adoc](basics/uuid.adoc)
- Overlay: [safety/requirements/up-rust/basics/uuid.adoc](safety/requirements/up-rust/basics/uuid.adoc)
- Direct baseline: O1-C1 (`o1c-revisions-20261215/o1c1-tight-prose/`). Architecture source: O1-C (`o1-v2-options-20261215/o1c-crisp-table-boundary/`). Release baseline for lineage: sealed v3 (`stitched-stage5-sealed-v3`).

## 1. The type model, as the Owner locked it

There is one core concept, and the other two terms are built on it.

1. **UUID** (`def~uuid-data-model~2`, anchors `#def-uuid-data-model`, `#def-uuid`, section `#data-model-definition`). A UUID is a 128-bit identifier as laid out in RFC 9562 Section 4. Its bits are numbered 0 to 127 from the most significant, and it has two halves: `msb` (bits 0 to 63) and `lsb` (bits 64 to 127). The Mermaid diagram sits just outside the item. A NOTE right after it explains why every 128-bit pattern is a UUID: RFC 9562 §4.1 gives every variant-field value a variant, and §5.9 and §5.10 define Nil and Max. So a UUIDv4 or the Nil UUID **is** a UUID, with no contradiction.
2. **Valid uProtocol UUID** (`def~uuid-valid~2`). A UUID whose version field (bits 48 to 51) is `0b0111` and whose variant field (bits 64 and 65) is `0b10`. That is the RFC 9562 §5.7 UUIDv7.
3. **`UUID` type** (`req~uuid-type~3`). A Language Library *MUST* provide a `UUID` type each of whose values holds one UUID and exposes its `msb` and `lsb` halves bit for bit. One plain NOTE follows it: the type can check validity at construction, or, like a generated protobuf struct, it can also hold a UUID that is not valid, such as Nil or a UUIDv4. The write-invalid rules bind only a library whose type can hold an invalid UUID.

Reads now take plain inputs: "a string", "a `UUID` protobuf message" and "a byte sequence". The basics chapter has **zero** occurrences of "candidate" or "128-bit value". "128-bit" survives only as an adjective ("a 128-bit identifier", "an unsigned 128-bit integer", "every 128-bit pattern").

## 2. O1-C1 → O1-D1 delta

### basics/uuid.adoc (689 → 689 lines)

| Change | Detail |
|---|---|
| Opening | Two sentences above the TOC: "A UUID is a 128-bit RFC 9562 identifier, and a valid uProtocol UUID is a UUIDv7 …", then the chapter scope. The `UAttributes` NOTE is unchanged. There is no Overview section and no taxonomy table |
| `def~uuid-data-model~2` | Rewritten as the definition of **UUID** (RFC 9562 §4 link, bit numbering, `msb`/`lsb` halves). Title changed to "UUID and its msb and lsb halves". New hidden alias `#def-uuid`. The O1-C-era alias `#def-uuid-candidate` was removed (see §6) |
| New NOTE after the diagram | Explains that every 128-bit pattern is a UUID, with RFC 9562 §4.1, §5.9 and §5.10 links. Nil and UUIDv4 are UUIDs but not valid uProtocol UUIDs |
| `def~uuid-valid~1` → `~2` | The genus is now "UUID". The set it denotes is unchanged |
| `req~uuid-type~3` | "holds one UUID and exposes that UUID's `msb` and `lsb` halves bit for bit". SID, needs and force are unchanged |
| Type NOTEs: two → one | One plain NOTE covers both kinds of type (checked at construction, or able to hold Nil or a UUIDv4) and says which kind the write-invalid rules bind. The signed-accessor illustration (`-8124473711778030916`) moved into the bit-layout example box |
| Bit-layout example | Adds the signed reading and the Max UUID (version `0xf`) next to Nil |
| Term swap in kept items | "128-bit value" → "UUID" in `def~uuid-hex-and-dash~1`, `def~uuid-proto-message~1` and the three `-read-invalid~1` leaves. "can hold a value that is not a valid uProtocol UUID … of such a value" → "can hold a UUID that is not … of such a UUID" in the seven guarded write/recoverable leaves. `def~uuid-read~2` inputs are now "a string", "a `UUID` protobuf message" and "a byte sequence". "UUID protobuf message" → "`UUID` protobuf message" throughout (item titles stay plain text) |
| Informative tables and notes | The read table column is now "Invalid UUID", and the write column "Invalid UUID, where the `UUID` type can hold one". The scope note, wire NOTE ("One UUID has many wire encodings"), convenience NOTE and the §4 valid-example prose use the same terms |

Kept from O1-C/O1-C1: `=== Clock readings` with the four-row clock decision table (header plus three cases); `=== Issue order` with the three Language Library `*SHOULD*`s (`dsn,uman`); the standalone-versus-transport scope note; Shape 2A §3.1 Reading, §3.2 Writing and §3.3 Failure reporting, with local `recoverable` and `convenience` definitions and paired status and no-delivery leaves; short layout illustrations next to each format; and the §4 gallery. All 9 examples are Style A `[TIP#example-…,caption="Example"]` boxes with unnumbered titles.

No normative item was added, removed, split or merged, and no force changed. The edits are terminology swaps with the same denotation, so every SID except `def~uuid-valid` keeps its revision. `def~uuid-valid` goes to `~2`, as the Owner locked it.

### safety/requirements/up-rust/basics/uuid.adoc (1419 → 1419 lines)

- Preamble: "validity in … `#data-model-definition`[UUID data model]" became "UUIDs and their validity in … [the UUID data model]".
- All 58 item blocks are byte-identical to O1-C1. All 47 sealed SIDs are present. Compared with sealed, only O1-C's two documented cosmetic item edits differ (`req~ssr-ids-uuidv7~1` link and the `def~ssr-ids-generator-input~2` *Restarts* parenthetical). `req~ssr-ids-seq32-not-configured~1`, the 32-bit bucket ban, is kept.
- All 26 cross-doc `xref:../../../../basics/uuid.adoc#…` links (18 distinct anchors) resolve into O1-D1.
- The word "candidate" appears in the overlay only inside sealed item text and sealed worked examples, as plain English about the next generator input. It is not a defined term, and the text stays verbatim because the SIDs must stay byte-stable.

## 3. Sibling edits (same acceptance batch; outside this write scope)

### MUST

| Home | Edit | Why |
|---|---|---|
| `up-l1/route-observation/servicing-period-and-ttl-admission.adoc`, paragraph after `req~ssr-qos-ttl~1` | Replace "by up to the time the clock was unreadable" with the age of the carried sample, citing `req~ssr-qos-ttl-not-early~2` | Contradicts the rule above it. `1,000 → 61,000 → 61,001` gives a `60,001 ms` shift after a `1 ms` outage |
| `elements/up-rust/assumptions-of-use/timing-budgets-and-fit.adoc`, `aou~seooc-allow-ttl-early-last-good-time~1` | Same correction, `~1 → ~2` | The integrator budget understates early expiry |
| `up-l1/bindings/cloudevents.adoc` | Keep `#req-uuid-hex-and-dash-read` (the alias resolves). Repoint "UUID version enforcement" from `#uuid-overview` to `#uuid-standalone-scope` | The sealed enforcement table is gone |
| `basics/uattributes.adoc` | Confirm that `#req-uuid-hex-and-dash-read`, `#req-uuid-proto-read` and `#data-model-definition` resolve (they do). Remove any claim that standalone reads accept v4. Where it says "UUID" for a v7-only field, say "valid uProtocol UUID" | Standalone reads are v7-only, and "UUID" now includes v4 and Nil |
| `basics/uattributes_uuid_validation.feature` | Build invalid `id` bits from `msb`/`lsb` directly. Keep a valid v7 control row | A v7-only reader fails the string Given step before send validation runs |
| `basics/uuid_string_serialization.feature` | Retag to `dsn~uuid-hex-and-dash-write~1`, `dsn~uuid-hex-and-dash-read~2`, `-malformed~1` and `-invalid~1`. Add rows for v4, wrong variant, uppercase round trip and invalid-write no-delivery | New SIDs and canonical lowercase output |
| `basics/uuid_protobuf_serialization.feature` | Retag to `dsn~uuid-wire-write~1` / `dsn~uuid-wire-read~1`, add `dsn~uuid-proto-read~1`, and add the §4 wire rows | Malformed and invalid wire input gain owners. Compare decoded halves, never bytes |
| Overlay, sealed `def~ssr-ids-generator-input~2` and `def~ssr-ids-collision-exposure-basis~1` | Make each body one paragraph. Move the extra paragraphs to linked informative text or a new item, with a SID bump and a lineage entry | Charter II.1: OFT exports only the first paragraph |
| Any trace or link to `def~uuid-valid~1` | Retarget to `def~uuid-valid~2` | SID revision bump |

### SHOULD

| Home | Edit | Why |
|---|---|---|
| `up-l1/runtime/mode-entry.adoc` ME21 | Add setup readings `-1` and `2^48` with their neighbors `0` and `2^48 − 1`, or cross-reference JC3 | Shared evidence for `req~ssr-ids-setup-clock-range~1` |
| Overlay cases UF1 and UF3 | Cite JC1 and JC2 as output-level evidence | Makes the closure from input to output visible |
| `basics/error_model/serialized-release-and-error-format.adoc` `ssr-runtime-input-domain` | Move the input domain into a linked `def~` item | `req~ssr-refuse-no-panic~1` and `no-abort~1` cannot import prose |
| `up-l2` RPC server response production | Separate the construct, submit and single-count-unsent duties when the route generator is exhausted | Composition gap owned by the RPC server chapter |

### MAY

- Descriptive `Refines::` rows in the overlay pointing to neutral anchors (navigation only).
- Add JC1 to JC6 to the `safety/profiles/up-rust-asil-b` journey index.

### Out of scope or not a defect

- `dsn~up-attributes-id~3`: categorical uniqueness versus the probabilistic residual belongs to `uattributes.adoc`. The overlay pointer states the bound and names that owner.
- The neutral increase `SHOULD` is not a safety mechanism. Correlation relies only on equality, so a recorded disposition is enough.
- The overlay term "last good time" is not renamed. `req~ssr-ids-emitted-timestamp~1` already equates it with the latest retained reading.

## 4. Neutral boundary (C1)

- If the `safety/` tree is deleted, every rule, term, example and test oracle in `basics/uuid.adoc` still decides its cases. The strict grep (`safety|asil|seooc|rust|up-rust|panic|heap|no_std|abort|—|governed by`, case-insensitive) finds nothing, and the chapter has no link into `safety/` or `error_model`.
- The base leaves three freedoms open: retaining a reading, following the increase recommendation, and offering convenience operations. The overlay fixes the element's choice for each in its own items. Imports run one way only, and there is no `oft-covers` from `safety/` to `basics/`.

## 5. SID lineage (basics/uuid.adoc, 46 SIDs)

| Sealed | O1-C | O1-C1 | O1-D1 | Change |
|---|---|---|---|---|
| none | `def~uuid-candidate~1` | `def~uuid-data-model~2` | **`def~uuid-data-model~2`** | Now defines **UUID** itself (RFC 9562 §4). The denotation, all 2^128^ patterns, is unchanged |
| none | `def~uuid-valid~1` | `~1` | **`def~uuid-valid~2`** | Genus "UUID" in place of "128-bit value". The set is unchanged. Bumped as the Owner locked it |
| `req~uuid-type~2` | `~3` | `~3` | `req~uuid-type~3` | "holds one UUID". One type-model NOTE (informative) |
| `dsn~uuid-spec~2` | `~3` | `~3` | `dsn~uuid-spec~3` | Unchanged |
| `req~uuid-hex-and-dash-read~1` | `dsn~…~2` + leaves | same | same | Term swap only in `-invalid~1`. Alias kept |
| `req~uuid-proto-read~1` | `dsn~…~1` + leaves | same | same | Term swap only. Alias kept |
| `req~uuid-hex-and-dash-write~1`, `req~uuid-proto-write~1` | `dsn~…~1` + `-invalid~2`, `-no-delivery~1` | same | same | Guard reads "can hold a UUID that is not …". Aliases kept |
| none | the other 29 | same | same | Wording only where a term changed |

Withdrawn before O1-C and still withdrawn: `def~uuid~1`, `req~uuid-storage~1`, `req~uuid-prevent-invalid~1`, the four `req~uuid-read/write(-failure)~1` umbrellas (now informative outcome tables), `req~uuid-checked-ops~1` and `req~uuid-unchecked-ops~1`. The anchor `#def-uuid` comes back as a hidden alias of `def~uuid-data-model~2`. No `def~uuid~*` SID is reintroduced.

### Forces and trace needs (basics)

| Force | Count | `oft-needs` |
|---|---|---|
| `MUST` / `MUST NOT` | 28 (21 + 7) | `impl,utest` |
| `SHOULD` | 3 (`dsn~uuid-generator-scope~2`, `dsn~uuid-generator-concurrency~1`, `dsn~uuid-monotonic~3`) | `dsn,uman` |
| `MAY` | 2 (`dsn~uuid-unix-ms-fallback~2`, `dsn~uuid-convenience-ops~1`) | `uman` |
| `def~` | 13 | omitted |

Kept incoming anchors: every sealed anchor (`uuid-overview`, `data-model-definition`, `uuid-data-model`, `dsn-uuid-spec`, `req-uuid-type`, `req-uuid-proto-read`, `req-uuid-hex-and-dash-read`, `req-uuid-proto-write`, `req-uuid-hex-and-dash-write`) and every O1-C1 anchor except `def-uuid-candidate`. The new anchor is `def-uuid`.

## 6. Decisions to record at acceptance

1. Standalone reads are v7-only, reversing the sealed v4 acceptance (unchanged from O1-C).
2. The hex-and-dash write emits canonical lowercase (unchanged).
3. A wire read and a wire write are required, either directly or composed with the protobuf runtime (unchanged).
4. "UUID" now names every RFC 9562 128-bit identifier, including v4, Nil and Max. Text that means v7 only must say "valid uProtocol UUID". This is new in O1-D1, and the `uattributes.adoc` MUST row above follows from it.
5. The hidden alias `#def-uuid-candidate` was dropped to honor the zero-"candidate" lock. It existed only in unaccepted O1-C/O1-C1 candidates, and no sealed or overlay link uses it. If a sibling candidate links it, retarget that link to `#def-uuid`.
