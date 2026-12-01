# Offline interface translation coverage — staged first pass

Status: **not exhaustively audited**. The translation-coverage checklist item remains unchecked. No screen-wide completeness or linguistic-review sign-off is claimed.

## Saved-item copy checkpoint

`app/interface_catalog_saved_items.py` supplies 20 fixed/static and date-template
keys × 38 non-English Settings locales (760 literal fields), plus 14 Russian/Urdu
helper entries (seven keys × two locales). Existing helper translations in the
36 base locales are not regenerated or overwritten; both groups use additive
`setdefault` registration and English remains the source identity. The literal
`{date}` slot and 255-character hint are preserved.

`app.test_saved_items_translation.SavedItemsTranslationTests` has **VERIFIED
four checks passing** in the supplied standalone run. The observed missing-catalog
candidate count fell from **163 to 143**, with zero saved-item catalog gaps;
143 is a recorded after-count, not an expected count or global test assertion.
One standalone JavaScript fixture repair supplied `const isTrue = Boolean`
before evaluation; it changed no app/native code or translation values.
Completed saved-item and locale/policy tests are not repeated in this batch.
Backend feedback, `_notice`, dynamic chips and other groups remain pending
outside this bounded batch. The first translation and wider audit items remain
**OPEN**.

Saved-item component code, raw member notes/titles/locations/summaries/dates,
callbacks, limits, loading/busy and accessibility behavior are unchanged. No
account, database, API, provider, navigation, assets or design changes are made.
Independent linguistic and responsive/RTL browser review remain pending.

## Community search copy checkpoint

`app/interface_catalog_community_search_copy.py` supplies exactly nine static
whole-phrase keys × 38 non-English Settings locales: **342 literal entries**.
The search guidance/actions, two empty-state headings and paragraphs, contact
acceptance/status labels and absent-handle label use the existing reactive `ui`
lookup. Registration is additive with `setdefault`, including Russian/Urdu in
their existing additional Settings catalogs; English remains source identity.
The technical `@username` example is preserved exactly in every corresponding
hint. No other phrases, backend feedback or dynamic metadata are added.

`app.test_community_search_copy_translation.CommunitySearchCopyTranslationTests`
supplies **four focused checks, VERIFIED passing**: literal shape/locale/slot/
native-script/token integrity, runtime catalogs and English identity, Node
execution of the real compiled reactive lookup across all 38 locales plus English
with the Boolean fixture helper, and component AST/render/callback/raw-content
contracts plus a bounded audit requiring zero findings for these nine sources.
The observed missing-catalog candidate count fell from **143 to 132**. These are
recorded before/after counts, not expected values, causes, or global assertions.
One typed `ObjectVar` fixture-only repair enabled the component render assertion;
it changed no app/native code or translation values.

Member names, handles, headlines, cities, nationalities and status labels remain
raw. Maya/maya.lisbon/Porto/Portugal examples, search/request callbacks, arguments,
busy/role guards, validation, safety/report/block controls and photos are
unchanged. Existing Inter, white/warm-white, charcoal, apricot-orange controls,
responsive grids/cards and opaque Community tabs are retained. No account, DB,
API, assets, dependency, navigation or layout changes are made. Independent human
linguistic and responsive/RTL browser review remain pending; this is not blanket
UI or native-language certification. Other groups, backend feedback and dynamic
metadata remain pending; the larger first translation and audit items stay
**OPEN** and no plan status is changed.

## Profile request, calendar, verification and shared utility copy checkpoint

`app/interface_catalog_profile_request_copy.py` supplies 34 authored whole-phrase
and named-slot sources for all 38 non-English Settings locales (1,292 literal
entries), plus eight Russian/Urdu-only helper fields. Registration is additive
with `setdefault`, preserving the existing 36-language values and filling only
Russian/Urdu helper gaps. English remains the source identity. The catalog
retains the `{count}`, `{date}`, `{rating}` and `{filename}` slots, the exact
trailing verification-label separator, Go and Help branding, and `.ics`/`ICS`
format markers; no member-authored text is used as a lookup.

The requested display-only profile calendar/request/verification labels, review
refresh control and world-search loading/listbox captions are wired reactively.
Calendar feedback localization recognizes only its three fixed backend messages
and the exact anchored appointment-count notice with the existing filename;
unknown messages pass through unchanged. Profile job/application/review/search
content and state values, calendar queries/export behavior, actions and existing
responsive styling remain untouched.

`app.test_profile_request_copy_translation.ProfileRequestCopyTranslationTests`
supplies three focused catalog/runtime/compiled-component checks, VERIFIED with
all three passing. The reported catalog-gap candidate inventory moved from 132
to 108; these staged static-inventory counts are observations, not exhaustive
app review or global test assertions. A test-only exact canonical `field_label`
call-site exclusion recognizes the proven reactive `ui(label)` / `ui(hint)`
helper and keeps the real gap guards intact; no app/native code changed in that
repair. This bounded copy group is not a whole-profile or backend-feedback
translation claim. Other dynamic status/category/feedback/group metadata remains
pending. Both first translation and wider audit checklist items remain OPEN; no
plan status changes.

## Membership notice and map-control static-copy continuation

`app/interface_catalog_membership_map_copy.py` adds exactly 16 static whole-
phrase sources for all 38 non-English Settings locales (608 authored literal
entries). Russian and Urdu are registered additively in their existing Settings
catalogs; all locales use `setdefault`, and English remains source identity.
Translations preserve the Go and Help and Stripe names, the literal 10/1 annual
and 2/1 monthly request limits, the distinct one-year/one-month visibility
periods, and the meaning of open requests. “Upgrade” is rendered as a membership
tier change, while the Go/Get action text conveys offering or seeking help without
changing canonical mode values. Exact source/locale/key shape, unique nonempty
phrases, name preservation, number constraints and placeholders are guarded.

Only the seven existing static map wrappers now use reactive `ui` captions: the
brand lockup, map-tools label, grouped-poster close button and dialog label, and
tour mode group. Existing membership copy was already reactive; this group fills
its 11 fixed catalog bindings without changing `paywall.py`. Dynamic notice
content, counts, state feedback, membership actions, tier/renewal/limit data and
all member-authored content remain outside this batch. Map behavior, handlers,
provider, privacy, mode values, classes, icons, geometry and responsive design
are unchanged.

`app.test_membership_map_copy_translation.MembershipMapCopyTranslationTests`
supplies three focused catalog/runtime/component checks, VERIFIED with all three
passing in the supplied run. The observed inventory moved from 108 to 85 reported
candidates after this membership/map group; the count is a non-exhaustive static
observation, not an assertion or global coverage measure. The earlier base-36
audit does not establish Russian/Urdu completeness; the group checks all 38
non-English Settings locales. This is not exhaustive app/native-copy review or
independent linguistic/legal certification. Broader UI, dynamic metadata/state
feedback/helpers, embedded controls and browser/RTL review remain pending. Both
first translation and wider audit checklist items remain OPEN; no plan status
changes.

## Discovery detail, list, offer and direct-request copy continuation

`app/interface_catalog_discovery_detail_copy.py` adds 34 exact fixed sources for
all 38 non-English Settings locales (1,292 authored entries), plus four Russian
and Urdu-only entries for the existing `For` and `Duration period unit` keys.
The two count suffixes keep their canonical leading spaces; native suffix text is
inserted after the existing colored numeric span, with the existing 0/1/many
selection unchanged. Five templates retain exact `{title}` / `{name}` slots and
insert member-authored values literally. Registration is additive with
`setdefault`, including Russian/Urdu catalogs, and the existing base-36 values
for the two extra keys are preserved. English remains source identity.

The bounded reactive wiring covers selected-request labels and accessible
open-actions, the list headings/empty states/map guidance, share/bookmark group
label, accepted/pending/own-request display copy, offer labels and accessibility
text, direct-request static controls, detail conversation labels, and request
photo accessibility. Member names/titles, descriptions, locations, languages,
photos, currencies, period values, drafts and all request data remain untouched.
Count styling and branching, select values, form IDs, validation, callbacks,
status/eligibility guards, classes, geometry, filters, map/provider behavior and
feedback state are unchanged. The latest two visual fixes remain unchanged: the
shared circular single-user avatar is retained and no guest-map status blob is
reintroduced; the supplied checks recorded two visual-fix tests passing and a
signed-out root-map screenshot review.

`app.test_discovery_detail_copy_translation.DiscoveryDetailCopyTranslationTests`
was **VERIFIED with all three checks passing**. Its test-only raw-field assertion
now includes `group_request_choice`; a direct member-data assertion and typed
component construction confirmed the request-title/name/language fields remain
raw. No application or translation-catalog changes were needed for that repair.
The reported catalog-gap candidate inventory moved from 85 to 55; these are
observations, not expected values or global assertions. The signed-out root-map
screenshot rendered successfully; this does not represent a signed-in metrics
browser review. These exact 38 non-English catalog entries and English identity
are scoped checks, not certification of every existing key in all 39 Settings
locales. Profile metrics, community, saved-item and policy groups are untouched.
Dynamic backend notice/validation/error feedback, request metadata,
helper/provider labels, browser/map-engine copy, linguistic review and
responsive/RTL browser verification remain pending. Both global translation and
audit checklist items remain OPEN; no plan status changes.

## Profile metrics presentation-copy continuation

`app/interface_catalog_profile_metrics.py` adds exactly 47 authored sources for
all 38 non-English Settings locales (1,786 literal entries), plus eight
Russian/Urdu status labels. The 47 sources were absent in all 38 locale catalogs;
the 19 display-helper phrases were not pre-existing translations. Registration
uses `setdefault`, including the Russian/Urdu additional Settings catalogs, and
preserves every existing base-language status translation. English remains
source identity. Six named-slot templates retain the exact `{radius}`, `{count}`
and `{sample}` placeholders; `km` remains the standard SI unit. The two
capitalization variants of the metrics heading intentionally share their
appropriate native wording.

Only `app/components/profile_metrics.py` presentation lookups are changed:
static headings, help text, empty states, scopes, range accessibility labels,
category labels, request status, fixed privacy/error notices, and demographic
summary templates now resolve reactively from the selected interface language.
Category names are localized as controlled catalog data; member-written request
titles, keyword rows and raw nationality values remain untouched. Numeric
measurements, counts, chart-free rank bars, thresholds/ranges, category values,
IDs, handlers, loading behavior, premium gating, database/state logic and all
existing styling/layout remain unchanged. No backend/state, account, API,
provider, schema, dependency, asset or navigation changes are included.

`app.test_profile_metrics_translation.ProfileMetricsTranslationTests` supplies
three focused catalog/compiled-Node/component checks. **VERIFIED: all three
checks passed.** The reported catalog-gap candidate observation moved from 55 to
44 after two targeted app repairs: the radius control's visible label now uses
the existing interface lookup, and helper age again uses the numeric
`helper_age_label` value. Test-harness repairs supplied the real JavaScript
`pyAnd` helper, corrected the age-versus-nationality fixture to expect three age
samples and four nationality records, used the rendered positional label
arguments rather than assuming literal IDs, and accepted the pre-existing Dutch
“Open” translation. The root map rendered after those repairs with no observed
regression to the logo, default avatar, map or icons; this is not signed-in
metrics browser verification. These focused component/expression checks are not
linguistic review or whole-screen certification. Dynamic/helper metadata,
unrelated backend feedback, canonical country/category enumeration, other
visible copy and responsive/RTL/browser review remain pending. The first
translation and audit items remain OPEN; no plan status changes.

## Traveller-search and shared-header copy continuation

`app/interface_catalog_find_people_copy.py` adds exactly 50 authored, full-phrase
sources for all 38 non-English Settings locales (1,900 literal entries), plus
13 helper sources for Russian and Urdu only (26 additional entries), for 1,926
new literal entries in total. All 50 main phrases were missing in all 38 locales;
the 13 helper phrases fill only the Russian/Urdu gaps while preserving their
existing base-36 translations. Registration is additive with `setdefault` in the
existing additional Settings catalogs for Russian/Urdu and the standard catalogs
for the other locales. English remains source identity. The eight main templates
retain their exact `{count}` or `{name}` slot, and the six helper templates retain
`{name}`, `{date}`, `{count}` and `{rating}` without translating or reprocessing
substituted values. The German `Name` entry is intentionally identical because
it is the native word; this is a source-specific exception, not an English-fill
rule. Existing complete translations for `Go and Help — back to the map`,
`Languages`, `Accept their request` and `Already contacts` are reused unchanged.

The traveller-search component already routed these labels through `ui`,
`ui_template` and the existing `field_label` helper; its structure and behavior
are unchanged. Only shared-header copy bindings and the two notification-delete
accessibility labels are now explicitly localized. Profile/member names, cities,
skills, languages, availability, status conditions, search values, request
payloads, notification titles/dates/actors, image sources, callbacks, IDs,
visibility gates and interaction guards remain untouched. Header geometry,
brand asset and shape, avatar behavior, notification sheet, opaque headers,
traveller cards, responsive layout and all colors are unchanged. No state,
backend, database, service, dependency or asset changes were made.

The Burmese (`my`) main row's 50 entries were mistakenly authored in Malay;
that one row is now Burmese in Myanmar Unicode. The eight named template slots
are substitutions, not prose, and the native-script guard excludes only those
slots and the exact `Go and Help` brand from its Latin-prose check. Component
render fixtures use the actual `PersonResult` type, and compiled Node lookups
receive the real registered catalogs rather than overlays that could conceal a
registration gap. The profile-metrics `my` catalog is untouched.

`app.test_find_people_copy_translation.FindPeopleCopyTranslationTests` supplies
three focused catalog, actual-compiled-lookup/template/status, and semantic
component-contract/render checks. **VERIFIED: all three passed (3 tests, 0
failures, 0 errors)** after the Burmese catalog and test-harness repair. The five
exact shared native-identity translations are explicitly present in their
catalogs: German `Name`, Dutch singular `contact`, French singular and plural
`contact` labels, and Romanian singular `contact`. These are proven catalog
entries for those source/locale pairs, not English-fallback exemptions. The
post-change CLI inventory found 124 total static candidates and only two
candidates with missing locale entries: numeric `1000 km+` and monogram `N`;
the earlier 44-gap observation therefore became 2, not a claim of whole-UI
coverage. Raw-phrase audit output can include sources already registered, and
`field_label` arguments are already localized inside that helper. The signed-out
root-map screenshot passed after the traveller-copy repair; it is not evidence
from a signed-in or private browser session. Backend feedback, dynamic
metadata/date formatting, country enums, shared/default accessibility copy,
independent native-language review, and browser/RTL/responsive verification
remain pending. Both global translation and wider audit items remain OPEN; no
plan status changes.

## Interpolated-caption translation continuation

`app/interface_catalog_caption_templates.py` adds exactly three complete
interpolated captions for all 38 non-English Settings locales (114 explicit
literal translations). The note, score and helped-count values remain untouched
substitutions; the score keeps its `/100` denominator and the count describes
times helped. English remains source identity, and base-language plus
Russian/Urdu Settings catalogs are extended additively with `setdefault`.
Only the existing Admin safety-note and pending-application score/helped
captions are wired to these templates; their guards, values, icons, styles,
callbacks and member/admin-authored note text remain unchanged.

`app.test_caption_templates_translation.CaptionTemplatesTranslationTests`
contains exactly three focused catalog/script/slot, real-catalog compiled Node,
and component AST/render checks. **VERIFIED: all three checks passed** after two
harness-only repairs: Python expected-value formatting now uses `str(value).join`
and the component AST filter is limited to source 3. The post-caption offline
CLI inventory reported 121 static candidates, with two missing-locale entries
(`1000 km+` and `N`) and only the two remaining SI ` km` template audits; these are
observations, not a global completeness claim. The root-map screenshot passed
after one timeout retry. Private-caption browser verification was not performed.
Backend feedback, dynamic metadata/date formatting, country enums,
shared/default accessibility text, native-language review, and browser/RTL/
responsive checks remain pending. Both global translation and audit items
remain OPEN; no plan status changes.

## Contact feedback presentation continuation

`app/interface_catalog_contact_feedback.py` supplies exactly 19 literal and 11
single-slot contact-feedback sources for all 38 non-English Settings locales
(1,140 static authored entries). The 19th literal is the actual shared
`BLOCK_UNAVAILABLE_MESSAGE`, retaining its neutral unavailable meaning without
revealing which member blocked whom. Eight templates preserve `{name}` and three
preserve `{limit}`. All 38 locale rows are explicit, including Burmese (`my`);
English remains source identity. Catalog registration is additive with
`setdefault`, including Russian/Urdu Settings catalogs, and `COMPLETE_KEYS` is
extended only with these sources. Existing translations, raw state values and
all member-authored content remain unchanged.

The presentation-only `contact_feedback` formatter recognizes only the exact
19-source literal whitelist and the 11 anchored templates. It reuses current
Auth interface text reactively, inserts captured names/numeric limits literally
in a single pass, and leaves unknown/already-localized text untouched. Shared
error/success banners normalize only the exact raw `ContactsState.error` and
`ContactsState.success` Var references; the Inbox compose error paragraph uses
the formatter directly. All guards, semantic roles, classes, callbacks, other
state fields and workflows remain unchanged. No state, database, auth/access,
privacy, member data, notifications, toast, or layout changes are included.

`app.test_contact_feedback_translation.ContactFeedbackTranslationTests`
contains exactly three focused catalog/slot/native-script/additive-registration,
real-catalog compiled-Node adversarial-value, and shared-banner/custom-paragraph
checks. **VERIFIED: all three passed (0.263 seconds), and the root-map screenshot
rendered successfully.** The ownership dispatch uses exact `_js_expr` matching;
English source fallback remains identical, and the two shared banner paragraphs
now dispatch only their owned state feedback. Earlier winning Forum session-expiry
text remains intact because `EVENT_CONTEXT_KEYS` excludes that key from Event
registration and account-password registration uses `setdefault`. Catalog keys
are deduplicated in `COMPLETE_KEYS`. No independent native-language or private
browser review is claimed. Toasts, dynamic dates/country enums/fallback metadata,
other backend/ValueError feedback families, shared accessibility copy, and
responsive/RTL/browser verification remain pending. The first global translation
and wider audit items remain OPEN; no plan status changes.

## Non-contact direct-message feedback continuation

`app/interface_catalog_noncontact_feedback.py` defines exactly 14 literal
feedback sources and one `{limit}` template in the order used by
`NonContactMessagingState`, including its actual neutral `BLOCK_UNAVAILABLE_MESSAGE`.
The 15 full-sentence sources have explicit authored entries for all 38
non-English Settings locales (570 entries), including Burmese (`my`), while
preserving the Go and Help brand and the exact template slot. Registration into
the 36 base catalogs and Russian/Urdu additional Settings catalogs is additive
with `setdefault`; `COMPLETE_KEYS` is extended, and English remains source
identity. Existing contact, Forum, shared and auth winning values are not
replaced.

The presentation-only `noncontact_feedback` formatter uses the reactive current
interface-text lookup, an exact literal whitelist and one anchored escaped
numeric-template match restricted to ASCII decimal digits. It substitutes the
captured limit once without changing it, while unknown and already-native text
passes through unchanged. Shared error/success banner paragraphs dispatch only
exact `NonContactMessagingState.error` / `.success` Vars after retaining the
existing narrow ContactsState normalizer. The canonical banner guards, roles,
classes, white-text/centered options, NonContactPanel wiring, message bodies,
subjects, names, previews, photos, value errors, state, and responsive design are
unchanged.

`app.test_noncontact_feedback_translation` contains exactly three focused
catalog/registration, real-catalog compiled-JavaScript, and owned-banner/panel
checks. The supplied combined run of the three Noncontact checks and three
Contact-feedback checks **VERIFIED all six passing (0.519 seconds)** after one
test-only repair to the Czech Latin-script classification map. That adjustment
changed no application or catalog content. No independent native-language or
private-browser review is claimed. Notifications/toasts, dates, country enums,
fallback metadata, the `1 thread` / `N threads` label, shared accessibility
copy, and other backend/ValueError feedback families remain pending. The first
global translation and wider audit items remain OPEN; no plan status changes.

## Message photo and deletion feedback continuation

`app/interface_catalog_message_media_feedback.py` defines exactly 24 fixed
source strings for staged-photo removal, signed-in conversation upload and
attachment validation, conversation changes, message validation and deletion,
and the surfaced oversized-source-photo exception. The 24 full phrases have
explicit native-authored rows for all 38 non-English Settings locales (912
literal entries); English remains source identity. Exact punctuation is retained,
including the two sources without terminal periods. JPEG, PNG, WebP, MB, the
five-photo cap, 3 MB bounds and 2000-character limit retain their meanings.
Registration adds the entries with `setdefault` to existing base and Russian /
Urdu Settings catalogs and extends `COMPLETE_KEYS`, preserving earlier winning
translations. The strict static rows do not include exceptions handled internally
without user-visible state feedback.

The presentation-only literal-whitelist formatter is wired into the existing
photo-attachment error paragraph and shared owned-feedback dispatcher for the
exact MessageDeletionState error/success and MessageAttachmentState error Vars.
The existing Contact, Noncontact and Job feedback formatters also recognize only
the additive fixed-message whitelist after their existing template branches;
this allows photo-persistence ValueErrors surfaced through those owning state
fields to translate. Unknown strings, member-authored content, and already-native
text remain unchanged. Existing banners, roles, upload controls, limits, MIME
acceptance, callbacks, state, file handling, database behavior, attached-image
references and responsive white/apricot-orange presentation are untouched.

`app.test_message_media_feedback_translation` defines three focused
catalog/registration, compiled-JavaScript propagation, and owned-banner/upload
checks. **PENDING actual direct execution; tests defined are not a verified
result.** The current offline CLI snapshot reported 121 static candidates,
including only the two missing-locale candidates `1000 km+` and `N` plus two SI
` km` template audits; helper `field_label` arguments are not proof of remaining
untranslated sources. This inventory is not exhaustive. The earlier root-map
screenshot rendered after UI wiring, but private-browser and native-human review
remain unverified. Remaining toasts/notification titles, dates/countries/fallback
metadata, shared accessibility copy and other backend feedback families remain
outside this scope. Global translation and audit items remain OPEN; no plan status
or global-completion claim is made.

## Completed source groups

The selected-key manifest has been expanded beyond the original 162 fixed source keys. Each key explicitly included in that manifest is populated for every one of the 36 currently offered non-English locales; this is not a manifest of all visible app copy. English remains the original source. The existing language choices and saved preferences are unchanged. Existing legacy Hausa catalog compatibility is retained without adding a language choice.

- **Shared navigation and actions:** the existing 32 core navigation/action keys, plus search, filters, clear/save, contact/message actions, request actions, description/map/original-language controls, and loading/saving/sending labels.
- **Guest/auth registration form:** name, email, phone, password and confirmation labels; phone accessibility labels; birth-date labels, placeholders and all twelve Gregorian month names; age/privacy hint; required agreement checkbox; registration/sign-in tabs and submit/loading copy. Personal-name/email examples, country-code labels and submitted values are unchanged. The two fixed sign-in validation errors are localized reactively from their unchanged source text.
- **Map/search controls:** input placeholder, search accessibility text, filter open/close titles, unread-notification label, save-search action/accessibility copy, clear-filter action/accessibility copy, description and Show on map controls, and the More filters disclosure. Escape dismissal/focus now uses stable element IDs rather than translated accessibility text.
- **Community / Forum:** Forum/Events/Reviews navigation remains covered. The Forum pass supplies its taxonomy (all 18 canonical subjects including the existing Events key), dropdown and multi-selection controls, topic/comment composers, required and length hints, placeholders, count/limit/allowance templates, badges, avatar/control accessibility labels, both detailed empty-state paragraphs, premium prompts, fixed submission feedback and both Forum toasts. Display labels are separate from canonical stored subjects and member-written content. The Events feature group is now covered by the separate bounded continuation below; Reviews remain limited to the display chrome listed here.
- **Reviews display chrome:** received-review headings, My reviews, To review, review loading label, both empty-state messages, recipient-response heading and kindness badge. Review comments, responses, reviewer names and task titles remain original.
- **Settings/profile:** appearance choices and hint, date-format choices and heading, distance-unit choices and hint, profile disclosure headings, saving/sign-out actions, language choice, and the shared notification-feed loading/empty/activity controls. This does not include every notification-preference description or profile field.
- **Requests:** shared form labels now have complete catalogs for job title/description/category/date/rewards; request-history rewards and no-review labels are wired. Count-aware section headings and workflow-specific copy are still pending.
- **Inbox:** toolbar/search/actions, generic empty headings, clear/back labels, loading contacts, and sending controls. Conversation previews, names, subjects, message bodies and member-written requests remain original.
- **Onboarding:** all eight existing onboarding-title keys, the introductory language explanation and incomplete-coverage notice retain their catalogs. The story paragraphs/definitions, event-example labels, safety commitments, agreement/warning copy, permission descriptions and choices, tour prompt and tour controls remain covered. This continuation adds a separate, exact-key setup/privacy group for nationality/country and username prompts/feedback, skill/language guidance, private-pin map messages, first-request prompt/celebration, and the location-sharing privacy statements. Permission metadata uses reactive lookups; controls wrap. Step/tour counters use localized words without changing numeric progress. Detailed tour bodies, first-request form errors and map-engine accessibility copy remain incomplete.

Translations are static authored catalog data, with strict row-length validation. No live translation provider, automatic browser translation, member-content processing or database/schema change was introduced. Existing optimistic language switching and preference persistence are retained. The incomplete-translation notice remains visible in Settings/onboarding because wider coverage is genuinely incomplete; the notice itself is now localized.

## Next audit groups

1. Onboarding: detailed eight-step guided-tour bodies/headings beyond shared labels, first-request form errors and map-engine accessibility controls. The static story/safety/permission paragraphs and the bounded setup/privacy group listed above are covered; this does not certify the whole onboarding surface.
2. Guest/auth: wider legal/policy screens beyond the seven covered sources, some member-only join-wall reasons (helper/search-specific explanations), validation and provider/session failure messages beyond the bounded account-feedback sources, and longer invalid-link variants. Password-reset short error/success messages are covered. Verification state headlines/details and resend controls are covered; see the bounded guest-intro/verification-explanations continuation below for the localized introductory cards, preview notice and three security explanations.
3. Category/reward/filter option labels, distance/availability summaries, search groups, member/profile/request detail metadata, placeholders and count/plural templates. Keep stored values and member content separate from their display labels.
4. Membership purchasing chrome beyond the Forum-specific reason and allowance paragraphs. The shared report dialog and its server feedback now have the bounded offline catalog below; private-block controls retain their separate bounded catalog. Other safety/report-history and purchasing workflows remain outside this group.
5. Wider app-wide translation audit and linguistic/layout verification. The Events feature group has a focused offline pass below, but its catalog still requires independent linguistic review and does not certify other screens.
6. Review scores/categories, rating/plural accessibility templates and review-writing/report/share workflows.
7. Remaining profile verification and other profile copy/feedback, and security copy beyond the bounded account-password group below. The private blocked-members section has a separate bounded catalog. Settings notification preferences/radius text and the dynamic date example have their separate bounded catalog; none of these groups certifies all Settings/profile copy.
8. Requests count-aware headings, offers/quotes/completion/history flows, bookmarks and saved-search feedback.
9. Inbox filter-type metadata, dynamic accessible names, empty-state explanation paragraphs, address-book details, composer/chat/review/report/photo workflows and server feedback.
10. Notification titles containing actor/task names, remaining toasts/banners, map-engine controls, help/policy/membership screens and admin copy where applicable.

Use translated templates with explicit original substitutions for names/titles; never translate a whole sentence containing member content by dictionary lookup or by a service. Linguistic review should specifically check terminology, consent/privacy precision, grammatical/plural forms, RTL flow, and genuine borrowed words that naturally coincide with English.

## Guest/auth/onboarding continuation

New offline source groups are in `interface_catalog_welcome`, `interface_catalog_entry`, `interface_catalog_confirmation`, `interface_catalog_entry_feedback`, and `interface_catalog_entry_templates`. They include authored phrases for all 36 offered non-English locales, with strict exact-key row construction. No provider call, runtime translation, prefixed pseudo-translation or locale-generated placeholder is used. English remains the source locale.

Guest join-wall benefits, title/confirmation chrome, list headings/empty-state paragraphs and list load errors are reactive. Registration validation for missing names, invalid email, full birth date, minimum age, consent, account-creation failure and duplicate email is covered; other validation remains pending. Forgot-password controls, generic non-enumerating reset/resend responses and cooldown notices are localized. Reset form labels, actions, short validation/invalid/save-failure/success messages and its success toast are wired. Verification state headlines/details, resend feedback and confirmation toast are wired; the guest-intro/verification-explanations continuation separately localizes the three fixed onboarding/email-security paragraphs. Personal-name/email input examples, country names, spoken-language matching values, form names, consent values and submitted credentials remain unchanged.

Long labels can wrap, permission choices wrap, auth/guest/reset/verification surfaces carry the selected language/direction, and the tour overlay explicitly carries RTL direction. No signup, verification, password-reset, routing, navigation or database workflow was refactored. Technical accessibility labels in the affected controls now use localized semantic labels rather than hardcoded English titles; the guest task title is still original text appended to a localized action label.

This is an incremental expansion, **not total coverage**, not completion of the second unchecked translation item, and not independent linguistic-review sign-off. Browser layout verification and consent/terminology review across all languages remain pending. Keep the incomplete-translation notice until the global source/template/state audit and visual verification actually pass.

## Forum continuation

The new bounded catalog groups are `interface_catalog_forum`, `interface_catalog_forum_text`, and `interface_catalog_forum_feedback`. Every newly introduced fixed key and template has a static authored entry for all 36 offered non-English locales. Numeric counter and validation templates keep named parameters; singular replies have their own key, while plural translations use grammatical count-labelled forms where appropriate. English continues to use the source text.

`CommunityState` retains its original drafts, filter values, source counters and error/success properties. A separate reactive display mapping formats translated templates using the hydrated selected Auth language. Fixed error/success sources are looked up at display; the three numeric validation sentences use parameterized display templates. Forum toasts resolve the current language in a public async event using `self.get_state(AuthState)`. SQL, quota locks, writes and notification payloads are unchanged.

The subject taxonomy is controlled authored metadata, so `ui(topic["subject"])` is intentional. Topic/comment titles, bodies, previews, names and handles are never catalog lookups. Shared report/block buttons accept display-only accessible labels and titles without changing report excerpts or member parameters. Avatar accessibility overrides are likewise display-only. The existing Read more action, sticky opaque backing and orange selected tab remain intact. Forum language/direction are explicit; expandable labels and detail badges can wrap without changing draft keys.

The Forum continuation itself does **not** certify Reviews, shared safety-dialog bodies, membership checkout, other remaining feature groups or app-wide coverage. The two unfinished plan items remain unchecked. No independent linguistic-review or browser-verification sign-off is claimed.

## Events continuation

The Events catalog retains its static category, reward, month, weekday, and action rows, with phrase-level entries for private meeting details, exact-location privacy, map-location disclosure, request eligibility/expiry feedback, and calendar accessibility. The authored template catalog covers upcoming-event counts, attendee capacity/confirmation, selected-day counts, date ranges, date headings, photo counts, and distance labels. The new `interface_catalog_events_discovery` group supplies exact static phrase entries for discovery, calendar controls, event participation/status, empty states, helper requests, and event-photo accessibility across the 36 offered non-English locales and legacy Hausa. Exact locale/key coverage is checked, and named template slots (including repeated `{capacity}` fields) remain protected.

The Events planner form now has a separate explicit offline phrase catalog for all 35 requested photo, reward, budget, event-title/details, scheduling, helper-count, place, city/country, publish, navigation and explanatory-copy sources. Each source has a complete authored phrase for all 36 offered non-English locales and the retained legacy Hausa locale; source keys and locales are validated exactly and the group is merged into `EVENT_TRANSLATIONS`. The full instructions retain photo formats, five-photo and 3 MB limits, photo privacy guidance, positive/two-decimal budget and quote choices, required/optional fields, title/word limits, UTC and two-year date bounds, and free event-planning meaning. No runtime translation, fallback alias, generated pseudo-translation, UI/state/data change, or shared `Money`, `Other`, and `Guided tour` overwrite was introduced.

The Events discovery/participation and planner catalogs are bounded phrase groups, not complete Events translation certification or independent linguistic-review sign-off. The `interface_catalog_events_join_actions` group adds exactly 24 authored full-phrase sources for request-review singular/plural counts, event/member action labels, reward details, sign-in prompts, and join/withdraw/host outcome feedback across all 36 offered non-English locales plus legacy Hausa. Each locale row is length-checked, the locale set and placeholder multiplicities are validated, and the group is merged into `EVENT_TRANSLATIONS`; no generic aliases or shared `Money`, `Other`, and `Guided tour` labels are used as substitutes. The planner catalog's examples remain full clauses (including localized “For example” text), while technical file-format names and UTC remain standard identifiers.

The separate `interface_catalog_events_validation` row group now covers exactly 25 photo-validation and event form validation/publication feedback sources in all 36 offered non-English locales plus legacy Hausa. It includes the static-photo format and per-photo 3 MB limits, five-photo cap/removal guidance, event category/title/details/city/schedule/reward/currency/helper-count constraints, publication failure with form-and-photo retention, success feedback and the generic error label. Static rows are strictly zipped to the fixed source tuple, locales and per-locale keys are checked exactly, and `{limit}` placeholders are checked by name and multiplicity. All entries are merged into `EVENT_TRANSLATIONS`; no aliases or shared `Money`, `Other`, and `Guided tour` labels were introduced or overwritten. This group does not alter UI/state/data or event publishing behavior.

The additional `interface_catalog_events_geolocation` row group now covers exactly 20 fixed location and map-pin prompts, controls, browser permission/context feedback, and pin-placement status messages across all 36 offered non-English locales plus legacy Hausa. The rows retain the exact distinction between a private exact point and the approximate area shown on public maps, preserve secure-HTTPS and browser permission guidance, and keep the `{metres}` substitution slot unchanged. Static locale rows have strict source-count/key and placeholder validation and are merged into `EVENT_TRANSLATIONS`; dedicated tests check exact locale/source coverage and the privacy and secure-context contracts. No UI, state, saved location, event data, or schema behavior changed. The translation item remains unchecked: this is a bounded Events geolocation/pin group, not a complete Events or app-wide translation audit, and it does not claim independent linguistic or RTL/browser-layout review.

These are focused continuations, not complete Events translation certification: other labels, prompts, map accessibility instructions, and remaining templates still need review across every locale.
These are focused continuations, not complete Events translation certification: other labels, prompts, map accessibility instructions, and remaining templates still need review across every locale. This bounded group does not claim independent linguistic-review or RTL/browser-layout sign-off. The global incomplete-coverage notice remains necessary, and both translation-audit plan items remain unchecked. `EventState.events`, selected/hosted/joined source rows, canonical category/reward values, form names, date filters, notes, event/member titles, place strings, reward free text, and database payloads remain unchanged. Display-only card copies continue to preserve member-authored content. The browser language change is reactive and does not reload event rows. Join/confirm/decline permissions, UTC scheduling, two-year limits, source photo validation, and location privacy are not changed.

The planner Escape key targets the stable `gah-event-planner-close` ID; the keyboard focus trap and focus restoration remain. The calendar construction fixture now supplies reactive values, without changing the working calendar component. The Events template tests explicitly allow the natural identical `Start: {date}` phrasing in Danish, Dutch, and Swedish: “Start” is the ordinary date label in these languages, not an English fallback. This is a per-locale, per-source fixture exception; other source and locale checks remain strict. Focused tests cover offered locales plus the retained Hausa data, selected privacy/request-phrase regressions, shared-key preservation, template slots, component construction, language-switch source/draft preservation, and the stable Escape selector. Complete review of every Events source string, template grammar/plurals, technical terminology, RTL layout and browser behavior remains pending.

## Onboarding setup/privacy continuation

`interface_catalog_setup_privacy` contains exactly 26 fixed onboarding setup, feedback, map-pin, first-request and location-privacy sources. Every source has a static authored row for all 36 offered non-English locales plus the retained legacy Hausa (`ha`) locale; row lengths, exact source keys and exact locale coverage are validated. The catalog keeps the username rule at 3–30 lowercase Latin letters, digits, periods or underscores; the request-location disclosure retains the approximate 500 m–1 km offset; only a confirmed helper sees the accurate job location; and sharing a helper location is explicitly optional. The catalog is merged before other feature groups and uses `setdefault` so earlier authored Spanish, French and German entries remain authoritative. No member-written value, canonical country or spoken-language option is translated or rewritten.

The first-request celebration now uses the reactive interface lookup and inherits the onboarding language and direction. Existing onboarding validation, feedback sources, persistence, map geometry and submission behavior are unchanged. Focused standalone checks cover exact locale/source sets, untranslated aliases and templates, numeric privacy/rule constraints, representative privacy wording, and celebration wiring. An earlier focused suite run recorded 54 tests passing; that result is specific to the earlier suite and is not a run of the setup/privacy suite. A subsequent focused setup/privacy run exposed two test-assumption gaps (Burmese Unicode decimal digits and Hebrew's accurate spelled-out “one kilometre”); the targeted test-only repair normalizes decimal digits with `unicodedata.decimal` and recognizes the existing Hebrew wording without changing any catalog entry or validation rule. The repaired suite has not been reported as rerun here. The prior Events continuation also removed an English filler phrase. This incremental addition does not claim whole-app completeness, browser-layout verification or independent native linguistic review; both translation plan items remain unchecked.

## Guided-tour continuation

`interface_catalog_tour` adds a bounded, strictly keyed set of exactly 13 authored tour sources for all 36 offered non-English locales plus legacy Hausa. It includes the eight tour descriptions and five tour-specific headings; the remaining existing tour headings continue to use their established core/shared translations. Every title and body in the unchanged `TOUR_STEPS` source records is required in `COMPLETE_KEYS` and checked for every offered locale. The safety explanation retains all required details: select the suitable helper, jointly confirm the task, time, place and reward before meeting, and understand that an offer alone is not an agreement. Representative full-meaning fixtures cover Spanish, French, German, Arabic and Chinese. Existing `Your Profile` shared translations remain authoritative; tour entries use `setdefault` and the new catalog rows retain the same shared wording.

This group changes translation data and coverage tests only. Tour step order, target identifiers, tour persistence, state/navigation, UI structure, visual styling and direction handling are unchanged; the existing centered compact card continues to wrap long text and support RTL. The new exact-key coverage is supplied by `app.test_guided_tour_translation`. The full-app translation and audit items remain unchecked: this is a bounded guided-tour group, not certification of other screens or independent linguistic/browser-layout review.

## Account-password continuation

`interface_catalog_account_password` supplies exactly 14 fixed account-password sources for every one of the 36 offered non-English locales plus legacy Hausa (`ha`). The explicit static rows cover heading/action, current/new/confirmation field labels, loading text, current-password prompt, six-character minimum, mismatch/different-password guidance, save failure, incorrect-current-password feedback, success banner/toast and session expiry. Strict row construction validates exact locales, nonempty non-source translations and named-slot multiplicities. The group is included in `COMPLETE_KEYS` and merged last with `setdefault`; established Forum session-expiry wording and shared password-reset translations stay authoritative. No aliases, English-fill rows, live service or runtime phrase generation are used.

The existing password form now looks up fixed headings/actions/accessibility text and explicitly translates only its password error/success banner arguments. Stored feedback sources remain unchanged, so visible feedback follows the selected interface language without rewriting state. The success toast retrieves the current Auth language under the existing state context after the successful commit and uses the offline translation. Password form names, autocomplete, required/minimum lengths, validation order, conditional hash update, reset-token invalidation, rollback and session checks are unchanged. No authentication provisioning/login, extra database write, global banner-helper refactor, navigation or styling change is introduced; the existing collapsible profile information and responsive password fields remain intact.

Standalone checks are supplied in `app.test_account_password_translation` for all 14 sources/locales, no fallback, static rows, exact named slots, Unicode-decimal six-character constraints, representative meaning, shared-key preservation, reactive banner/toast wiring and successful/failed transaction behavior. The existing password security harness now supplies an English language preference for the new toast lookup. Only the failing Settings source assertion was repaired to tolerate whitespace around the exact `ui` literal call; the correctly wrapped UI is unchanged. Run `python -m unittest app.test_account_password_translation app.test_profile_account_security app.test_settings_notifications_translation`. These tests were not executed in this editing pass. Global translation and audit checklist items remain unchecked; exhaustive source coverage, independent linguistic review and mobile/RTL/dark browser verification remain pending.

## Profile personal-information and skills-form continuation

`interface_catalog_profile_forms` supplies 33 owned fixed sources for the Profile personal-information and My Skills forms, disclosure summaries, validation/save feedback, and private-email guidance. The explicitly requested source list contains 31 distinct phrases; the fixed private-email guidance and the My Information disclosure subtitle are also catalogued because the prompt requires both in the rendered form. Static authored rows cover all 36 offered non-English locales, while English remains the source. The exact locale/key sets and row lengths, nonempty phrases, named `{handle}` / `{count}` slots, handle-rule digits and biography limit are checked. All 23 controlled category labels reuse their existing native catalog entries; category keys, free-text skills/languages, handles, phone/country values, and form fields remain original data.

The profile form uses reactive lookups for owned labels, hints, examples/placeholders, controlled category chips, and the display-only skills summary. Member-written skill and language chips remain untouched; summaries localize only controlled category names and a count, never the free-text skill values. Root profile feedback uses a narrow fixed-source whitelist and exact matching of the two known ASCII handle-error patterns, inserting the original handle into a translated template; unrelated messages pass through verbatim. Successful skills/profile toasts use the current Auth language after the existing committed save. Field names, input defaults, state contracts, validation order and bounds, privacy behavior, SQL, commits, rollbacks, and account updates are unchanged. No database, external service, or broader feedback-helper changes were made. The bounded forms test suite is supplied in `app.test_profile_forms_translation`; execution and native linguistic/browser review are pending.

The preceding profile Membership information and More information link group covers 35 owned sources across all 36 offered non-English locales; its latest reported focused run passed 7 tests. Those tests were not rerun in this continuation. Policy-document bodies remain outside the completed link/chrome group. The overall 37-locale app-wide translation and audit checklist items remain unchecked; global visible-copy coverage, independent native-speaker review, browser/RTL/responsive verification and wider policy-body translation are still pending.

## Checks supplied

- Run the targeted catalog, source-contract, component-construction, preference-reactivity and member-content-preservation tests with `python -m unittest app.test_entry_translation_coverage app.test_offline_interface_coverage app.test_interface_languages`. The entry suite checks exact locale/key sets for each new group, every safety/permission source record, every story paragraph, template-field integrity, source-preserving reactive success display, accessibility title/placeholder contracts and original matching/submission values. These are bounded-group checks, not whole-screen or global certification.
- Run `python -m unittest app.test_guided_tour_translation app.test_guided_tour` for exact tour catalog/locale coverage, all title/body source records, safety-meaning fixtures, stable targets and tour behavior. The setup/privacy digit and Hebrew wording test repair is covered by `app.test_onboarding_setup_privacy_translation`; prior results for the separate 54-test suite must not be presented as a rerun of either suite.
- Run `python -m unittest app.test_forum_translation_coverage app.test_events_offline_translation app.test_events_join_action_translation app.test_events_validation_translation app.test_offline_interface_coverage app.test_entry_translation_coverage app.test_interface_languages` for the Forum and Events continuations. The focused Events suites check exact locale/key sets for discovery/participation, planner, join/action and validation/publication groups and existing templates, template-slot multiplicity, representative phrase semantics, shared-key preservation, component constructors, hydrated display switching without source/draft mutation, and stable Escape selectors. The validation suite checks the exact 25-source catalog, all offered locales plus legacy Hausa, named `{limit}` slots, photo-format/size constraints, quantity bounds, failure retention, and selected full-phrase regressions. The member titles, notes, descriptions and reward text remain source content. Tests are supplied but have not been executed in this editing pass.
- Run `python -m app.scripts.audit_interface_copy` for an offline static candidate inventory, or add `--strict` to fail on remaining candidates. The audit reports raw authored candidates, missing static lookup entries and dynamic templates without reading member records. It is deliberately not an exhaustive pass/fail certification: arbitrary helpers, metadata dictionaries and backend feedback require the manual groups above.
- Before checking off the plan, perform a complete source/template/state audit and browser review at narrow mobile widths and desktop widths, including RTL languages, long labels, charcoal dark mode, language changes with sheets/composers open, Escape/focus restoration and preference reloads.

Tests and audit tooling were added in this pass; execution, exhaustive visual verification and independent linguistic review remain pending.

## Private block continuation

`interface_catalog_block` supplies a bounded, static phrase catalog for the private block action, confirmation dialog, Profile › Blocked members disclosure and rows, all block/unblock validation feedback, and the complete block/unblock success messages. It covers all 36 offered non-English locales plus legacy Hausa (`ha`), uses explicit authored phrase rows, validates the exact 34-key source set, locale set and named `{name}`, `{date}` and `{count}` slots, and is registered in `COMPLETE_KEYS`. The merge uses `setdefault`, so established shared labels such as Cancel remain authoritative. English remains the source locale. No live service, generated pseudo-copy, aliases in place of safety paragraphs, schema changes, or member-content lookups are used.

The confirmation question translates `Block {name}?` with the original member name as the untouched substitution, or the fixed no-name fallback. Block controls localize display labels and accessibility text while preserving IDs and original member names. The blocked-row name, handle, avatar data and stored date are not translated; only the authored date prefix and photo-alt label are localized. A separate asynchronous localized blocked-count label reads the hydrated Auth language and formats the correct zero/one/many source. Error and success banners translate their unchanged source feedback at the render call sites. The two success toasts resolve the current language after the successful database operation and translate the full unchanged source constant; state values, notification rows, selections, refresh events, queries and transaction behavior remain unchanged. Unblocking does not restore deleted data. The dialog retains its centered scrollable surface and reactive language/direction attributes; Profile's private disclosure remains collapsed by default and long copy wraps.

Standalone checks are in `app.test_private_block_translation` for exact source/locale coverage, static phrase rows, slot multiplicity, privacy meaning, unmodified dynamic values, component construction, feedback wiring and existing block SQL/source contracts. The preceding account-password, profile-security and Settings-notification checks passed 21 tests; this is the prior run, not a result for the new block suite. The supplied subsequent standalone block-suite run passed all 5 checks with zero failures and zero errors after test-only repairs for the French privacy fixture and quote-insensitive UI literal assertion. Browser/RTL/dark-mode visual review remains pending. The block catalog is a bounded safety-copy continuation, not independent native linguistic review or total app translation coverage; both global translation plan items remain unchecked.

## Guest intro and verification explanations continuation

`interface_catalog_guest_intro_verification` supplies exactly 14 whole-source keys for all 36 offered non-English locales plus legacy Hausa (`ha`): the three authored guest-mode cards, registration/profile heading and introduction, local member-preview label and truthful no-verification/no-save notice, and the three tap-first/onboarding and email-confirmation security explanations. Rows are explicit static authored strings, strictly zipped to the exact source tuple, and checked for exact locale/key coverage and slot parity. English remains the original source; no aliases, live translation, generated locale fallbacks or member-content lookups are used. The integration uses `setdefault` and adds these sources to `COMPLETE_KEYS`, preserving already-established catalog values.

The fixed `MODE_CARDS` title/blurb lookups are confined to those authored constants. The registration/profile badge, headline, paragraph, local preview button/notice and the three fixed verification paragraphs now resolve through the selected interface catalog. The Go and Help brand and user-entered names, emails and drafts remain untouched. Existing language/direction propagation, registration and resend forms, token consumption, one-hour and single-use link behavior, non-enumerating address responses, hashed-digest storage, local-only preview behavior and all verification security flows are unchanged. No service/API or layout restructuring is included.

The focused `app.test_guest_intro_verification_translation` suite contains eight checks for exact keys/locales and `COMPLETE_KEYS`, literal static rows and slot integrity, `setdefault` preservation, the unchanged three-card sources and AST-based reactive lookups, local-preview honesty, verification copy wiring and flow contracts, confirmation-security meaning, and unchanged user-email handling. A supplied prior run of `app.test_shared_report_translation` reported 8 tests passed; the preceding private-block suite reported 5 tests passed. Those are historical results for their respective groups, not execution results for this new suite. Independent linguistic review and mobile/desktop, RTL and charcoal-mode browser verification remain pending. This bounded addition does not complete either global translation checklist item.

## Shared report continuation

`interface_catalog_report` supplies exactly 42 static whole-phrase sources across all 36 offered non-English locales plus legacy Hausa (`ha`): all fixed shared report controls, descriptions, placeholders and accessibility text, nine safety category labels, seven grammatical whole titles (including the generic content title), eight validation errors and both success messages. Exact locale/source sets, nonempty entries and named-slot multiplicities are validated; real per-locale key presence, not inequality with English, defines coverage because natural loanwords may coincide. The group is included in `COMPLETE_KEYS` and merged with `setdefault`, preserving established shared phrases. English remains the source locale; no live provider or generated English filler is used.

The shared report button accepts original source labels or already-translated reactive Forum labels without changing target IDs, types or hints. Category display labels are localized separately from all nine canonical values. A new asynchronous `localized_dialog_title` reads the current Auth language and translates a whole title; the original `dialog_title`, target label, error and success state contracts remain intact. Only fixed UI and feedback display are looked up. Member-authored target hints remain raw quoted text, and report details and server-resolved excerpts are untouched. The success toast reads the current language inside a safe state context after commit; its English source is unchanged. SQL, recipient restrictions, self-report and duplicate checks, validation order and 20–2000 bounds are unchanged. No report-history, completed-job report, global banner, route or schema change is included.

The existing single centered scrollable sheet carries reactive language/direction and wraps controls for narrow/RTL layouts, retaining the white/apricot-orange and charcoal design. Standalone offline tests are supplied in `app.test_shared_report_translation`: exact catalogs and literal static rows, named slots, canonical categories/title mapping, representative privacy and numeric constraints, reactive title switching, source-preserving UI wiring and validation/security/excerpt contracts. Tests do not submit reports or write remote data. Run `python -m unittest app.test_shared_report_translation app.test_private_block_translation`. The new report tests have not been executed in this editing pass. Independent linguistic review, mobile/RTL/dark browser verification and the global coverage audit remain pending; neither global plan item is checked off.

## Auth legal and account-feedback continuation

The auth legal catalog contains exactly seven fixed sources across all 36 offered non-English locales plus legacy Hausa (`ha`): four legal section headings and all three complete policy paragraphs (community terms, privacy/data use, and cookies/local storage). The earlier focused suite's five checks examined only the eight locales that happened to be present at that time; they did not establish coverage for all 36 offered languages. This continuation adds the missing 29 locales in five static phrase-data modules and strengthens tests to enforce the exact offered-plus-legacy locale set, all seven manifest keys, literal authored rows, preserved legacy translations, Unicode age digits, and representative full-policy meaning. The strengthened checks are pending execution; this edit does not claim that they pass or that translations have received independent native-speaker review. Coverage remains limited to these seven legal sources and does not complete other policy screens, all guest/auth copy, or the broader app-wide translation audit.

`interface_catalog_auth_feedback` adds exactly 22 static full-source messages across all 36 offered non-English locales and legacy Hausa: birth-date format/calendar feedback, the two name-length templates, phone validation, confirmation-delivery failures, local-preview messages, session restoration, unconfirmed-account gating, participation-mode feedback and the complete Back to map label. Locale/key sets and named `{limit}` / `{name}` placeholders are checked exactly; entries are merged with `setdefault` and included in `COMPLETE_KEYS`. The three previously covered temporary-access/reset-link messages remain provided by their existing catalogs. English remains the source locale; no runtime translation provider, aliases, generated fallback text or member-content lookup is introduced.

Auth error/success source fields and registration validation remain unchanged. The two name-length errors are translated only on an exact match to the existing 80-character source, the local preview name is substituted as original user data into a translated full-sentence template, and generic password-reset toast wording remains identical for every account/throttle/provider outcome. Preview and participation toasts resolve the current language without changing account eligibility, local-only preview restrictions, verification rules, database writes, token handling or throttles. The verification return control now looks up the complete “Back to map” phrase rather than concatenating independently translated labels. Tests are supplied in `app.test_auth_account_feedback_translation`; they do not send email or perform account/database operations and have not been run in this editing pass.

Previously recorded focused checks for guest-intro, shared-report and private-block groups total 21 passing tests; those historical results do not verify this legal-catalog continuation. The latest recorded combined account-feedback run reported 27 checks with 30 failures and 2 errors; it was not a passing run. Guest/auth provider/session cases beyond the enumerated sources, wider policy surfaces, global string coverage, independent linguistic review and translated modal/RTL browser sign-off remain pending. The last reported screenshots verified only the guest map and English verification view, not translated modal or RTL rendering. Both global translation plan items remain unchecked.

## UI remainder continuation — bounded, incomplete wave

Five new static data groups (`remaining_ui_entry`, `remaining_ui_discovery`, `remaining_ui_ledger`, `remaining_ui_counts`, `remaining_ui_stars`) enumerate exactly 51 unique sources across the 36 non-English base locales (1,836 source/locale entries). They cover session/map-opening and membership-result chrome, main-navigation and activity accessibility text, Give/Get explanatory paragraphs, helper-list zero/one/many headings and empty states, original-name/title/date frames, review count/rating frames, and the profile activity ledger, stat labels and journal empty states. Existing native variants are preserved with `setdefault`; all 51 sources are added to `COMPLETE_KEYS`. Russian/Urdu settings catalogs and the 39 settings choices are unchanged.

Reactive lookups and literal named-slot substitutions are wired into those existing surfaces. Additional existing catalogs are reused for profile-photo text, selected result empty states, canonical categories, duration-unit labels, posting status, selected saved-item actions and common controls. Original member names, titles, free-text skills, cities, descriptions, review text and dates remain data. No state handlers, account actions, SQL, service calls, routes or styling classes were changed. Whole count headings retain their grammar rather than attaching translated nouns to English suffixes.

`app.test_remaining_visible_translation` supplies seven focused checks: exact bounded manifests/locales, literal offline rows and slot counters, prior French/Arabic/German variants, actual component construction, AST source/frame wiring, bounded audit reduction and compiled Node lookup/template execution in French/Arabic/English with braces and non-Latin member data intact. Tests have not been executed in this editing pass. The supplied before-inventory is 409 candidates (363 raw, 44 template, 2 catalog gaps); the new audit test computes and prints the after-inventory when run. No after-count, passing result, linguistic review or global certification is claimed here.

This does **not** finish the requested entire UI-remainder wave. Static copy remains in Admin, advanced-filter helper arguments, people-search guidance/forms, discovery job/direct-request/detail surfaces, header/map controls, Help Hub/help-post surfaces, paywall chrome, profile metrics and other profile sections, saved-item forms and accessibility text, and other listed screens. Existing lookup wrappers with uncatalogued sources are not counted as translated coverage. Backend feedback, embedded map copy and wider policy bodies also remain pending within the same first unchecked translation item. Neither global checklist item is completed; remaining candidates are not waived or excluded wholesale.


## Admin / people-search / membership / saved-items display-wiring checkpoint

The supplied inventory for `admin_panel.py`, `find_people_panel.py`, `paywall.py` and `saved_items.py` was 111 static candidates before this edit. This code pass changes display rendering only: fixed labels and helper-supplied copy now route through the existing `ui` / template lookups, while dynamic member names, headlines, locations, report excerpts, notes, titles, notice text and dates remain original values or literal template substitutions. Existing callbacks, canonical plan IDs, prices, account actions and database/provider behavior are unchanged. `request_heading` remains the shared source for the saved-section count headings. A focused component/audit/Node test module is supplied as `app.test_remaining_screen_cluster_translation`; it has not been executed, so no after-audit count or passing result is claimed.

No new per-locale catalog rows were added in this checkpoint. Existing translations are reused where the exact source already exists in an offline catalog; any newly wrapped source absent from a locale catalog still falls back to its English source. Thus this is display wiring, **not** completion of the 111-candidate catalog task or proof of 36-locale coverage. Full phrase catalogs for all missing fixed copy and controlled metadata, the supplemental helper/metadata inventory, dynamic-feedback review, and native-speaker/mobile/RTL browser review remain outstanding. User-authored content and feedback with unknown dynamic payloads were deliberately not translated. The global translation item remains unchecked.

## Search-filter localization continuation

The bounded search-filter pass adds static offline catalog entries for the complete canonical task-category filter taxonomy (including Events), the filter reward labels, the ten existing language-filter display names, last-online option labels, and parameterized active-filter-summary templates. The entries cover all 36 offered non-English locales; legacy Hausa is intentionally not introduced as a language choice. The merge uses `setdefault`, and the new keys are included in the selected-key manifest without changing existing catalog merge loops. Category/reward/language values remain canonical metadata; member-entered place and nationality values are carried as untouched template substitutions.

Filter components now use reactive catalog lookups for the canonical category/reward options, the ten existing language-filter labels, last-online choices, common location/filter labels and active-summary templates. Lookup wrappers are wired for the other fixed filter-control and accessibility phrases as well, but those long-form phrases are not yet all represented in this catalog; they must not be treated as completed 36-locale coverage. The old `active_filter_summary` remains available and unchanged; its localized sibling uses separate typed items so entered place/nationality text and numeric rating ranges are never sent to the catalog. Filter values, option codes, existing events, saved-search behavior, SQL and premium gates are unchanged. The wider discovery/profile feedback audit remains pending; location status/error values are deliberately not translated here because their dynamic cases have not been catalogued.

## Admin empty-state and map-loading continuation

`interface_catalog_admin_ui` adds four fixed admin report headings and guidance phrases for all 36 offered non-English locales, with exact locale/source and row-length checks. `interface_catalog_map_status` adds the visible map-loading status and its accessibility label for the same offered locales. The Admin panel and map-loading component now look up those fixed sources reactively through the existing selected-language catalog. No report details, member-authored text, stored source feedback, admin actions, map behavior, persistence or service calls were changed. `app.test_admin_map_translation` supplies focused static catalog, reactive lookup and component-construction checks.

This is a bounded continuation only. Most Admin copy, report metadata, dynamic feedback, helper arguments, map controls, and the other outstanding feature groups remain untranslated or unaudited; no global coverage or independent native-speaker review is claimed. The truthful incomplete-translation notice remains necessary, and the approved translation plan item remains unchecked.

The prior app baseline was reported as 32 passing checks; that historical result is not a test run of this continuation. French, Arabic and English mobile-browser language switching without horizontal overflow, and rendering of the English verification screenshot, were recorded as previously verified; those observations do not verify the newly localized filter drawer or its RTL layouts. `app.test_search_filters_translation` supplies exact locale/source, canonical-option, template-slot, member-value-preservation, component-construction and SQL-contract checks, but it has not been executed in this editing pass. Independent linguistic review and filter-specific mobile/desktop/RTL/dark-mode browser verification remain pending. Both global translation plan items remain unchecked.

## UI remainder continuation — bounded, incomplete wave

Five new static data groups (`remaining_ui_entry`, `remaining_ui_discovery`, `remaining_ui_ledger`, `remaining_ui_counts`, `remaining_ui_stars`) enumerate exactly 51 unique sources across the 36 non-English base locales (1,836 source/locale entries). They cover session/map-opening and membership-result chrome, main-navigation and activity accessibility text, Give/Get explanatory paragraphs, helper-list zero/one/many headings and empty states, original-name/title/date frames, review count/rating frames, and the profile activity ledger, stat labels and journal empty states. Existing native variants are preserved with `setdefault`; all 51 sources are added to `COMPLETE_KEYS`. Russian/Urdu settings catalogs and the 39 settings choices are unchanged.

Reactive lookups and literal named-slot substitutions are wired into those existing surfaces. Additional existing catalogs are reused for profile-photo text, selected result empty states, canonical categories, duration-unit labels, posting status, selected saved-item actions and common controls. Original member names, titles, free-text skills, cities, descriptions, review text and dates remain data. No state handlers, account actions, SQL, service calls, routes or styling classes were changed. Whole count headings retain their grammar rather than attaching translated nouns to English suffixes.

`app.test_remaining_visible_translation` supplies seven focused checks: exact bounded manifests/locales, literal offline rows and slot counters, prior French/Arabic/German variants, actual component construction, AST source/frame wiring, bounded audit reduction and compiled Node lookup/template execution in French/Arabic/English with braces and non-Latin member data intact. Tests have not been executed in this editing pass. The supplied before-inventory is 409 candidates (363 raw, 44 template, 2 catalog gaps); the new audit test computes and prints the after-inventory when run. No after-count, passing result, linguistic review or global certification is claimed here.

This does **not** finish the requested entire UI-remainder wave. Static copy remains in Admin, advanced-filter helper arguments, people-search guidance/forms, discovery job/direct-request/detail surfaces, header/map controls, Help Hub/help-post surfaces, paywall chrome, profile metrics and other profile sections, saved-item forms and accessibility text, and other listed screens. Existing lookup wrappers with uncatalogued sources are not counted as translated coverage. Backend feedback, embedded map copy and wider policy bodies also remain pending within the same first unchecked translation item. Neither global checklist item is completed; remaining candidates are not waived or excluded wholesale.
