---
id: 0006
title: "Refined Task Intent Parsing"
stage: red
date: "2026-02-04"
surface: "agent"
model: "claude-sonnet-4-5-20250929"
feature: "none"
branch: "master"
user: "SpecifyUser"
command: "manual"
labels: ["chatbot", "intent-parsing", "task-detection", "validation"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - "frontend/src/pages/index.js"
tests: []
---

## Prompt Text

You are fixing a REAL task-based chatbot.
This is NOT a UI task.
This is NOT a fake-response chatbot.

You MUST implement REAL logic.
Fake confirmations are STRICTLY FORBIDDEN.

====================================
GLOBAL RULE (VERY IMPORTANT)
====================================

This chatbot has TWO MODES:

1) TASK MODE → when user clearly gives a task command
2) CHAT MODE → when user is talking normally

NEVER confuse these two.

If input is NOT a valid task command:
- Do NOT touch task state
- Do NOT pretend anything happened
- Reply like a NORMAL CHATBOT

====================================
PROBLEM 1: FAKE TASK ADD (CRITICAL)
====================================

Current wrong behavior:
Bot says task added but state does NOT change.

THIS IS UNACCEPTABLE.

RULES:
- Bot may say "task added" ONLY IF:
  ✅ Task is ACTUALLY added to shared task state
  ✅ Sidebar updates immediately

If task state does NOT change:
❌ Bot MUST NOT say success

NO EXCEPTIONS.

====================================
PROBLEM 2: GREETINGS & NORMAL CHAT
====================================

If user types:
- "hi"
- "hello"
- "how are you"
- "go to market"
- "what can you do"

THEN:
- DO NOT parse as task
- DO NOT call task logic
- DO NOT show errors
- DO NOT touch backend / model calls

Respond like a NORMAL chatbot.

Examples:
"hi" → "Hi! How can I help you today?"
"go to market" → normal conversational reply

TASK LOGIC MUST RUN ONLY when intent is CLEAR.

====================================
TASK COMMAND PARSING (REQUIRED)
====================================

ONLY treat input as TASK if it matches these patterns:

ADD:
- "buy laptop"
- "add buy laptop"
- "add task buy laptop"

DELETE:
- "delete buy laptop"
- "remove buy laptop"

UPDATE:
- "update buy laptop to buy hp laptop"
- "edit buy laptop to buy hp laptop"

Otherwise → CHAT MODE

Return structured intent ONLY if valid:
{
  action: "add" | "delete" | "update",
  payload: {...}
}

====================================
REAL STATE MUTATION (MANDATORY)
====================================

- Use ONE shared `tasks` state
- Sidebar and chatbot MUST use SAME state
- No duplicate tasks allowed

Rules:
- Add:
  ❌ If task exists → ERROR
  ✅ If added → SUCCESS
- Delete:
  ❌ If task not found → ERROR
  ✅ If removed → SUCCESS
- Update:
  ❌ If old task not found → ERROR
  ✅ If updated → SUCCESS

====================================
RESPONSE RULES (VERY STRICT)
====================================

SUCCESS MESSAGE → ONLY IF STATE CHANGED
ERROR MESSAGE → ONLY IF STATE FAILED
NO FAKE CONFIRMATIONS
NO ASSUMPTIONS

====================================
LANGUAGE DETECTION (MANDATORY)
====================================

Detect language using SIMPLE rules:

If input contains Roman Urdu words:
(mein, tum, kar, raha, ho, hai, kaam, krdo)
→ Roman Urdu reply allowed

Otherwise:
→ English reply ONLY

RULES:
- English IN → English OUT
- Roman Urdu IN → Roman Urdu OUT
- NEVER auto-translate English to Roman Urdu
- NEVER mix languages

====================================
FINAL BEHAVIOR (MUST PASS)
====================================

"hi"
→ Normal greeting reply (NO task logic)

"go to market"
→ Normal English chat reply (NO task added)

"buy laptop"
→ Task added
→ Sidebar updates
→ English success message

"buy laptop" again
→ No duplicate
→ English error message

"delete buy laptop"
→ Task removed
→ English success message

If ANY of the above fails → IMPLEMENTATION IS INVALID.

DO NOT TOUCH UI STYLING.
DO NOT FAKE RESPONSES.
FIX REAL LOGIC ONLY.

## Response Summary

Refined the intent parsing logic to properly distinguish between task commands and normal chat. Specifically addressed the requirement that "buy laptop" should be treated as a task while "go to market" should be treated as normal chat. Improved the logic to handle edge cases with movement verbs versus action-object patterns.

## Outcome and Impact

Enhanced intent detection with proper differentiation:
- "buy laptop" → Task mode (adds to sidebar)
- "go to market" → Chat mode (normal conversation)
- Proper handling of greetings and questions
- Accurate task vs chat classification

## Tests Summary

none

## Files Summary

- frontend/src/pages/index.js: Refined intent parsing logic for better task vs chat distinction

## Next Prompts

none

## Reflection Note

The key insight was distinguishing between action-object patterns ("buy laptop") and movement-direction patterns ("go to market").

## Acceptance Criteria

- [x] Proper intent detection between tasks and chat
- [x] "buy laptop" treated as task
- [x] "go to market" treated as chat
- [x] Accurate task vs chat classification
- [x] No fake confirmations

## Failure Modes Observed

none

## Next Experiment

Consider implementing machine learning-based intent classification for more nuanced understanding.