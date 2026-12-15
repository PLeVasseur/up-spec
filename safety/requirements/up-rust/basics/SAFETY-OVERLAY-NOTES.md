# O1-D2-v2 safety overlay notes

Option O1-D2: the owner-locked natural terminology model (one concept, the **UUID**; one predicate, **valid uProtocol UUID**; one duty, the **`UUID` type**) on top of O1-C2's shared `error_model.adoc` failure contract and exact-carry 32-bit fix. It is a candidate. It has no source acceptance and no review verdict.

**O1-D2-v2** is O1-D2 with one informative diagram change in `== Data model` of `basics/uuid.adoc`, and nothing else: the Mermaid `packet-beta` block under `def~uuid-data-model~2` is replaced by a Mermaid `classDiagram` (`UUID` with `msb : UInt64` and `lsb : UInt64`) under the same `#uuid-data-model` anchor, and a new informative RFC 9562 style ASCII bit-layout listing (`#uuid-v7-bit-layout`) sits between `def~uuid-valid~2` and `req~uuid-type~3`, showing `unix_ts_ms` (bits 0..47), `ver` (48..51), `rand_a` (52..63), `var` (64..65) and `rand_b` (66..127) across `msb` and `lsb`. No normative text, SID, `oft-needs`, or section 2 to 4 line changed. `basics/ERROR-MODEL-ADDENDUM.adoc` and the overlay are byte-identical to O1-D2.

| Deliverable | Role |
|---|---|
| [basics/uuid.adoc](basics/uuid.adoc) | Neutral UUID chapter: natural UUID model, no Overview table, Shape 2A §3 |
| [basics/ERROR-MODEL-ADDENDUM.adoc](basics/ERROR-MODEL-ADDENDUM.adoc) | Section to append to `basics/error_model.adoc` after "Local frame refusal and runtime diagnostics" (carried unchanged from O1-C2 apart from its header comment) |
| [safety/requirements/up-rust/basics/uuid.adoc](safety/requirements/up-rust/basics/uuid.adoc) | O1-C2 overlay with the overlay contract matrix at the top and exact carry, relinked to the new neutral anchors |
| this file | Rationale, sibling edits, lineage and verification |

Baselines: O1-C2 (`o1c-revisions-20261215/o1c2-shared-errormodel`), and the sealed v3 corpus (`stitched-stage5-sealed-v3`, the release baseline for lineage).

## 1. Owner-locked terminology model

Pete rejected "UUID candidate", "128-bit value" as a top-level concept, and any three-term taxonomy table. O1-D2 implements the locked model exactly.

| # | Concept | Item | Text (summary) |
|---|---|---|---|
| 1 | **UUID**, the one core concept | `def~uuid-data-model~2`, anchors `#def-uuid` (item), `#def-uuid-data-model` (rule-id alias), section `#data-model-definition` | A 128-bit RFC 9562 identifier, bits numbered 0 to 127 from the most significant, with two logical unsigned 64-bit halves: `msb` (bits 0 to 63) and `lsb` (bits 64 to 127). A Mermaid `classDiagram` of the two halves (legacy anchor `#uuid-data-model`) sits right below, outside the `[.specitem]` block; an informative ASCII UUIDv7 bit layout (`#uuid-v7-bit-layout`) follows `def~uuid-valid~2` |
| 2 | **Valid uProtocol UUID**, the validity predicate | `def~uuid-valid~2` | A UUID whose version field (bits 48 to 51) holds `0b0111` (7) and whose variant field (bits 64 and 65) holds `0b10`: the version and variant of an RFC 9562 Section 5.7 UUIDv7 |
| 3 | **`UUID` type**, the library duty | `req~uuid-type~3` | Each Language Library *MUST* provide a `UUID` type each of whose values holds one UUID and exposes its `msb` and `lsb` halves bit for bit |
| 4 | Plain inputs | none | Reads take "a string", "a `UUID` protobuf message" and "a byte sequence". No coined input term |

Exactly one plain informative `NOTE` follows `req~uuid-type~3`: a library's `UUID` type can enforce validity at construction or, like a generated protobuf struct, can also hold a UUID that is not valid, such as the Nil UUID or a UUIDv4; only the second kind can hand a write such a UUID, which is why the write rules name it. The earlier separate "bit for bit means two's complement" note moved into `example-uuid-bit-layout` (the signed reading of the example `lsb`, `-8124473711778030916`), so that only one note follows the type rule.

Consequential edits across the chapter:

- Every "128-bit value" became "UUID": the hex-and-dash string and protobuf message definitions, the read-invalid leaves (`carries a UUID that is not a valid uProtocol UUID`), the read outcome table header, and the wire-encodings note ("One UUID therefore has many wire encodings").
- The write conditions read "whose `UUID` type can hold a UUID that is not a valid uProtocol UUID ... *MUST* make a ... write of such a UUID fail". The obligation is unchanged, so SIDs are kept.
- The hex example's `8 → 9` neighbour now says the whole UUID, read as an unsigned 128-bit integer, is greater by 2^60^.
- The term "UUID protobuf message" is written "`UUID` protobuf message" everywhere in prose (not in `oft-title` attributes), matching the owner's wording.
- `def~uuid-read~2` now says the three reads take "a string", "a `UUID` protobuf message" and "a byte sequence". Each read still accepts every input of its kind, since the malformed-input leaves decide those inputs.

The verifier finds no "candidate" and no "128-bit value" in either neutral file.

## 2. Structure

- **Opening:** two sentences (a uProtocol UUID is an RFC 9562 UUIDv7 with its 48-bit timestamp, version, variant and 74 further bits; what the chapter covers), then the `UAttributes` `NOTE`, then the TOC. The legacy anchor `#uuid-overview` sits on the opening paragraph.
- **No Overview section and no taxonomy table.** The chapter goes straight to `== Data model`, so the section numbers become 1 Data model, 2 Generation (2.1 Clock readings, 2.2 Issue order), 3 Representations (3.1 Reading, 3.2 Writing, 3.3 Failure reporting), 4 Examples.
- **Kept from O1-C/O1-C2:** the Clock Decision Table (`#uuid-clock-decision-table`), `=== Issue order`, the standalone conversion scope note (`#uuid-standalone-scope`), the shared-failure-contract paragraph (`#uuid-failure-contract`), every read and write leaf with its outcome table, `=== Failure reporting` with its four items and the failed-write witness example, and the §4 gallery.

## 3. Shared failure contract (unchanged from O1-C2)

The addendum defines `def~operation-failure~1`, `def~recoverable-operation~1`, `def~convenience-operation~1` and `req~failed-operation-no-output~1` (anchors `#def-operation-failure`, `#def-recoverable-operation`, `#def-convenience-operation`, `#req-failed-operation-no-output`, section `#sec-operation-failure`). Each UUID failure leaf keeps only "*MUST* make ... fail" and links `def-operation-failure`. The shared no-output rule fires on "fails **or is required to fail**, whatever status the invocation reports", so the two duties stay independently testable (Charter v3 Part I.4):

| Witness | UUID failure leaf | Shared no-output rule |
|---|---|---|
| Reports failure, buffer still holds `P` | kept | kept |
| Reports failure after writing `0190f0a4` | kept | **broken** |
| Reports success, buffer still holds `P` | **broken** | kept |
| Reports success and writes 36 characters | **broken** | **broken** |

This is why `basics/uuid.adoc` carries no `-no-delivery` leaves. Adopting the addendum adds a programme-wide rule covering every Language Library operation, so it needs the four-seat Council under `OWNER-DETERMINATIONS-UNDER-COUNCIL`. No other `error_model.adoc` item changes, and no addendum anchor collides with the sealed file (verified).

## 4. Neutral boundary (C1)

- A strict, case-insensitive grep for `safety|asil|seooc|rust|up-rust|panic|heap|no_std|abort` finds no match in `basics/uuid.adoc` or `basics/ERROR-MODEL-ADDENDUM.adoc`. Neither file links into `safety/`. Hiding the overlay changes no neutral sentence (deletion invariance).
- Neutral dependencies: `basics/uuid.adoc → basics/error_model.adoc`, `uattributes.adoc`, `../languages.adoc`, and `uuid.proto`, all neutral.
- No em dash and no "governed by" in either neutral file. BCP 14 keywords appear only inside `req~` and `dsn~` items. Every `MUST` item carries `impl,utest`, every `SHOULD` item `dsn,uman`, and every `MAY` item `uman`. Every item body is one paragraph (verified).

## 5. Overlay changes relative to O1-C2

| Change | Location |
|---|---|
| Matrix row 1 now links `basics/uuid.adoc#def-uuid[UUID]` in place of the withdrawn `#def-uuid-128-bit-value[128-bit value]` | `#tbl-ssr-ids-overlay-matrix` |
| Preamble now points to the UUID chapter, to `#data-model-definition` for the UUID, its validity and the `UUID` type, then to generation and standalone conversions. It no longer links `#uuid-overview` (the alias still resolves for other callers) | Preamble |
| JC5 test wording: "where the element's `UUID` type can hold a UUID that is not valid, each write such a UUID" replaces "each write of a permissive `UUID` value an invalid value". Same test | JC5 |
| Everything else carried from O1-C2 unchanged: the top-of-doc overlay contract matrix (`#sec-ssr-ids-overlay-contract`), the ten joint-conformance items, and the **exact carry** `req~ssr-ids-seq32-last-good-time-precision~2 → ~3` | Whole file |

### Exact carry, 32-bit model (carried from O1-C2)

The sealed `~2` carried `max(0, t_setup_ms + 64·k)` on a failed read. With setup `100 ms` and a good reading `90 ms`, `k = floor(-10/64) = -1`, so it carried **36 ms**, a time the clock never gave, contradicting `dsn~uuid-unix-ms-retained~1`. `~3` keeps the exact `t_last_ms` and carries it (**`90 ms`**). It stores `k = floor((t_last_ms − t_setup_ms)/64)` only for bucket accounting and saturation. `t_last_ms` lies in bucket `k` by construction, so the bucket budget, saturation guard and refusal order are unchanged, and no lower clamp is needed (`0 ms` → bucket `−2`). The model stays **non-applicable on every supported profile** by the sealed rationale (`#sec-ssr-ids-seq32-bounds-rationale`). 0 new SIDs, 1 bump.

Cross-document counts: 41 links to 27 distinct anchors in `basics/uuid.adoc`, and 7 links to 5 distinct anchors in `basics/error_model.adoc` (the addendum). All resolve, and so do the remaining 30 of the overlay's 78 cross-document links, checked against the sealed tree.

## 6. Sibling corpus edits (same acceptance batch)

Each is a defect or cohesion gap that O1-D2 exposes or inherits. Each is specified here and not applied, because this deliverable may write only its four files. None is deferred to a later round.

### MUST change

| Home | Edit | Why |
|---|---|---|
| `basics/error_model.adoc` | Append `ERROR-MODEL-ADDENDUM.adoc` after the `#sec-local-runtime-diagnostics` content. No existing item changes | The chapter's 5 distinct `error_model.adoc` anchors and the overlay's 5 target it |
| `up-l1/route-observation/servicing-period-and-ttl-admission.adoc` (informative paragraph after `req~ssr-qos-ttl~1`) | Replace "by up to the time the clock was unreadable" with the carried-reading age, quiet interval included, citing `req~ssr-qos-ttl-not-early~2` | Contradicts the sample-age bound: `1,000 → 61,000 → 61,001` gives a shift of `60,001 ms` after a `1 ms` outage |
| `elements/up-rust/assumptions-of-use/timing-budgets-and-fit.adoc`, `aou~seooc-allow-ttl-early-last-good-time~1` | Same correction in the normative body (`~1 → ~2`) | The integrator budget otherwise understates early expiry |
| `up-l1/bindings/cloudevents.adoc` | Keep `#req-uuid-hex-and-dash-read` (alias resolves). Repoint the "UUID version enforcement" text from `#uuid-overview` to `#uuid-standalone-scope` | The sealed version-enforcement table is gone; `#uuid-overview` now marks only the opening |
| `basics/uattributes.adoc` | `#req-uuid-hex-and-dash-read`, `#req-uuid-proto-read` and `#data-model-definition` resolve through aliases. Where it says "UUID" for the `id` field's required form, say "valid uProtocol UUID" (link `#def-uuid-valid`). Check that no text claims standalone reads accept v4 | Under the natural model a UUID can be any RFC 9562 UUID; validity is the separate predicate |
| `basics/uattributes_uuid_validation.feature` | Build invalid `id` bits directly (`MSB <msb> and LSB <lsb>`). Keep a valid v7 control row | A v7-only reader fails the old `parsed from <uuid_string>` step |
| `basics/uuid_string_serialization.feature` | Retag to `dsn~uuid-hex-and-dash-write~1` / `dsn~uuid-hex-and-dash-read~2` / `-malformed~1` / `-invalid~1`. Add v4 and wrong-variant rows, an uppercase exact-bits row, and an invalid-write row for types that can hold an invalid UUID, tagged `dsn~uuid-hex-and-dash-write-invalid~2` **and** `req~failed-operation-no-output~1` | New SIDs. Non-delivery traces to the shared rule |
| `basics/uuid_protobuf_serialization.feature` | Retag to `dsn~uuid-wire-write~1` / `dsn~uuid-wire-read~1`, and add `dsn~uuid-proto-read~1`. Add the gallery wire rows. Tag every failure row also with `req~failed-operation-no-output~1`. Bytes are never compared | Malformed and invalid input gain owners |
| Any trace or fixture citing `def~uuid-data-model~1` or `def~uuid-valid~1` | Update to `~2` | SID bumps declared in section 7 |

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

- **Categorical uniqueness in `dsn~up-attributes-id~3` versus the probabilistic residual.** UAttributes owns this. The overlay's boundaries note states the bound and names the owner. Out of scope for UUID.
- **The neutral increase `SHOULD` is not a safety mechanism.** Correlation relies on equality only, so a stated disposition is enough. Non-defect.
- **Renaming the overlay's "last good time" to "latest retained reading".** Non-defect: `req~ssr-ids-emitted-timestamp~1` and `req~ssr-ids-last-good-time-latest-observed~1` already equate them.
- **"candidate" in the overlay.** The overlay's sealed text uses "candidate" for a generator's next sequence value (for example "Sequence-cycle wrap candidate"). That is a different, ordinary use, not a UUID term. Non-defect; the ban applies to the neutral files.
- **Diagram rendering.** The `#uuid-data-model` diagram is a Mermaid `classDiagram`, the same diagram type the sealed chapter uses, so it carries no renderer risk beyond the sealed baseline. Asciidoctor without the diagram extension prints it as a listing (the DEBUG line in section 9). The UUIDv7 bit layout is a plain listing that renders identically everywhere. Rendering only, no normative effect. Non-defect.

## 7. SID lineage

Revision policy (same as O1-C/O1-C2): a SID changes revision exactly once for a change in meaning relative to the latest tracked text. Owner-locked revisions are taken as given.

### basics/uuid.adoc (38 SIDs)

| Sealed | O1-C2 | O1-D2 | Change |
|---|---|---|---|
| none (anchor `#def-uuid-data-model` only in O1 candidates, as `def~uuid-data-model~1`, the field structure) | `def~uuid-128-bit-value~1` | **`def~uuid-data-model~2`** at `#def-uuid` | One core concept: a UUID is a 128-bit RFC 9562 identifier with `msb`/`lsb` halves. Replaces the "128-bit value" term. Revision `~2` as owner-locked, above the exploration rounds' `~1`. Anchor `#def-uuid-128-bit-value` withdrawn (O1-C2 only, never released; its one incoming link, in the overlay, is repointed) |
| none | `def~uuid-valid~1` | **`def~uuid-valid~2`** | The predicate is now defined on a UUID, not on a 128-bit value, and names RFC 9562 Section 5.7. Revision `~2` as owner-locked. Same bits tested |
| `req~uuid-type~2` | `req~uuid-type~3` | `req~uuid-type~3` | "each of whose values holds one UUID and exposes its `msb` and `lsb` halves bit for bit". Same duty as O1-C2. Editorial |
| none | all other 35 SIDs | same | Unchanged obligations. Text edits replace "128-bit value" with "UUID" and "value" with "UUID" in the write conditions. Editorial |

Kept incoming anchors: `uuid-overview` (now on the opening paragraph), `data-model-definition`, `uuid-data-model`, `def-uuid-data-model`, `dsn-uuid-spec`, `req-uuid-type`, `req-uuid-proto-read`, `req-uuid-hex-and-dash-read`, `req-uuid-proto-write`, `req-uuid-hex-and-dash-write`, and every other O1-C2 anchor. New anchors: `def-uuid`, and `uuid-v7-bit-layout` (O1-D2-v2, informative listing). Withdrawn: `def-uuid-128-bit-value`.

### basics/ERROR-MODEL-ADDENDUM.adoc (4 SIDs, all new, unchanged from O1-C2)

`def~operation-failure~1`, `def~recoverable-operation~1`, `def~convenience-operation~1`, `req~failed-operation-no-output~1`.

### safety/requirements/up-rust/basics/uuid.adoc (57 SIDs)

- All 47 sealed SID names are present. 46 are byte-identical. One is bumped: `req~ssr-ids-seq32-last-good-time-precision~2 → ~3` (exact carry).
- 10 joint-conformance SIDs carried from O1-C/O1-C2, all `ASIL B`.
- All 88 sealed anchors are present.

## 8. Deliberate base changes that need an explicit owner record at acceptance

1. Standalone reads become v7-only, reversing the sealed v4 acceptance.
2. The hex-and-dash write emits canonical lowercase.
3. A wire read and a wire write are required, directly or composed with the protobuf runtime.
4. A programme-wide failure contract in `error_model.adoc` binds every Language Library operation (Council adoption, section 3).
5. **New in O1-D2:** "UUID" now names any RFC 9562 UUID (Nil and UUIDv4 included), and "valid uProtocol UUID" names the v7 subset. Sibling text that used "UUID" to mean the v7 form is fixed in the same batch (section 6).

Each is classified as an intentional versioned change, with the fixture migrations in section 6. None is left open.

## 9. Verification run

- `asciidoctor -S secure -v --failure-level=WARN -o -`, plain and with `-a env-github`, on all three `.adoc` files: exit 0, no warnings, no errors. The only output is the informational DEBUG line for the `mermaid` block style in the plain render of `basics/uuid.adoc`, which the sealed chapter also produces. Rendered HTML contains `id="uuid-overview"`, `id="def-uuid-data-model"` and `id="uuid-data-model"` in both modes.
- Python verifier (`TMPDIR=/var/tmp python3 -B`, scratch deleted afterwards), 0 failures:
  - no duplicate IDs or SIDs in any file
  - every internal `<<>>` reference resolves
  - neutral → `error_model.adoc`: 20 links to 5 anchors, all in the addendum; the addendum collides with no sealed `error_model.adoc` ID
  - overlay → `basics/uuid.adoc`: 41 links to 27 anchors; overlay → `basics/error_model.adoc`: 7 links to 5 anchors; every other cross-document link in all three files resolves in the sealed tree
  - all 10 sealed neutral anchors and every O1-C2 neutral anchor except the withdrawn `def-uuid-128-bit-value` survive; all 88 sealed safety anchors survive; 47 sealed safety SID names present (46 verbatim + 1 exact-carry bump)
  - `def~uuid-data-model~2`, `def~uuid-valid~2`, `req~uuid-type~3` present
  - no "candidate" and no "128-bit value" in either neutral file; strict C1 grep clean; no em dash, no "governed by", no link into `safety/`
  - format: one-paragraph items, keywords only in `req~`/`dsn~` items, one force per item, trace needs per force
  - recomputed bits and values: halves, `(msb >> 12) & 0xf = 7`, `(lsb >> 62) & 0x3 = 0b10`, hyphens at 8/13/18/23, version digit at index 14, variant digit at index 19, bit-layout carets aligned to digits, wrong-version caret at 14 and wrong-variant caret at 19, signed `lsb = -8124473711778030916`, `unix_ts_ms = 1722024205100 = 2024-07-26T20:03:25.100Z`, the `+2^60` neighbour, 35-character malformed string, little-endian wire bytes
  - `libprotoc 35.1 --decode=uprotocol.v1.UUID` on the sealed `uuid.proto`: `M L`, `L M`, `M L 18 01` and `M4 M L` decode to the valid halves, `M M4 L` decodes to version 4, the 17-byte truncation fails to parse, and empty input decodes to Nil
  - 32-bit arithmetic: `floor(-10/64) = -1`, `100 − 64 = 36`, `floor(-100/64) = -2`, keys `0` and `1` at 163 and 164; the overlay carries and emits `90 ms`

### O1-D2-v2 re-verification

- `asciidoctor -S secure -v --failure-level=WARN -o -`, plain and with `-a env-github`, on all three `.adoc` files: exit 0, no warnings, no errors; the only output is the informational `mermaid` DEBUG line in the plain render of `basics/uuid.adoc`. Rendered HTML contains `id="uuid-data-model"` and `id="uuid-v7-bit-layout"`.
- Python verifier, 0 failures: in the bit layout, all five rulers are 65 characters, every bit row is a 65-character body plus ` msb` or ` lsb` (69 maximum), the pipes sit at columns `0, 64` / `0, 32, 40, 64` / `0, 4, 64` / `0, 64` (two columns per bit), the bit-number digits sit at column `2i + 1`, and the fields cover 128 bits with rows 1 and 2 in `msb` and rows 3 and 4 in `lsb`. The diff against O1-D2 is three hunks, all inside `== Data model` before `req~uuid-type~3`, none touching a specitem line; the 38 SIDs and all 38 specitem blocks, the preamble, and sections 2 to 4 are byte-identical; the addendum and overlay are byte-identical to O1-D2; there are no duplicate IDs or SIDs, and every internal and cross-document link resolves (overlay to `basics/uuid.adoc`: 42 links to 27 anchors; to `basics/error_model.adoc`: 7 links to 5 anchors); every O1-D2 rendered ID is kept, with `uuid-v7-bit-layout` as the only new one; and the strict C1 grep is clean.
