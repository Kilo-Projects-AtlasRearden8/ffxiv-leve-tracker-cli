Problem: FFXIV players need to track their levequest allowances (4 per 12 real-world hours), completed leves, and gil rewards across crafting/gathering classes. Real example: Dylan Asdale wants to see at a glance that he has 2 allowances left for his Carpenter, that he completed 3 Carpentry leves today earning 12,500 gil total, and that his next allowance refreshes at 6:00 PM today. Tracking this on paper or memory leads to missed allowances and forgotten rewards.
Who: FFXIV players who craft or gather for gil, especially Dylan Asdale and other players who want a simple local tracker.
Today: Players track allowances on paper notes or memory, which is error-prone; they have no history of completions or gil rewards, no refresh-time reminders, and no CSV export for bookkeeping.
Alternatives: (1) Google Sheets — flexible but not local-first, requires setup, no allowance math built in; (2) Discord bot trackers — require internet and an account, not local-first, no offline use.
Why this wins: Local-first Python CLI with JSON storage, built-in allowance math and refresh-time calculation, per-class tracking, CSV export, offline use, no accounts or network needed.
VERDICT: BUILD
