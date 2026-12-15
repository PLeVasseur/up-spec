# O1-A safety overlay notes

**Scope.** O1-A is the neutral chapter [`basics/uuid.adoc`](basics/uuid.adoc), plus the revised overlay [`safety/requirements/up-rust/basics/uuid.adoc`](safety/requirements/up-rust/basics/uuid.adoc). This note lists what the overlay **must**, **should** and **may** change to sit one-way on O1-A, and the corpus migration.

"Sealed" means `stitched-stage5-sealed-v3`. `S:Lnn` is a line in the sealed overlay, `R:Lnn` a line in the revised overlay and `B:Lnn` a line in the O1-A neutral chapter. Nothing is parked for a later round. Each item is either applied in the revised overlay, listed as a sibling-file fix with an exact target, or classified as out of scope with a reason.

**Bottom line.** Joint conformance holds on every supported full-width profile. Recoverable-only conversions, one generator per route, the exact last good time and no heap or panic fit O1-A. The overlay needed 4 link repairs, 4 new items and 2 recorded dispositions. All 47 sealed safety SIDs are preserved unchanged.

---

## 1. MUST change in the overlay (all applied in the revised file)

| # | Where | Change | Why |
|---|---|---|---|
| M1 | S:L22 → R:L22 | Replace the dead `#uuid-overview[the UUID overview]` with links to `#data-model-definition`, `#uuid-overview` (now **Generation**) and `#uuid-representations` | `uuid-overview` now leads to Generation, not a version/representation overview |
| M2 | S:L29 → R:L195 | `` `+dsn~uuid-spec~2+` `` → `` `+dsn~uuid-spec~3+` ``, linking `#dsn-uuid-spec` | The SID was stale. O1-A keeps `dsn~uuid-spec~3` at B:L97 |
| M3 | S:L53 → R:L219 (inside `def~ssr-ids-generator-input~2`) | "governs UUIDv7 format only" → governs "the UUIDv7 format, the `unix_ts_ms` value and the recommended order within one UUID generator, and state no non-reissue rule" | The old text became false once O1-A put the timestamp rules in the neutral chapter. The **SID is kept** because the parenthetical is a pointer and the *input* denotation is unchanged (Charter Part II.7, cosmetic edit) |
| M4 | New `req~ssr-ids-unix-ms-carried~1` (R:L80), case UT1 | The emitted `unix_ts_ms` (bits 0–47) **equals** the input's carried time | Closes the UF1/UF3 input-vs-output gap. `req~ssr-ids-unique~1` and UF1/UF3 constrain only the *input* tuple. Neutral `dsn~uuid-unix-ms~3` (B:L155) and `dsn~uuid-unix-ms-retained~1` (B:L182) constrain the *emitted* field |
| M5 | New `req~ssr-ids-good-reading-range~1` (R:L94), case UT2 | A generation-time read outside `[0, 2^48 − 1]`, judged before narrowing, counts as **unreadable**: it is not carried and does not update the last good time | "Readable" in S:L40 is narrower than O1-A's *usable* reading (`def~uuid-wall-clock-reading~2`, B:L128). Without this, `-1` or `2^48` could be truncated or wrapped into `unix_ts_ms` |
| M6 | New `req~ssr-ids-setup-reading-range~1` (R:L108), case UT2 | Runtime entry fails if the setup reading that seeds the full-width last good time is out of range | `req~ssr-mode-entry-clock-unreadable-refused~1` refuses only an *unreadable* clock. A successful out-of-range setup read would otherwise seed an unusable latest observation, and `dsn~uuid-no-fabricated-time~1` (B:L164) would then forbid the issue that `req~ssr-ids-generate-unreadable-clock~1` requires |
| M7 | New `req~ssr-ids-uuid-conversions-recoverable-only~1` (R:L122), case UT3 | The element offers no explicitly selected convenience form of any UUID read or write | This fixes the neutral `*MAY*` `dsn~uuid-convenience-ops~1` (B:L539) as the overlay may (Synthesis §4.2), so the no-panic and no-abort rules hold for conversions too |
| M8 | Rationale under `sec-ssr-ids-seq32-bounds` (R:L971) | The illustrative 32-bit model is **excluded from exact-carry joint conformance** | It carries `max(0, t_setup + 64·k)`, a bucket floor. Setup 100 then good 90 carries **36**, and setup 100 then good 165 carries **164**, so M4 and `dsn~uuid-unix-ms-retained~1` both fail. The neutral rule is not weakened, and the model stays non-supported (S:L803–806) |

Also added (informative, R:L26–190): the **refinement map** table (each neutral rule → overlay item), the **generator-scope disposition** (R:L132, followed, with route as the issuing context) and the **monotonicity disposition** (R:L143). The monotonicity disposition says a backward good reading is not a departure, records a scoped departure for same-millisecond IDs unless the package states an order-preserving packing, and lists alternatives, consequences and reassessment triggers. Under the OFT probe profile, both neutral `*SHOULD*`s carry `oft-needs="dsn,uman"`. The overlay never uses `oft-covers` into `basics/`.

## 2. SHOULD change (sibling safety files and overlay follow-through)

Each row is a real defect or gap. It is fixed in its own home file, which this task could not edit, with the exact target given.

| # | File:line / SID | Defect | Fix |
|---|---|---|---|
| S1 | `up-l1/route-observation/servicing-period-and-ttl-admission.adoc:532` (`req~ssr-qos-ttl~1`, rationale) and `elements/up-rust/assumptions-of-use/timing-budgets-and-fit.adoc:382` (`aou~seooc-allow-ttl-early-last-good-time`) | Early expiry is bounded by **outage duration**, while `req~ssr-qos-ttl-not-early~2` (`ttl-judgement-and-rounding.adoc:496`) bounds it by the **carried-sample age**. Sample 1000, quiet until a fault at 61000, issue at 61001: a 1 ms outage shifts expiry by 60001 ms | Make `ttl-judgement-and-rounding.adoc:496` the single source and restate L532 and the AoU in terms of carried-sample age, quiet time before the outage included. O1-A sharpens this because the carried value is the exact latest observation, however old |
| S2 | `up-l1/runtime/mode-entry.adoc:538–543` (`req~ssr-mode-entry-clock-unreadable-refused~1`) | A successful but out-of-range provider result is not classified | Classify "outside `[0, 2^48 − 1]` before narrowing" as unreadable there. M6 then becomes a pointer, or keep M6 and cite it from ME21 |
| S3 | `basics/uattributes.adoc:302` (`dsn~up-attributes-id~3`) vs R `req~ssr-ids-unique~1` | Issuer-wide **output** uniqueness across routes and restarts is not proved by per-generator **input-tuple** uniqueness. At one fixed millisecond, 2^74 suffixes hold at most 1024 disjoint 2^64 periods | Either state the packing's injectivity and cross-route disjointness as an item with evidence, or record the probabilistic residual explicitly against `dsn~up-attributes-id~3` through the existing residual items |
| S4 | R:L202 `def~ssr-ids-generator-input~2` | "Updated … on every subsequent readable call" covers refused calls only implicitly. On a shared route, concurrent readings need a determinate commit order to match O1-A's "latest in order of obtaining" (`def~uuid-latest-observation~1`, B:L146) | Say "readable call, including a refused call" and "in the order the route commits readings". This is a denotation change, so bump to `~3`. UT1 already tests the refused-call case |
| S5 | R UF1/UF3 *Items* column | They list only `req~ssr-ids-unique~1` | Add `req~ssr-ids-unix-ms-carried~1` where the case decodes emitted bits, or keep UT1 as the sole owner (current state, no duplicate evidence) |
| S6 | `basics/README.adoc:57`, `profiles/up-rust-asil-b/platform-journeys-and-index.adoc:684` | Summary rows name only the route period | Add a pointer to `sec-ssr-ids-neutral-refinement`. This is navigation only |
| S7 | Runtime-domain prose (`error_model/serialized-release-and-error-format.adoc:482–487`) | The input domain sits in exterior prose that the no-panic and no-abort items cite | Move it into a linked `def~`. This is independent of O1-A but gates M7's no-panic claim |
| S8 | RPC response after generator exhaustion | Server response production and the 2^64 refusal compose ambiguously | Split attempt-to-construct, submit-constructed and count-unsent duties, as the dispatcher already does. Out of O1-A's text, owned by `up-l2` RPC |

## 3. MAY change (options, with a recommendation now)

| Option | Recommendation |
|---|---|
| Lift §3.3's local `def~uuid-recoverable-operation~1` and `def~uuid-convenience-operation~1` into `basics/error_model.adoc` | **Keep them local (decided).** No other chapter uses them yet, and lifting them would require new anchors in a sealed chapter whose RPC and frame content is unrelated. If URI or another chapter adopts the same channel split, move both definitions together with an alias anchor left in `uuid.adoc` in that change |
| State an order-preserving packing in each configuration package | Optional. It turns the same-millisecond departure in the monotonicity disposition into "followed" |
| `Refines::` metadata rows on overlay items | Optional, navigation only. It adds no force or coverage |
| Exercise the neutral `*MAY*` (retained reading) outside runtime mode | The overlay fixes the option only in runtime mode. Elsewhere the element may decline. No change needed |

## 4. Corpus migration and SID lineage

### 4.1 Fixtures and incoming links

| Artifact | Change |
|---|---|
| `basics/uuid_string_serialization.feature` L21–22, L40 | Retag `req~uuid-hex-and-dash-write~1` → `dsn~uuid-hex-and-dash-write~2` and `req~uuid-hex-and-dash-read~1` → `dsn~uuid-hex-and-dash-read~2`. The malformed outline (L40) → `dsn~uuid-hex-and-dash-read-malformed~2`. Add: uppercase valid input (exact bits), a version-4 and a wrong-variant string → `dsn~uuid-hex-and-dash-read-invalid~2`, an output sentinel unchanged on failure → `…-read-no-delivery~1`, and recoverable form → `…-read-recoverable~1`. The existing vector `00000000-0001-7000-8010-101010101a1a` is a valid uProtocol UUID (verified) |
| `basics/uuid_protobuf_serialization.feature` L20–21 | Retag → `dsn~uuid-proto-write~2`, `dsn~uuid-proto-read~2`, plus `dsn~uuid-proto-wire-write~1` and `dsn~uuid-proto-wire-read~1` for the round trip. Both vectors decode to valid uProtocol UUIDs (verified with libprotoc 35.1). Add `M L 09` (unparsable) → `…-read-malformed~2`, and `M Z L` and empty bytes (invalid, not malformed) → `…-read-invalid~2` |
| `basics/uattributes_uuid_validation.feature` L25 | The step "id is parsed from `<uuid_string>`" now fails at the v7-only read before send. Build `id` from raw `msb`/`lsb` at the protobuf-message boundary, keep a valid v7 send control, and keep the tag `dsn~utransport-send-error-invalid-parameter~2` |
| `up-l1/bindings/cloudevents.adoc:282` | `#req-uuid-hex-and-dash-read` still resolves (legacy alias on `dsn~uuid-hex-and-dash-read~2`, B:L297). Retarget "UUID version enforcement" `#uuid-overview` → `#dsn-uuid-hex-and-dash-read-invalid` (standalone v7-only read) and `#dsn-uuid-spec`, because the sealed version-enforcement table no longer exists |
| `cloudevents.adoc:177`, `:1140` | Aliases resolve. Mixed-case acceptance with exact bits is now explicit at `dsn~uuid-hex-and-dash-read~2`. No change needed |
| `basics/uattributes.adoc:348` | Its claim that standalone parsing is independent still holds. Note that standalone reads now reject non-v7 values, so "independent" means *separately owned*, not *more permissive* |
| `basics/uattributes.adoc:817`, `:1042` | `#data-model-definition` and `#dsn-uuid-spec` are preserved. No change |

### 4.2 SID lineage (sealed → O1-A; O1 draft revisions noted where O1-A changed them)

| Sealed SID | O1-A SID(s) | Nature |
|---|---|---|
| `dsn~uuid-spec~2` | `dsn~uuid-spec~3` | "produces" narrows to "issues a fresh UAttributes UUID". Copies and discarded candidates are excluded |
| `req~uuid-type~2` | `req~uuid-type~3` + `def~uuid-candidate~1` | Two literal unsigned fields → a type over 128-bit candidates exposing `msb`/`lsb` bit for bit |
| `req~uuid-hex-and-dash-read~1` | `dsn~uuid-hex-and-dash-read~2`, `…-read-malformed~2`, `…-read-invalid~2`, `…-read-no-delivery~1`, `…-read-recoverable~1` | **Behaviour change:** non-v7 standalone reads flip from accept to **reject** (owner policy, Synthesis Finding 3). A new kind means a new identity |
| `req~uuid-proto-read~1` | `dsn~uuid-proto-read~2`, `dsn~uuid-proto-wire-read~1`, `…-read-malformed~2`, `…-read-invalid~2`, `…-read-no-delivery~1`, `…-read-recoverable~1` | Same flip. The wire path is mandatory, either direct or composed |
| `req~uuid-hex-and-dash-write~1` | `dsn~uuid-hex-and-dash-write~2`, `…-write-invalid~2`, `…-write-no-delivery~1`, `…-write-recoverable~1` | Adds lowercase canonical output and the invalid-write rejection (guarded by "type can hold") |
| `req~uuid-proto-write~1` | `dsn~uuid-proto-write~2`, `dsn~uuid-proto-wire-write~1`, `…-write-invalid~2`, `…-write-no-delivery~1`, `…-write-recoverable~1` | As above |
| none | `def~uuid-valid~2`, `def~uuid-attempt~1`, `def~uuid-generator~2`, `def~uuid-wall-clock-reading~2`, `def~uuid-current-reading~1`, `def~uuid-latest-observation~1`, `dsn~uuid-unix-ms~3`, `dsn~uuid-no-fabricated-time~1`, `dsn~uuid-unix-ms-fallback~2`, `dsn~uuid-unix-ms-retained~1`, `dsn~uuid-generator-scope~2`, `dsn~uuid-monotonic~3`, `def~uuid-hex-and-dash~1`, `def~uuid-proto-message~2`, `def~uuid-read~2`, `def~uuid-write~2`, `def~uuid-recoverable-operation~1`, `def~uuid-convenience-operation~1`, `dsn~uuid-failure-returned~1`, `dsn~uuid-convenience-ops~1` | New against sealed. Revisions advance the 2A → O1 draft line wherever O1-A changed meaning |

**Retired O1 draft SIDs** (never sealed): `def~uuid~1` and `def~uuid-data-model~1` → `def~uuid-candidate~1` + `def~uuid-valid~2`. `req~uuid-storage~1` and `req~uuid-prevent-invalid~1` are cut because they relax no duty (Charter I.1). `dsn~uuid-unix-ms-required~1` → `dsn~uuid-no-fabricated-time~1`. The four umbrellas `req~uuid-read~1`, `req~uuid-read-failure~1`, `req~uuid-write~1` and `req~uuid-write-failure~1` → informative navigation (single-owner leaves, no duplicate tests). `req~uuid-checked-ops~1` → four `…-recoverable~1` leaves. `req~uuid-unchecked-ops~1` → `dsn~uuid-convenience-ops~1` + baseline `dsn~uuid-failure-returned~1`.

**Overlay SIDs:** 47 sealed, all preserved verbatim, plus 4 new `req~ssr-ids-{unix-ms-carried,good-reading-range,setup-reading-range,uuid-conversions-recoverable-only}~1`.

### 4.3 Split witnesses (outcome splits under one trigger)

| Pair | Violates only the first | Violates only the second |
|---|---|---|
| write-invalid / write-no-delivery | Reports success and delivers nothing | Reports failure after emitting one character or setting one field |
| read-invalid / read-no-delivery | Accepts v4 without delivering, for example a success status with an untouched out-parameter | Reports failure but writes the v4 value to the caller's out-parameter |
| `dsn~uuid-unix-ms-fallback~2` / `dsn~uuid-unix-ms-retained~1` | (A permission; it relaxes `dsn~uuid-no-fabricated-time~1`) | Issues under the fallback with 91 or 100 while 90 is the latest observation |
| `…-recoverable~1` / `dsn~uuid-failure-returned~1` | Offers only a convenience form | Offers a recoverable form plus an *implicit* terminating form |
