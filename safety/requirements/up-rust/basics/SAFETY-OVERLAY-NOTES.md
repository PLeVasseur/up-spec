# O1-D3 safety overlay notes

Option O1-D3: natural `UUID` / `UUIDv7` wording, with worked examples placed inline under the rules and a disposition table at the top of the overlay. This is a candidate. It has no source acceptance and no review verdict. Paths:

- Neutral chapter: [basics/uuid.adoc](basics/uuid.adoc)
- Overlay: [safety/requirements/up-rust/basics/uuid.adoc](safety/requirements/up-rust/basics/uuid.adoc)
- Direct baseline: O1-C3 `o1c-revisions-20261215/o1c3-inline-ref/`. Release baseline for lineage: sealed v3 `stitched-stage5-sealed-v3`.

## 1. Owner-locked terminology and how O1-D3 applies it

| Owner point | Where O1-D3 applies it |
|---|---|
| One core concept: **UUID** | `def~uuid-data-model~2`, anchors `#def-uuid-data-model`, alias `#def-uuid`, section `#data-model-definition`. "A _UUID_ is a 128-bit RFC 9562 identifier whose bits are numbered 0 to 127 starting from the most significant and whose two logical halves are unsigned 64-bit integers, `msb` holding bits 0 to 63 and `lsb` holding bits 64 to 127; any 128 bits form a UUID, the all-zero Nil UUID included." The final clause closes the set, so "a UUID that is not a UUIDv7" always has a referent (Nil, UUIDv4, wrong variant). The Mermaid bit-layout diagram (`#uuid-data-model`) sits right after it, outside the `[.specitem]` block. |
| Validity predicate | `def~uuid-valid~2`: a UUID is a _valid UUIDv7_, or _UUIDv7_ for short, the uProtocol UUID format, when version (bits 48 to 51) is `0b0111` (7) and variant (bits 64 and 65) is `0b10`, per RFC 9562 Section 5.7. It also declares _non-UUIDv7_ for every other UUID, and says a `UUID` type value is a UUIDv7 or a non-UUIDv7 as the UUID that it denotes is. |
| `UUID` type plus one crisp note, no 3-tier table | `req~uuid-type~3`: "Each Language Library *MUST* provide a `UUID` type each of whose values denotes one UUID and exposes that UUID's `msb` and `lsb` bit for bit." One `NOTE` follows (anchor `#uuid-type-designs`, kept for incoming links). It says the type can enforce validity whenever a value is made, or hold any UUID such as Nil or a UUIDv4, like a struct generated from `uuid.proto`. Either design conforms, reads reject a non-UUIDv7 under both, and the non-UUIDv7 write rules bind only the second. The O1-C3 Overview taxonomy table and two-row design table are gone. |
| Plain inputs, no defined "candidate" or "128-bit value" | Reads take "any string", "any byte sequence" and "any UUID protobuf message". `def~uuid-proto-message~1` now names the UUID that a message _carries_, and the _decoded UUID_ of wire bytes, as plain denotations, so the read rules can say "whose decoded UUID is not a UUIDv7". A check confirms that neither "candidate" nor "128-bit value" appears in `basics/uuid.adoc`. |

### O1-D3 specific choices

- **Direct `UUIDv7` wording.** The term is defined once, and the sentences read directly. Some examples: "generates a UUIDv7" (opening), "carries a UUIDv7" (string and message reads), "whose decoded UUID is not a UUIDv7" (wire read), and "whose `UUID` type can hold a non-UUIDv7 *MUST* make a … write of a non-UUIDv7 fail" (write leaves). Item titles follow: "… fails on a non-UUIDv7" and "… of a non-UUIDv7 delivers no byte".
- **Opening.** Two sentences plus the `UAttributes` `NOTE`, all in the preamble above the TOC (`:toc: preamble`). Then straight into `== Data model`, which is now §1. The legacy `#uuid-overview` anchor is on the opening paragraph.
- **Inline-example flow kept from O1-C3.** §1 has the bit layout with the `unix_ts_ms` decode and two's complement `lsb`, and the version and variant table. §2.1 has the clock decision table and the rollback and outage trace. §3.1.1 has the malformed strings and the well-formed UUIDv7, non-UUIDv7 and uppercase strings. §3.1.2 has the wire vectors. §3.3 keeps self-contained local reporting. §4 is a single lookup table with no duplicated vectors.
- **`dsn~uuid-spec~3` wording.** Because "UUIDv7" is now a local defined term (version and variant only), the rule says "a UUIDv7 as RFC 9562 Section 5.7 defines it". This keeps the full RFC layout that O1-C3's "a UUIDv7 as defined by RFC 9562" required, without narrowing it to the local predicate. Same meaning, so the SID stays at `~3`.
- **Two's complement.** O1-C3's separate "bit for bit" `NOTE` became one sentence in the bit-layout example, so `req~uuid-type~3` is followed by exactly one note.

## 2. Why the neutral boundary leaks nothing (C1, Charter v3)

- **Deletion invariance.** If the whole `safety/` tree is deleted, every rule, term, example and test oracle in `basics/uuid.adoc` still decides its cases. The strict case-insensitive grep for `safety|asil|seooc|rust|up-rust|panic|heap|no_std|abort` finds nothing. The chapter has no link into `safety/` or `error_model`, no em dash, and no "governed by".
- **Deletion test on the new note.** Hiding the `#uuid-type-designs` note leaves the conforming set unchanged. The type's range is open under `req~uuid-type~3`, read failures are fixed by the read leaves, and the write leaves carry their own "whose `UUID` type can hold a non-UUIDv7" guard.
- **Force placement.** BCP 14 keywords appear only in `req~`/`dsn~` items, one per item, never in `def~` items or informative text. `MUST`/`MUST NOT` take `impl,utest`, `SHOULD` takes `dsn,uman` and `MAY` takes `uman`. The script checks this.
- **One-way imports.** The overlay has 34 cross-doc `xref:../../../../basics/uuid.adoc#…` links to 20 distinct anchors, and all resolve. No `oft-covers` runs from `safety/` to `basics/`.

## 3. Overlay

The overlay is O1-C3's streamlined overlay with one textual change. On the preamble boundary line, which is already one of the four recorded sealed-line edits, the link text `#uuid-overview[the UUID overview]` becomes `#uuid-overview[the UUID chapter]`, because the neutral chapter has no Overview section any more. The anchor still resolves, now to the chapter opening.

- The top-of-document `== Neutral-to-safety disposition` (`[[sec-ssr-ids-neutral-dispositions]]`) is unchanged: 12 rows, 10 generation and 2 representation.
- O1-C's 11 hardened joint-conformance SIDs are unchanged.
- SID set: 58 = the 47 sealed SIDs + 11 `ssr-ids-*` joint-conformance SIDs. Every sealed anchor survives.
- Exactly four sealed lines differ from sealed v3. These are the same four as O1-C and O1-C3: the preamble boundary, the `dsn~uuid-spec~3` intro, the *Restarts* parenthetical in `def~ssr-ids-generator-input~2`, and the link on `req~ssr-ids-uuidv7~1`. Every other sealed item body is byte-identical. No SID changes revision.

## 4. Sibling corpus edits (same acceptance batch)

The write scope is limited to these three files, so these edits are specified for the acceptance batch rather than applied here. All of them are fixed in that batch, and none is parked for a later round. The list is O1-C3's §4, carried forward with the changes for O1-D3's terms.

### MUST change

| Home | Edit | Why |
|---|---|---|
| `up-l1/route-observation/servicing-period-and-ttl-admission.adoc`, paragraph after `req~ssr-qos-ttl~1` | Replace "by up to the time the clock was unreadable" with the age of the carried sample, quiet interval included, citing `req~ssr-qos-ttl-not-early~2` | The current text contradicts the sample-age bound. `1,000 → 61,000 → 61,001` shifts by `60,001 ms` after a `1 ms` outage |
| `elements/up-rust/assumptions-of-use/timing-budgets-and-fit.adoc`, `aou~seooc-allow-ttl-early-last-good-time~1` | Make the same correction in the normative body, so the item bumps from `~1` to `~2` | Otherwise the integrator budget understates the early-expiry allowance |
| `up-l1/bindings/cloudevents.adoc` | Keep `#req-uuid-hex-and-dash-read` (the alias resolves). Repoint the "UUID version enforcement" text from `#uuid-overview` to `#uuid-standalone-scope` | `#uuid-overview` now marks the chapter opening, and the standalone rule is §3's scope note |
| `basics/uattributes.adoc` | `#req-uuid-hex-and-dash-read`, `#req-uuid-proto-read` and `#data-model-definition` resolve. Check that no surrounding text claims standalone reads accept v4, and prefer "UUIDv7" in its wording to match | Standalone reads become UUIDv7-only |
| `basics/uattributes_uuid_validation.feature` | Build non-UUIDv7 IDs from `MSB <msb>`/`LSB <lsb>` directly, and keep a UUIDv7 control row | Otherwise a UUIDv7-only reader fails the Given step before send validation runs |
| `basics/uuid_string_serialization.feature` | Retag to `dsn~uuid-hex-and-dash-write~1`, `dsn~uuid-hex-and-dash-read~2` and `-malformed~1`. Add rows for UUIDv4 and wrong variant (`-read-invalid~1`), the uppercase baseline (exact bits) and the `9`-variant UUIDv7, and a non-UUIDv7 write row with no delivery for types that can hold one | New SIDs, the new rejection domain and canonical lowercase output |
| `basics/uuid_protobuf_serialization.feature` | Retag to `dsn~uuid-wire-write~1`/`dsn~uuid-wire-read~1` and add `dsn~uuid-proto-read~1`. Add the §3.1.2 rows: reversed, unknown field, duplicate `msb` in both orders, truncated and empty | Malformed and non-UUIDv7 wire input gain owners. Tests compare decoded halves, not bytes |

### SHOULD change

| Home | Edit | Why |
|---|---|---|
| `up-l1/runtime/mode-entry.adoc` case ME21 | Add setup readings `-1` and `2^48` with neighbours `0` and `2^48 − 1`, or cross-reference JC3 | Shared evidence for `req~ssr-ids-setup-clock-range~1` |
| Overlay cases UF1 and UF3 | Cite JC1/JC2 as output-level evidence beside the input-tuple checks. Text only; the SIDs stay | Makes the gap closure visible in those cases |
| `basics/error_model/serialized-release-and-error-format.adoc`, `ssr-runtime-input-domain` | Move the input domain into a linked `def~` item | `req~ssr-refuse-no-panic~1` and `no-abort~1` import it, and prose carries no import force |
| `up-l2` RPC server response production | Separate the attempt-to-construct, submit and count-unsent duties for an exhausted response-route generator | A composition gap that belongs to the RPC server chapter |

### Out of scope or non-defect

- **Categorical uniqueness in `dsn~up-attributes-id~3` versus the probabilistic residual.** This is a base content question owned by `uattributes.adoc`. The overlay's boundary note states the bound and names the owner. O1-D3 does not change UAttributes.
- **The neutral increase `SHOULD` is not a safety mechanism.** Correlation relies on equality only, so a recorded disposition is enough and no safety deviation exists.
- **The O1-C3 alias anchors `def-uuid-candidate` and `def-uuid-128-bit-value` are not carried.** Neither was sealed or accepted, and the sealed corpus has no incoming link to either. Keeping them would keep the rejected terms alive in anchors.

## 5. SID lineage

Revision policy (unchanged): a SID changes revision exactly once for any change in meaning relative to the latest tracked text. An editorial change keeps the SID.

### O1-D3 delta relative to O1-C3

| O1-C3 | O1-D3 | Change |
|---|---|---|
| `def~uuid-128-bit-value~1` (anchors `def-uuid-128-bit-value`, aliases `def-uuid-candidate`, `def-uuid-data-model`) | `def~uuid-data-model~2` (anchor `def-uuid-data-model`, alias `def-uuid`) | The concept is now named **UUID**, with the same denotation: any 128 bits, Nil included, as halves `msb`/`lsb`. The name returns to the `def~uuid-data-model` lineage. Its `~1` was used in the Shape-2a O3 demo, so this is `~2`, as the Owner locked |
| `def~uuid-valid~2` "valid uProtocol UUID" | `def~uuid-valid~2` "valid UUIDv7" / "UUIDv7", plus "non-UUIDv7" | The term is renamed with the same set, and the complement gets a declared name. No change in meaning, so the SID is unchanged |
| `req~uuid-type~3` | `req~uuid-type~3` | "denotes one 128-bit value" becomes "denotes one UUID", with the same denotation. The design table becomes one `NOTE`. Editorial |
| All other 43 basics SIDs | Unchanged | Editorial only. "valid uProtocol UUID" becomes "UUIDv7", "a value that is not valid" becomes "non-UUIDv7", "carries"/"decoded UUID" wording is added, `dsn~uuid-spec~3` reads "as RFC 9562 Section 5.7 defines it", and `oft-title`s follow |
| `== Overview` with the 3-row taxonomy table, and the `#uuid-type-designs` two-row table | Preamble opening and one `NOTE` | Informative only. Anchors `uuid-overview` and `uuid-type-designs` are kept |

Basics SID count: 46, the same as O1-C3. One SID is renamed (`def~uuid-128-bit-value~1` → `def~uuid-data-model~2`).

### Sealed v3 to O1-D3 (basics/uuid.adoc)

As recorded in O1-C3 §5, with `def~uuid-128-bit-value~1` read as `def~uuid-data-model~2`:

| Sealed | O1-D3 | Change |
|---|---|---|
| `dsn~uuid-spec~2` | `dsn~uuid-spec~3` | Bound to issue by UUID generation for UAttributes |
| `req~uuid-type~2` | `req~uuid-type~3` | Bit-for-bit exposure of a UUID |
| `req~uuid-proto-read~1` | `dsn~uuid-proto-read~1` + `-invalid~1`, `-no-delivery~1` | v4 acceptance removed (deliberate). Alias kept |
| `req~uuid-hex-and-dash-read~1` | `dsn~uuid-hex-and-dash-read~2` + `-malformed~1`, `-invalid~1`, `-no-delivery~1` | Exact bits, v4 rejected. Alias kept |
| `req~uuid-proto-write~1` | `dsn~uuid-proto-write~1` + `-invalid~2`, `-no-delivery~1` | Status split from delivery. Alias kept |
| `req~uuid-hex-and-dash-write~1` | `dsn~uuid-hex-and-dash-write~1` + `-invalid~2`, `-no-delivery~1` | Canonical lowercase (deliberate). Alias kept |
| none | `def~uuid-data-model~2`, `def~uuid-valid~2`, `def~uuid-generation~1`, `def~uuid-generator~2`, `def~uuid-wall-clock-reading~1`, `def~uuid-current-reading~1`, `def~uuid-retained-reading~1`, `def~uuid-hex-and-dash~1`, `def~uuid-proto-message~1`, `def~uuid-read~2`, `def~uuid-write~2`, `def~uuid-recoverable-operation~1`, `def~uuid-convenience-operation~1` | Definitions |
| none | `dsn~uuid-unix-ms~3`, `-required~2`, `-fallback~2`, `-retained~1`; `dsn~uuid-generator-scope~2`, `-concurrency~1`, `dsn~uuid-monotonic~3` | Generation rules |
| none | `dsn~uuid-wire-read~1`, `-malformed~1`, `-invalid~1`, `-no-delivery~1`; `dsn~uuid-wire-write~1`, `-invalid~1`, `-no-delivery~1` | Direct or composed wire conversion |
| none | `dsn~uuid-read-recoverable~1`, `dsn~uuid-write-recoverable~1`, `dsn~uuid-recoverable-default~1`, `dsn~uuid-convenience-ops~1` | Local reporting |

Incoming and legacy anchors kept (20): `uuid-overview`, `data-model-definition`, `uuid-data-model`, `def-uuid-data-model`, `def-uuid`, `dsn-uuid-spec`, `req-uuid-type`, `req-uuid-proto-read`, `req-uuid-hex-and-dash-read`, `req-uuid-proto-write`, `req-uuid-hex-and-dash-write`, `uuid-generation`, `uuid-representations`, `uuid-standalone-scope`, `uuid-clock-readings`, `uuid-issue-order`, `uuid-reading`, `uuid-writing`, `uuid-failure-reporting`, `uuid-type-designs`. These cover every anchor that the sealed corpus links into `basics/uuid.adoc` (`data-model-definition`, `dsn-uuid-spec`, `req-uuid-hex-and-dash-read`, `req-uuid-proto-read`, `uuid-overview`).

## 6. Deliberate base changes needing an explicit owner record at acceptance

1. Standalone reads become UUIDv7-only, reversing the sealed v4 acceptance.
2. The hex-and-dash write emits canonical lowercase.
3. A wire read and a wire write are required, either directly or composed with the protobuf runtime.

Each is classified as an intentional versioned change, with the fixture migrations listed in §4. None is left open.

## 7. Verification run (2026-12-15)

See the hand-back report for the exact results, line counts and SHA-256 hashes. The checks were:

- `asciidoctor -S secure -v --failure-level=WARN`, standard and `-a env-github`, on both `.adoc` files.
- Python (`TMPDIR=/var/tmp python3 -B`): duplicate IDs, internal and cross-doc link resolution, legacy and corpus-incoming anchors, the 47 sealed SIDs and every sealed anchor, sealed bodies verbatim apart from the four recorded lines, the absence of "candidate" and "128-bit value", the strict C1 grep, keyword placement and trace needs, bit, shift and caret positions, `+2^60`, two's complement, the `unix_ts_ms` decode, and all six wire vectors decoded with `libprotoc 35.1` against the sealed `uuid.proto`.
