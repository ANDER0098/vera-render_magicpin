# Message validation cases

These examples describe cases worth testing. Check current behavior against the [validator](../vera/grounding/validator.py) and [tests](../tests/) before treating a case as a confirmed defect.

## Promotional prices in appointment messages

```
body = "Rahul, Dr. Meera has open slots tomorrow for Dental Cleaning @ ₹299. Shall I book your appointment?"
```

Check: Broaden `_PRICE_PROMO` to treat any priced service (`@\s?(?:Rs\.?|₹)\s?\d+`) as promotional when `permitted_intent(customer) != "promotional"`, unless the message is an explicit invoice or receipt acknowledgment.

## Single-word internal labels

```
trigger = {"payload": {"account_tier": "platinum", "customer_status": "dormant", "user_tag": "vip"}}
body = "Dr. Meera, your dormant clients in the platinum tier are not booking."
```

Check: Maintain a curated blocklist of common single-token backend status enums (`dormant`, `churned`, `lapsed`, `unsub`, `retained`, `platinum`, `vip`) or check single tokens against a natural English dictionary before allowing them in copy.

## Hindi detection in English text

```
body = "Your payment for daylight hours is ready. Would you like to confirm the booking?"
```

Check: Remove English words like `"ready"` from the marker list and enforce regex word boundaries: `re.search(rf"\b{re.escape(marker)}\b", body.lower())`.

## Hyphenated status labels

```
body = "your kids-yoga-summer-camp goal was taking shape"
```

Check: Replace `replace('_', '-')` with `humanize_payload_value(focus.key, str(focus.value))` or `replace('_', ' ')`.

## Citations for trends

```
body = "Dr. Meera, clear aligner searches are up 62% YoY in Delhi. Want to push an offer?"
```

Check: Update `_demand_claim_present` to check `any(f.kind in ("digest", "trend", "peer_stat") and f.citation for f in facts)`.

## Numbers from unrelated metrics

```
body = "Suresh, you had 12,400 views, 88 calls, 45 directions, and 9 leads with a 2.1% CTR this month."
```

Check: Count total distinct performance metrics in a single sentence. If `count >= 3` performance numbers appear without comparison or recommendation, flag as `fact_dump`.

## Raw trigger fields

```
body = "Dr. Sameer, the primary cancellation reason recorded is high price."
```

Check: Add dictionary keys into `_iter_payload_strings` or sanitize payload keys against internal terminology.

## Near-duplicate wording

```
near_dupe = "Dr. Meera, JIDA's Oct issue arrived. One item applicable to your high-risk adult cohort..."
```

Check: Supplement word 8-grams with 5-grams and character-level normalized 30-gram jaccard similarity checks against the case studies.

## Subscription and performance claims

```
body = "Your magicpin subscription lapsed and the effect is showing on your Google phone calls (down 15%)."
```

Check: Strictly isolate platform subscription notifications from external Google search/call analytics.

## Abbreviations in sentences

```
body = "Dr. Meera, cleaning is Rs. 299. Want to book?"
```

Check: Use negative lookbehinds: `r"(?<!\b(?:Dr|Mr|Ms|Rs|vs))\.(?=\s+[A-Z0-9])"`.

## Positive trends and negative claims

```
body = "Views are down and listing traction is falling — let's boost your profile."
```

Check: Ensure diagnosis rules require concordance across primary funnel metrics before asserting traffic decay.

## Ordering when sets contain several values

```
for item in feature_set: ...
```

Check: Always wrap set iteration in `sorted(feature_set)`.

## Promotions with consent

```
body = "Hi Priya, just checking if you need an appointment this month."
```

Check: When `permitted_intent(customer) == "promotional"` and active offers exist, prioritize a named service + price offer over a generic non-priced greeting.

## Studies in a digest

```
body = "Dr. Meera, in a multi-center study of 2,100 patients, caries recurrence dropped significantly."
```

Check: Normalize numeral representations before comparing `trial_n` and `summary_stat`.

## Urgency limits

```
body = "URGENT: Your Google calls dropped 40% — immediate action needed today or customers will go elsewhere."
```

Check: Replace panic words (`immediately`, `crisis`, `drastic`) with operational urgency (`this week`, `before weekend rush`).

## Slot confirmations

```
body = "Dr. Meera, research summary ready. Reply 1 for WhatsApp, 2 for Email, 3 to cancel."
```

Check: Restrict `multi_choice_slot` strictly to scheduling appointments with distinct calendar slots; use binary confirmation for all deliverable reviews.

## Unsupported superlatives

```
body = "Mylari South Indian Cafe offers the most authentic filter coffee in Indiranagar. Want the lunch deal?"
```

Check: Add a qualitative superlative dictionary to `validator.py` under soft checks.

## Requests in long sentences

```
body = "Should we launch the Keratin Treatment @ ₹2,499 offer on your Google listing since weekend bookings are filling up fast."
```

Check: Require the CTA ask token or question mark to appear in the terminal 6 words of the body.

## Internal terms in Hinglish

```
body = "Aapka click_through_rate 2.1% hai jo metro average se kam hai."
```

Check: Map `click_through_rate` -> `"click rate"` and `retention_rate` -> `"repeat customer rate"` across all languages.

## Percentages without a comparison

```
body = "Dr. Meera, your 6-month retention rate is 38%. Shall we run a recall campaign?"
```

Check: Always bundle merchant metrics with their peer benchmark counterpart in derived facts so frames present comparative context.
