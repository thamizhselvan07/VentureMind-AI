# Current candidate status (2026-12-05)

Registry v4 contains five source records and six English/Tamil prompts across three paired families (MSME, TRAI and Shopify). All remain unfrozen and prohibited from training, including answers, translations and paraphrases. The new Shopify family uses historical company-reported results, with independent verification pending; these results do not establish local startup demand.

The 2026-12-05 02:15 overlap report records registry and all three packet hashes: 41 lexical probes across 1,000 recovered export rows returned zero hits. This does not clear semantic, translation, source-family or pretraining overlap. Human/native Tamil, source snapshot and reuse reviews remain pending. Earlier reports retain their narrower scopes. The notes below are historical, not current counts.

# Independent final-evaluation source candidates

This directory is evaluation-only. Do not put these packets, source-derived questions, answers, translations or paraphrases into training or development improvements. The registry is a reservation record, not a completed independent final test.

Version: final-source-candidates-v1. Three records were checked against opened official sources on 2026-12-04 (Asia/Calcutta):
- MoSPI's ASUSE release via PIB: sample-survey enterprise statistics.
- RBI Annual Report Chapter IX: payment-system statistics.
- TRAI yearly performance indicators: operator-reported subscription data.

The source URLs, publication dates, reference periods, locators, selected factual values and scope limitations are in sources.json. Values are selective factual transcriptions with original limitation notes, not copies of complete reports. No final questions, answers or Tamil translations have been authored. Three publishers do not establish sufficient source diversity; these are all national institutional sources.

## Verification and rounding

The three source IDs and publishers are distinct. All records prohibit training use and leave human, overlap and reuse review pending.

Independent Decimal checks of the displayed values:
- ASUSE: (7.34 / 6.50 - 1) × 100 = 12.9230769%, while the release reports 12.84%. These displayed rounded inputs should not be treated as exact inputs underlying the official rate.
- RBI UPI volume: (2,416,169 / 1,858,660 - 1) × 100 = 29.9952116%, consistent with the reported rounded 30%.
- TRAI: 407.69 + 561.42 - 969.10 = 0.01 million. Preserve the displayed totals rather than silently replacing them.

These are source-integrity checks, not model predictions, test answers or accuracy measurements.

## Before freezing final packets

1. Obtain and inspect the full training export. Check exact text, source identifiers, claims, related scenarios, translations and paraphrases for overlap; record the checked dataset hash. Public sources may also have appeared in base pretraining, so do not claim pretraining novelty.
2. Expand to independently sourced local and business-specific evidence with distinct methods. A Tamil Nadu handbook discovery link could not be opened during this cycle and was not included as verified evidence.
3. Verify reuse terms and preserve approved source snapshots with byte hashes. Public availability alone does not establish redistribution permission. Current raw_source_bytes_sha256 fields are null; the registry hash below identifies this authored record only.
4. Use independent authors/reviewers for task construction and natural Tamil. Keep paired languages and related scenarios in one split. Record source/family IDs, ambiguities and permissible numeric tolerances.
5. Freeze packet, prompt and key hashes, pre-register metrics and promotion rules, then evaluate the exact base, prompted base and tuned checkpoint with matched settings. If final errors influence further training, retire that final set and create a fresh one.

Canonical sources.json hash (UTF-8 JSON, sorted keys, compact separators, ensure_ascii=False):
a5b47017c29b007eaf6e2542b51b91e926e3984681976cd38bac1fce26aacf91

No model results, human-review coverage, reuse clearance or leakage clearance are claimed here.
