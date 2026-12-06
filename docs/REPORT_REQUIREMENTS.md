# 11-768 Final Project Report: requirements (collected 2026-12-05)

Sources, checked 2026-12-05 ~19:30 EST:
- Canvas assignment "Final Project Report" (course 55126, assignment 1052391)
- Course site: https://www.cmu-agents.com/#/project and #/syllabus
- Piazza @176 "Project report due Dec 4th" (Daniel Fried) and the "Report Submission" post

This supersedes the late-day line in docs/COURSE_SPEC.md (saved Nov 5), which says late days
cannot be used for the report. That is no longer true.

## Deadline
- Due Fri Dec 4, 2026, 11:59 PM ET. Up to 3 late days with no penalty, through
  **Mon Dec 7, 2026, 11:59 PM ET**. Canvas locks at that time; nothing is accepted after it.
  Instructors: "We won't make any exceptions on this policy."
- Status on Canvas (Wendy's account, Dec 5 evening): **unsubmitted**.
- Only one team member needs to submit. If both submit, the latest submission is graded.

## File and format
- One PDF, Canvas accepts `.pdf` only.
- LaTeX, ACL format (use the official ACL style files).
- Main text 6–9 pages, hard max 9. References and an optional appendix don't count.
  Piazza: all *required* content must fit in the 9 pages; TAs are not required to read the appendix.
- Don't pad: length earns no credit.
- Identification: project title, **group number (Team 30)**, all members' names **and Andrew IDs**
  (Wendy Wu / wendywu2; Hanyu Zhou / TODO).
- Any repository link must be accessible to course staff (github.com/wuwendyy/FluxPO appears to be private:
  add staff access or don't link it). No credentials, API keys, or secrets in the report or repo.

## Required sections
1. **Abstract**: research question, motivation, approach, main findings, contribution.
2. **Introduction**: the problem in AI agents, the motivating gap, overview of approach and results.
3. **Related Work**: closest studies, how this builds on them, which limitations/open questions it addresses.
4. **Data**: tasks, environments, datasets, sources, sizes, domains, splits, collection/preprocessing.
5. **Method**: approach, baselines, design choices, experimental setup, evaluation metrics; model,
   agent harness, tools, training/inference procedure, compute budget, hyperparameters to reproduce.
6. **Results**: tables, plots, concrete examples; baseline comparisons; uncertainty where appropriate;
   failures as well as successes.
7. **Discussion**: interpretation, strengths/weaknesses, unexpected behaviour, implications for agents.
8. **Conclusion & Future Work**: main takeaway, significance, follow-ups.
9. **Limitations**: boundaries of data, tasks, models, resources, evaluation, generalization.
10. **Ethical Considerations**: risks, privacy, bias, misuse, safeguards.
11. **Team Member Contributions**: each member's implementation, experiments, analysis, writing.

## How it is graded (30% of course grade, 100 pts on Canvas)
No point-by-point rubric is published (none on Canvas, the site, or Piazza). Stated criteria:
- clarity and completeness of the sections above;
- motivation and scope of the research question;
- quality of the implementation and experiments;
- depth of the analysis.
Target: a focused contribution at or near workshop-submission scope. Grading accounts for team size
(2) and the ~1-month timeline. **Negative results are acceptable**: state the hypothesis and why it
was plausible, document the experiments, and analyze why the outcome differed.

## AI-tool and integrity policy (syllabus)
- AI tools are allowed for the report. Every teammate is responsible for the accuracy of every
  claim, result, citation and line of code, and must understand all of it.
- Verify every citation against the original source (AI output is not an authoritative source).
- Staff may quiz or interview students about the report after submission; be able to explain and
  defend design decisions, results, limitations and written claims.
- Staff may use version history to judge individual contributions.
- Cite and respect licenses of any external code, data, text or figures.
