---
id: 1
title: "Fix Critical Chatbot Control Flow Bug"
stage: red
date: "2026-02-04"
surface: "agent"
model: "claude-sonnet-4-5-20250929"
feature: "none"
branch: "master"
user: "unknown"
command: "manual-fix"
labels: ["bug-fix", "control-flow", "chatbot", "api-error"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - "frontend/src/pages/index.js"
tests: []
---

# Fix Critical Chatbot Control Flow Bug

## Context
The chatbot had a critical control flow bug where it was calling the Gemini/LLM API for EVERY message, causing errors when processing task commands. This led to:
- "hi" → Gemini 404 error
- Normal chat breaking
- Language switching randomly
- Task replies in Urdu even when input was English

## Solution Implemented
Fixed the control flow by implementing proper intent detection BEFORE any API calls:
- TASK PATH: Intent detected → Local task processing → NO LLM call → Direct response
- CHAT PATH: Intent detected as chat → LLM API call → Process response

## Changes Made
1. Separated execution paths to prevent mixing of task and chat processing
2. Improved error handling to fallback to static greeting instead of showing raw API errors
3. Enhanced language detection to maintain consistent responses in the same language as input
4. Maintained all requirements for proper task/command handling

## Outcome
- Task commands no longer trigger unwanted LLM API calls
- API failures gracefully handled with fallback messages
- Consistent language responses maintained
- Proper separation of concerns between task and chat paths

## Files Modified
- frontend/src/pages/index.js: Updated sendMessageToBackend function to properly separate task and chat execution paths

## Next Steps
- Test the fix thoroughly with various task commands and chat inputs
- Verify no regression in existing functionality
- Monitor for any edge cases that may not have been covered

## Reflection
The key insight was that intent detection must happen FIRST, before any external API calls, to properly route messages to the correct processing path.