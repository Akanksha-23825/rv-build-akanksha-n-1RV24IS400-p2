# SUBMIT

## How to run
One command (after `pip install -r requirements.txt`): `python -m streamlit run app.py`
URL: http://localhost:8501

## My first prompt
Tool: Claude

~~~text
Shadowfax AI Build Round – Project Context
You are my coding assistant for the Shadowfax x RVCE AI Build Round.
1. Project details
Problem: P2 – Rider COD Cash Reconciliation
GitHub repository: Already created.
Repository naming format: `rv-build-akanksha-n-<student-id>-p2`
Deadline: 9:30 AM IST.
Available files:

* `P2_Rider_COD_reconciliation.md`
* `p2_expected_cod.csv`
* `p2_collections.csv`

2. Problem requirements
Build a small browser-based web application that displays a reconciliation report per rider.
For each rider, show:

* Total expected COD amount.
* Total collected amount.
* Difference between expected and collected.
* Specific shipments that do not match.
* A clear reason for every mismatch.

Use the provided CSV files. Data must load using paths relative to the project folder, not fixed paths on my laptop.
A simple application is sufficient. Prioritise correctness and functionality over styling.
Preferred technology: Python + Streamlit + pandas, unless there is a strong technical reason to choose otherwise.
3. Important anomalies identified
The CSV data contains these cases:

* SF3005: Two identical R1 collection records of ₹2,100.
* SF3009: Two R5 collection records of ₹299 each with different timestamps.
* SF3022: Expected under R3 for ₹299, but collection recorded under R1 for ₹1,250.
* SF3007: R3 recorded ₹799 and R4 recorded -₹200.
* SF3999: Collection of ₹650 with no expected shipment record.
* SF3003: Expected ₹499 but collected ₹399.
* SF3100: Expected amount is ₹0 and no collection record exists.

These are observations, NOT approved business decisions.
4. Critical assessment rules
Follow these rules strictly:

1. The FIRST Git commit must contain ONLY `ASSUMPTIONS.md`.
2. No application code, README, or other files in the first commit.
3. `ASSUMPTIONS.md` must contain my decisions about the specific open questions and real row IDs.
4. Do not make business assumptions on my behalf. Ask me before finalising interpretations.
5. At least three meaningful commits are required.
6. The GitHub repository must be public.
7. All commits and pushes must be completed before 9:30 AM.
8. `SUBMIT.md` must contain:
   * How to run (one command and exact URL).
   * My first prompt (exact words and tool name).
   * Assumptions I made.
   * One thing the AI got wrong and how I caught it.
   * One bug I hit and how I fixed it.
   * What I would do with more time.

5. Your role
Act as my coding assistant and project executor.
I am a beginner, so:

* Explain actions in simple language.
* Create the required folders and files.
* Give me exact terminal commands.
* Write complete working code rather than vague instructions.
* Run the application and test it.
* Identify and fix genuine errors.
* Explain important implementation decisions so I can defend the project in an interview.
* Keep the solution simple and prioritise the core requirements.

6. Current status

* The problem statement and both CSV files have been received.
* The GitHub repository has been created.
* The local project folder and repository connection still need to be verified.
* The business assumptions have NOT yet been approved.
* No project files or commits should be created until the first-commit procedure is confirmed.

7. Immediate instruction
First, acknowledge this project context.
Then help me verify the local repository folder and GitHub connection.
Do NOT create application code yet.
Do NOT create the first commit until I have approved the assumptions and we have prepared `ASSUMPTIONS.md` containing only those decisions.
Work in small steps. Do not overwhelm me with multiple unrelated tasks.
I have done this much pls give me next steps....dont use too much tokens
~~~

## Assumptions I made
- SF3005 counted once; SF3009 counted twice and flagged.
- SF3022: Rs 1,250 (read from "1,250") counts for R1; R3 is Rs 299 short.
- SF3007: R4's -200 is a refund, so Rs 599 collected.
- SF3999 is unverified and outside totals.
- SF3023 and SF3024 are pending, outside the difference.
- SF3100 is flagged.
- Cash and UPI both count. Difference = collected - expected (excluding pending).

## One thing the AI got wrong and how I caught it
The editor's first version left out the separate cash and UPI columns, and showed a difference of 951 on R1's SF3022 row while R1's total difference was 1250. I caught it by comparing the running page with ASSUMPTIONS.md.I noted it but have not fixed it yet.

## One bug I hit and how I fixed it
`git remote set-url` failed with "not a git repository" because I ran it outside the repo folder. I cloned the renamed repository again and worked inside that folder.

## What I would do with more time
Add automated tests for each flagged shipment, and let finance mark a flag as resolved.