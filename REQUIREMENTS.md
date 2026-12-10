# Chef Dency — approved V1 requirements

Status: design and requirements approved; implementation and verification are separate milestones.

## Locked product
- One repository for Android APK and installable web PWA; Royal Emerald light/dark UI; approved Classic Chef Option 1 artwork.
- Gujarati and English, Roman Gujarati input in TIRTH; three default servings; vegetarian.
- 34 approved dishes only for automatic menu planning, using a separate allowlist.
- Daily morning lunch/dinner plan, 08:00 lunch notification, configurable dinner reminder, seasonal selection, weekly balancing, Sunday special, change full menu or single dish, adjust servings, ingredients and instructions, photos and video links, weekly grocery totals, availability checklist, history, WhatsApp menu share, Android widget.
- Existing draft knowledge base: 1,062 recipes and 12,755 Q&A; target 5,000+ vegetarian recipe records and 50,000+ Q&A with bilingual quality checks, duplicate checks and transparent review status. Do not count fabricated or duplicate material as reviewed knowledge.

## Phase 3 decisions
- Optional local PIN lock, no public hardcoded PIN or credential. Permanent device association after secure enrollment; no expiring user-entered pairing code. Use high-entropy device credentials and authenticated server authorization; a short PIN alone is insufficient. Encrypted private history/chat, automatic backup, unauthorized access protection. No remote unlink UI or delete-all UI requested. No private user data in GitHub.
- TIRTH retrieval-based offline engine: Roman Gujarati, typo handling, conversational context, local preference learning, one chat with rename/delete, follow-up suggestions, clear unknown-answer message and related questions. No multi-chat, previous-conversation search, share/copy controls, regeneration, offline voice mode or mandatory generative model.
- Pantry and ingredient-based suggestions; no automatic deductions. Substitutions, cooking troubleshooting, difficulty/time, spice level, dry/gravy choices, measurement converter, cooked marking and weekly/monthly statistics. No manual knowledge-library recipes.
- Two-way automatic sync including queued offline changes, chat, settings/theme, grocery/pantry, cooking history. PWA install; GitHub APK update notices; no export/import UI or manual sync button.
- Low-RAM performance, fast offline search, database integrity and bilingual/duplicate validation. Photos not restricted to lazy loading; use optimized images. Zero-cost architecture remains a strict user requirement; no billing escalation. Offline core features remain required; no paid fallback.
- No mandatory paid API, ads, login or model downloads. Voice feature availability must be reconciled with no offline voice requirement; do not promise unsupported voice.

## Acceptance gates
- Verify exactly 34 menu-eligible recipes and test all plan changes against allowlist.
- Verify knowledge counts and distinguish generated variants from reviewed recipes; test Gujarati/English/Roman Gujarati search and unknown handling.
- Test authorization, PIN handling, encrypted storage/backups, two-device synchronization and offline conflict handling. Never commit secrets or private data.
- Build PWA and Android via GitHub; verify install, offline launch, notifications, widget and update checks on supported devices. Report actual test results, not assumed completion.
