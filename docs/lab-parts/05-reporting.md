# Part 5 | Automate Jira reporting with Python

[Lab overview](../../README.md#lab-parts) · 5 of 5

I automated the service desk summary so I could rerun it against the Jira export. The repository includes a sanitized copy of the eight lab tickets.

## 1. Export the project

In Jira's **All work items** view, choose JQL and run the query below.

~~~sql
project = QW ORDER BY key ASC
~~~

I checked that QW-1 through QW-8 were present before exporting to CSV. For a repeat export, include issue type, key, summary, priority, status, created and resolved timestamps, all **Relates** fields and both SLA fields. Keep private exports outside the public repository.

![Jira query returns eight work items in key order](../evidence/query.webp)

## 2. Prepare the Python project

I used Python 3.14.7 and VS Code. In the original lab, the script, data and reports were under `Z:\QueensWorksLab\Python`. The repository uses `reporting/` for the same layout. From the extracted repository root, run the following in PowerShell.

~~~powershell
python --version
Get-ChildItem .\reporting\data
python .\reporting\ticket_report.py
~~~

The script uses the Python standard library. No Jira credentials or live connection are required.

<details>
<summary>Check the input path before processing the export</summary>

I tested the CSV path relative to the script first. This separated missing-file errors from any later problems reading Jira columns.

![VS Code terminal confirms the script found the Jira CSV](../evidence/data-path.webp)

</details>

## 3. Build the analysis

Follow the [script](../../reporting/ticket_report.py) from top to bottom.

1. Resolve the CSV path relative to the script with `pathlib`. Open it with `utf-8-sig` so the first header works with a byte order mark.
2. Read the headers with `csv.reader`. Check required names and locate the columns by header. Jira repeats the relationship labels, so collect every matching column position.
3. Count incidents and service requests separately. Treat Completed and Resolved as finished statuses.
4. Parse the Created and Resolved values and subtract them for each resolved ticket. Calculate mean and median elapsed time.
5. Follow the links between incident keys to group related reports. QW-1 stands alone. QW-2 through QW-7 form one connected group. The service request is excluded from this calculation.
6. Summarize categories and site names from ticket summaries. Keep the exported SLA values separate from elapsed time.
7. Write the Markdown report under `reporting/reports/`. Open it in VS Code and press **Ctrl + Shift + V**.

## 4. Check the output

| Metric | Expected result |
| --- | --- |
| Incidents / service requests | 7 / 1 |
| Resolved / outstanding | 5 / 3 |
| Resolution rate | 62.5% |
| Mean / median elapsed time | 2 h 24 min 24 s / 1 h 28 min |
| Longest / shortest | QW-1 at 7 h 22 min / QW-8 at 15 min |

I checked the incident groups against the links in QW-2. The script grouped the six LIC reports together and kept the phone replacement incident separate.

![Seven incident reports grouped into two investigations](../evidence/correlation.png)

The final run printed the exported SLA values and the path to the Markdown report. I kept SLA compliance unverified because the exported values alone did not establish whether each target was met.

![Terminal shows SLA fields and the saved service desk report path](../evidence/report.png)

## 5. Test export changes safely

Use a temporary copy of the reporting folder. Reorder the CSV columns together with their headers and rerun. The metrics should stay the same. Remove Priority from a second copy to check the missing-column message. With only the header row left, the script should stop before replacing the last report.

**Checkpoint** — Compare the [sample CSV](../../reporting/data/queensworks_tickets.csv) with the [generated report](../../reporting/reports/service_desk_report.md). The three open tickets should be QW-4, QW-5 and QW-7.

---

[Part 4 · Manage MFA and a department transfer](04-identity.md) · [Return to the overview](../../README.md)
