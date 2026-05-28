# Bug Report

## Title
Auto-resolve fires for low-confidence tickets; high-confidence tickets are unnecessarily routed to humans

## Status
Open

## Severity
High — customers receive inappropriate canned responses for issues the bot does not actually understand; simultaneously, human agents are burdened with tickets the bot should have handled on its own.

## Observed Behavior

1. A ticket arrives that the classifier marks as `auto_resolvable: true` with a high confidence score (e.g. 0.92). The bot routes it to a human agent instead of sending the pre-approved resolution.
2. A ticket arrives that the classifier marks as `auto_resolvable: true` with a low confidence score (e.g. 0.55). The bot sends the canned resolution directly to the customer, bypassing human review entirely.

In both cases no exception is raised, the audit log records a valid outcome, and the pipeline exits cleanly — making the bug invisible without inspecting the routing decisions themselves.

## Expected Behavior

Tickets should be auto-resolved **only** when the classifier's confidence is **at or above** `AUTO_RESOLVE_CONFIDENCE_THRESHOLD` (default `0.85`). Below that threshold the bot should always hand off to a human agent.

## Location

**File:** `triage_bot/resolver.py`
**Function:** `decide()`
**Line:** confidence guard inside the `can_auto_resolve` compound expression

## Root Cause

The confidence threshold comparison operator is inverted:

```python
# Buggy — resolves when the bot is uncertain
and classification.confidence <= AUTO_RESOLVE_CONFIDENCE_THRESHOLD

# Correct — resolves only when the bot is confident
and classification.confidence >= AUTO_RESOLVE_CONFIDENCE_THRESHOLD
```

A `<=` was written where `>=` is required. Because the rest of the guard (`auto_resolvable`, `priority != P1`, `resolution_suggestion is not None`) is correct, the bug is not caught by a quick code scan of any single condition in isolation.

## Why It Is Hard to Spot

- The variable name `AUTO_RESOLVE_CONFIDENCE_THRESHOLD` reads naturally as "you must reach the threshold", which implies `>=`. The `<=` looks plausible at a glance.
- No exception is raised at runtime; every code path completes successfully.
- The audit log records `confidence` and `outcome` faithfully, but nothing in the log directly flags the inversion — you have to cross-reference confidence values with outcomes manually to notice the pattern.
- The classifier and router modules are entirely correct, so inspecting them first wastes time before the real culprit in `resolver.py` is reached.

## Impact

| Scenario | Confidence | Expected outcome | Actual outcome |
|---|---|---|---|
| Common password-reset request | 0.92 | Auto-resolved | Routed to human |
| Ambiguous billing query | 0.55 | Routed to human | Auto-resolved (canned reply sent) |
| Any P1 ticket | any | Routed to human | Routed to human (P1 guard fires first — partially masks the bug for critical tickets) |

## Fix

In `triage_bot/resolver.py`, change `<=` to `>=` on the confidence line of `can_auto_resolve`.
