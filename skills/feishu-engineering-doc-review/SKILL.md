---
name: feishu-engineering-doc-review
description: "Review or edit engineering documents in Feishu/Lark through an available connector or signed-in browser. Trigger when the user names Feishu/Lark, provides a Feishu URL, or asks to modify the current Feishu page; do not trigger for local documents or generic engineering writing."
---

# Feishu Engineering Document Review

When a live edit is explicitly authorized, treat editing and verification as one transaction. A review-only request must remain read-only. Do not report completion after merely changing text.

For technical writing, test reports, comparison documents, tables, figures, or readability restructuring, read [references/document-quality.md](references/document-quality.md) completely before planning changes. Use it together with this workflow; do not replace the access, authorization, collaboration, or persistence checks below.

## Access the document

1. Honor an explicit user choice of in-app browser, Chrome, or Edge. Do not substitute a connector for an explicitly chosen browser.
2. When the user did not choose a browser, query available tools for a Feishu/Lark connector before using browser control.
3. Use the connector when it supports the requested operation. Otherwise, use the signed-in browser and follow the browser-control skill.
4. Treat an ambient browser URL as context, not proof that the user explicitly selected a browser.
5. Never claim to have read hidden comments, history, or content that the selected tool could not access.

## Establish the source of truth

1. Read the complete current document and all accessible comments before editing.
2. Identify the target document title/URL and the requested scope: review only, draft text only, modify a section, or update the live document.
3. Require explicit wording such as "修改", "执行", "写入", or an equivalent confirmation before changing a live document. Review-only and draft-only requests must not write to Feishu.
4. Capture the current plain text and a structural inventory before a live change. Include headings, links, tables, images, attachments, embeds, formulas, tasks/check states, mentions, and accessible comment anchors.
5. Record the available revision, last-modified value, or equivalent collaboration signal. Recheck it immediately before writing; if it changed, stop, reread, and merge instead of overwriting another person's work. If the tool exposes no stable collaboration signal, reread the complete target region immediately before writing and compare it with the captured source; stop and merge on any difference.
6. Give the user's latest explicit correction priority over older document text, but preserve an audit note when an old locked/final decision is superseded.
7. Preserve user-authored content by default. Do not delete content or create a new document unless the user explicitly requests it.

## Define the document job

1. Write one internal acceptance sentence before drafting: `读完后，读者能够……` Use it to exclude content that does not help the reader complete that task.
2. Identify the document's primary responsibility: navigation entry, current manual, tutorial, task guide, reference, explanation, experiment report, or historical archive. Do not make one section perform several incompatible responsibilities.
3. Identify the reader's first decision. Put the current conclusion, applicable conditions, and decision-relevant comparison before method detail and history.
4. Keep one authoritative current conclusion, baseline, parameter set, and next action. Historical tests may support the current conclusion but must not silently redefine it.
5. When the user requests higher information density, reduce repetition and navigation cost rather than deleting conditions, uncertainty, or contrary evidence.

## Model the document correctly

Use this hierarchy unless the document establishes a different one:

`project -> research direction/workstream -> subsystem -> task -> evidence/result`

Classify work status as one of:

- Current fact or baseline
- In progress
- Completed work
- Next action
- Blocker or pending decision
- Risk
- Delayed or cancelled
- Superseded or obsolete
- Missing information
- Assumption that still requires validation

Also classify decision-relevant claims as current fact, historical fact, direct observation, inference, unknown, or superseded conclusion. Keep the evidence link, measurement condition, and applicability boundary with the claim.

Do not place incomplete work, risks, or validation gaps under "Completed". Do not promote a subsystem to the same level as its parent project. Keep architecture descriptions separate from executable next actions. Do not convert correlation into causation or a setpoint into a measured value. Record why and when a final or locked conclusion was superseded and point to the new conclusion.

## Resolve ambiguity before editing

1. Flag ambiguous status words such as "sent", "finished", "confirmed", "available", or "validated".
2. Ask one precise question when the fact cannot be recovered from the document or recent user messages.
3. Once the user clarifies a fact, update every affected occurrence in the document, not only the visible sentence.
4. Trace decision-relevant facts to user statements, document evidence, files, logs, or first-party sources. Mark uncited or inaccessible items as pending verification.
5. Mark inference and unknown information explicitly. Never convert an assumption into a fact for smoother prose.
6. If two sources disagree, expose the conflict and its scope. Do not silently select the value that best supports the preferred conclusion.

## Apply changes

1. Prefer focused edits that preserve unaffected formatting, links, headings, comments, and rich blocks.
2. Do not use whole-document replacement when the document contains rich structures or collaboration state that cannot be round-tripped, including tables, images, attachments, embeds, formulas, task states, mentions, or comment anchors.
3. If targeted editing is impractical and whole-document replacement is the only available method, describe the unsupported content and data-loss risk and obtain explicit user approval before replacing anything. Retain both a text snapshot and the structural inventory.
4. Keep section labels such as "Completed", "Research platforms", "Next", and "Blockers" at a consistent visual level. Do not render them as ordinary bullets under another status.
5. Split independently trackable deliverables instead of combining unrelated work in one bullet.
6. Use concise engineering language. State the object, action, current state, and evidence without filler.
7. Prefer native headings, lists, tables, links, and images that survive Feishu editing and export. Do not simulate structure with spaces, repeated bold text, or layout tables.
8. Before deleting, merging away, or replacing user-authored sections, tables, images, or attachments, identify the exact targets and obtain explicit approval unless the user already authorized those exact removals.
9. When a table or figure carries the conclusion, keep its comparison direction, units, conditions, source, and missing-data state visible next to it. Do not make readers infer whether higher or lower is better.

## Run three verification passes

Run Pass 1 and Pass 2 for every review or edit. In Pass 3, always inspect readability; run save and persistence checks only when an authorized live write actually occurred.

### Pass 1: Facts and completeness

- Confirm that user corrections, dates, quantities, versions, links, current progress, and their evidence are present.
- Compare the pre-edit and post-edit text and structural inventories for lost, duplicated, or transformed content.
- Search the full document for obsolete or ambiguous versions of every corrected fact.
- Preserve a supersession note instead of silently erasing an older final or locked decision.
- Confirm that each decision-relevant claim is distinguishable as observed fact, inference, unknown, or superseded conclusion, with its evidence and boundary.
- Confirm that values shown in prose, tables, and figures use the same source version and measurement condition.

### Pass 2: Logic and status

- Check project/subsystem/task hierarchy.
- Check that current facts, in-progress work, completed work, next actions, blockers, risks, delayed/cancelled items, superseded/obsolete conclusions, missing information, and unvalidated assumptions are not mixed.
- Check for contradictions, duplicate tasks, unsupported conclusions, and missing follow-up actions.
- Check that the document has one current conclusion, one current baseline, and one current next-action set.
- Check that the reading order supports the reader's first decision before presenting history or implementation detail.
- Check that comparisons hold controlled conditions constant and do not claim causation from correlation alone.

### Pass 3: Readability and operation

- Inspect the rendered document, not only copied plain text.
- Check heading levels, bullet nesting, table width, image legibility, captions, line wrapping, links, and scanning order at normal viewing size.
- Check that tables have explicit units and comparison direction, figures do not rely on color alone, and missing or incomparable data is not rendered as zero or pass.
- Check that the current conclusion and applicable conditions are visible before long history, raw data, or method detail.
- For an authorized live write, confirm that the document reports a successful cloud save.
- For an authorized live write, reload or reopen the document after saving, recapture both the persisted plain text and structural inventory, and compare them with the intended result. Do not treat the save indicator alone as proof of persistence.

If any applicable pass fails, do not report completion. Restore or repair the document and rerun all applicable passes from Pass 1. If the failure cannot be repaired, state that the task is incomplete and report the exact unresolved loss, conflict, or persistence gap.

Before starting multi-agent review for a high-impact decision, ask whether the user wants the additional research unless they already requested it. When approved or explicitly requested, give the reviewer the applicable project rules, source document, accessible comments, pre-edit snapshot, post-edit snapshot, structural inventories, and requested scope without leaking the intended conclusion. Resolve evidence-backed findings; surface conflicting or unresolvable findings to the user instead of hiding them.

## Report the result

Report only:

- What changed
- What was verified
- Any remaining unknown or inaccessible content

Do not say "reviewed" until all applicable review passes succeed. Do not say "updated" or "saved" unless an authorized live write occurred and its save and persistence checks succeeded.
