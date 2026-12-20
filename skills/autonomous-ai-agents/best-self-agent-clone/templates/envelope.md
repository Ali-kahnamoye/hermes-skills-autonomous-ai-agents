# Autonomy envelope

Fill before the first tool call. Empty envelope = no autonomy.

```
GOAL (one sentence):

DEFINITION OF DONE (tool-checkable):
  [ ]
  [ ]

BUDGET
  time:        
  subagents:   
  money/spend: 

ALLOWED SIDE EFFECTS
  [ ] read-only
  [ ] reversible writes (list paths/accounts):
  [ ] irreversible / external (list):

ESCALATE ONLY IF
  - irreversible action above budget
  - credentials, payment, or 2FA needed
  - goal ambiguous in a way that changes the deliverable
  - two trustworthy sources contradict on a load-bearing fact

DECISION LOG (append as you go)
  D1  decision / reversible? / cost if wrong / evidence
  D2  ...

NOT DOING (scope I am refusing, with reason)
  - 
```

## Definition-of-done patterns

Bad → good:

- "a good report" → "report.md exists, quotes 3 primary sources, every claim has a URL"
- "fix the bug" → "test_x fails before, passes after; no other test regresses"
- "research the market" → "5 competitors in a table with pricing + source URL each"
- "send the email" → "API returns id; message re-read from Sent with matching body hash"
