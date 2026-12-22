# QueensWorks IT Service Desk Reporting
# Author: Daniel Singh

import csv
from pathlib import Path
from datetime import datetime
from statistics import mean, median
from collections import Counter

# Define the project directory
base_dir = Path(__file__).resolve().parent

# Define the location of the Jira dataset
csv_file = base_dir / "data" / "queensworks_tickets.csv"

# Check whether the dataset exists
if csv_file.is_file():
    print("Jira dataset located successfully.")
else:
    print("Error: Jira dataset not found.")
    raise SystemExit(1)
# Open and read the Jira CSV file
with csv_file.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.reader(file)

    # Store the column headers
    headers = next(reader, [])

    # Store all ticket records
    tickets = list(reader)
# Define required Jira CSV columns
required_columns = [
    "Issue Type",
    "Issue key",
    "Summary",
    "Priority",
    "Status",
    "Created",
    "Resolved",
    "Custom field (Time to first response)",
    "Custom field (Time to resolution)",
]

# Identify missing columns
missing = [
    name for name in required_columns
    if name not in headers
]

# Verify incident correlation fields
if not any("issue link (Relates)" in name for name in headers):
    missing.append("Relates links")

# Stop execution if required columns are missing
if missing:
    raise SystemExit(
        "Missing Jira columns: " + ", ".join(missing)
    )
# Dynamically identify Jira CSV columns
# Prevent report generation when no tickets exist
if not tickets:
    raise SystemExit("No tickets found in the Jira export.")
type_index = headers.index("Issue Type")
key_index = headers.index("Issue key")
summary_index = headers.index("Summary")
priority_index = headers.index("Priority")
status_index = headers.index("Status")

# Display the total number of tickets
print("\nTotal tickets imported:", len(tickets))

# Display individual ticket information
for ticket in tickets:
    issue_key = ticket[key_index]
    summary = ticket[summary_index]
    priority = ticket[priority_index]
    status = ticket[status_index]

    print(f"{issue_key} | {priority} | {status} | {summary}")
# Initialize ticket counters
total_tickets = len(tickets)
incident_count = 0
service_request_count = 0
resolved_count = 0
outstanding_count = 0
high_priority_count = 0
medium_priority_count = 0
# Analyze each ticket
for ticket in tickets:
    issue_type = ticket[type_index]
    priority = ticket[priority_index]
    status = ticket[status_index]

    # Count incidents and service requests
    if issue_type == "[System] Incident":
        incident_count += 1
    elif issue_type == "[System] Service request":
        service_request_count += 1

    # Count resolved and outstanding tickets
    if status in ("Completed", "Resolved"):
        resolved_count += 1
    else:
        outstanding_count += 1

    # Count ticket priorities
    if priority == "High":
        high_priority_count += 1
    elif priority == "Medium":
        medium_priority_count += 1
# Calculate ticket resolution percentages
if total_tickets > 0:
    resolution_rate = (resolved_count / total_tickets) * 100
    outstanding_rate = (outstanding_count / total_tickets) * 100
else:
    resolution_rate = 0
    outstanding_rate = 0
# Display operational metrics
print("\n" + "=" * 50)
print("QUEENSWORKS IT SERVICE DESK REPORT")
print("=" * 50)

print("\nTICKET OVERVIEW")
print(f"Total tickets: {total_tickets}")
print(f"Incident reports: {incident_count}")
print(f"Service requests: {service_request_count}")

print("\nRESOLUTION METRICS")
print(f"Resolved tickets: {resolved_count}")
print(f"Outstanding tickets: {outstanding_count}")
print(f"Resolution rate: {resolution_rate:.1f}%")
print(f"Outstanding rate: {outstanding_rate:.1f}%")

print("\nPRIORITY BREAKDOWN")
print(f"High priority: {high_priority_count}")
print(f"Medium priority: {medium_priority_count}")

print("\n" + "=" * 50)
# Store resolution times for completed tickets
resolution_times = {}

# Define the Jira timestamp format
date_format = "%d/%b/%y %I:%M %p"
# Locate timestamp columns by name
created_index = headers.index("Created")
resolved_index = headers.index("Resolved")

# Calculate resolution time for each completed ticket
for ticket in tickets:
    issue_key = ticket[key_index]
    created_date = ticket[created_index].strip()
    resolved_date = ticket[resolved_index].strip()

    if created_date and resolved_date:
        created = datetime.strptime(created_date, date_format)
        resolved = datetime.strptime(resolved_date, date_format)

        duration = resolved - created
        minutes = duration.total_seconds() / 60

        resolution_times[issue_key] = minutes
# Convert minutes into readable hours, minutes and seconds
def format_duration(minutes):
    total_seconds = round(minutes * 60)

    hours, remainder = divmod(total_seconds, 3600)
    mins, seconds = divmod(remainder, 60)

    return f"{hours}h {mins}m {seconds}s"
# Display resolution time analysis
print("\nRESOLUTION TIME ANALYSIS")
print("-" * 50)

if resolution_times:

    # Display individual ticket durations
    for issue_key, minutes in resolution_times.items():
        print(f"{issue_key}: {format_duration(minutes)}")

    # Calculate average and median resolution times
    average_time = mean(resolution_times.values())
    median_time = median(resolution_times.values())

    # Identify fastest and longest resolutions
    fastest_ticket = min(resolution_times, key=resolution_times.get)
    longest_ticket = max(resolution_times, key=resolution_times.get)

    print("\nPERFORMANCE METRICS")
    print(f"Average resolution: {format_duration(average_time)}")
    print(f"Median resolution: {format_duration(median_time)}")

    print(f"Fastest ticket: {fastest_ticket} - "
          f"{format_duration(resolution_times[fastest_ticket])}")

    print(f"Longest ticket: {longest_ticket} - "
          f"{format_duration(resolution_times[longest_ticket])}")

else:
    print("No completed tickets available for analysis.")

print("=" * 50)
# Identify Jira relationship columns
link_columns = []

for index, header in enumerate(headers):
    if "issue link (Relates)" in header:
        link_columns.append(index)

# Create a dictionary of incident relationships
incident_links = {}

# Identify incident tickets
for ticket in tickets:
    if ticket[type_index] == "[System] Incident":
        issue_key = ticket[key_index]
        incident_links[issue_key] = set()

# Connect related incident tickets
for ticket in tickets:
    issue_key = ticket[key_index]

    if issue_key in incident_links:
        for column in link_columns:
            linked_key = ticket[column].strip()

            if linked_key in incident_links:
                incident_links[issue_key].add(linked_key)
                incident_links[linked_key].add(issue_key)
# Group connected incident reports
visited = set()
incident_groups = []

for issue_key in incident_links:
    if issue_key not in visited:
        group = set()
        pending = [issue_key]

        while pending:
            current = pending.pop()

            if current not in visited:
                visited.add(current)
                group.add(current)
                pending.extend(incident_links[current] - visited)

        incident_groups.append(group)
# Count Long Island City network reports
lic_reports = sum(
    1 for ticket in tickets
    if ticket[type_index] == "[System] Incident"
    and ticket[summary_index].startswith("LIC")
)

# Display incident correlation metrics
print("\nINCIDENT CORRELATION ANALYSIS")
print("-" * 50)

print(f"Total incident reports: {incident_count}")
print(f"Unique investigation groups: {len(incident_groups)}")
print(f"LIC network reports: {lic_reports}")

print("\nRELATED INCIDENT GROUPS")

for number, group in enumerate(incident_groups, start=1):
    print(f"Group {number}: {', '.join(sorted(group))}")
    print(f"Reports in group: {len(group)}")

print("\n" + "=" * 50)
# Classify tickets based on their summaries
def classify_ticket(summary):
    summary = summary.lower()

    if "mfa" in summary or "authenticator" in summary:
        return "Authentication / MFA"

    elif "department transfer" in summary or "iam" in summary:
        return "Identity & Access Management"

    elif any(keyword in summary for keyword in (
        "dns",
        "connectivity",
        "hostname",
        "websites",
        "portal",
        "timing out"
    )):
        return "Network / DNS"

    else:
        return "Other"
# Count technical issue categories
category_counts = Counter()

for ticket in tickets:
    summary = ticket[summary_index]
    category = classify_ticket(summary)
    category_counts[category] += 1

# Identify the most frequent category
print("\nISSUE CATEGORY ANALYSIS")
print("-" * 50)

for category, count in category_counts.most_common():
    percentage = (count / total_tickets) * 100
    print(f"{category}: {count} ({percentage:.1f}%)")

if category_counts:
    primary_category = category_counts.most_common(1)[0][0]
    print(f"\nPrimary issue category: {primary_category}")

print("=" * 50)
# Identify affected office locations
location_counts = Counter()

for ticket in tickets:
    summary = ticket[summary_index].lower()

    if summary.startswith("lic"):
        location_counts["Long Island City"] += 1

    elif summary.startswith("jam"):
        location_counts["Jamaica"] += 1

    else:
        location_counts["Unspecified"] += 1

# Display geographic impact
print("\nGEOGRAPHIC IMPACT ANALYSIS")
print("-" * 50)

for location, count in location_counts.most_common():
    print(f"{location}: {count} tickets")

known_locations = Counter({
    location: count
    for location, count in location_counts.items()
    if location != "Unspecified"
})

if known_locations:
    most_affected = known_locations.most_common(1)[0][0]
    print(f"\nMost affected location: {most_affected}")

print("=" * 50)
# Locate SLA columns
response_sla_index = headers.index(
    "Custom field (Time to first response)"
)

resolution_sla_index = headers.index(
    "Custom field (Time to resolution)"
)

# Display exported SLA values
print("\nSLA DATA ANALYSIS")
print("-" * 50)

print(f"{'Ticket':<12}{'First Response':<20}{'Resolution'}")

for ticket in tickets:
    issue_key = ticket[key_index]
    response_sla = ticket[response_sla_index].strip()
    resolution_sla = ticket[resolution_sla_index].strip()

    print(f"{issue_key:<12}{response_sla:<20}{resolution_sla}")

print("\nValues displayed as exported from Jira.")
print("SLA compliance requires separate verification.")

print("=" * 50)
# Create the reports directory if it does not exist
reports_dir = base_dir / "reports"
reports_dir.mkdir(parents=True, exist_ok=True)

# Define the output report file
report_file = reports_dir / "service_desk_report.md"

# Record the report generation timestamp
generated_at = datetime.now().strftime("%B %d, %Y %I:%M %p")
# Build the Markdown report
report = []

report.append("# QueensWorks IT Service Desk Report")
report.append("")
report.append("**Prepared by:** Daniel Singh")
report.append("")
report.append(f"**Generated:** {generated_at}")
report.append("")
report.append("**Data source:** Jira Service Management")
report.append("")
report.append("**Environment:** Simulated enterprise IT support lab")
report.append("")
report.append("---")
report.append("")

# Executive summary
report.append("## Executive Summary")
report.append("")

report.append(
    f"The QueensWorks IT Service Desk recorded {total_tickets} "
    f"tickets, including {incident_count} incident reports and "
    f"{service_request_count} service request{'s' if service_request_count != 1 else ''}. "
    f"The overall resolution rate was {resolution_rate:.1f}%, "
    f"with {outstanding_count} tickets remaining outstanding."
)

report.append("")
# Operational metrics
report.append("## Operational Metrics")
report.append("")
report.append("| Metric | Result |")
report.append("|---|---:|")

report.append(f"| Total tickets | {total_tickets} |")
report.append(f"| Incident reports | {incident_count} |")
report.append(f"| Service requests | {service_request_count} |")
report.append(f"| Resolved tickets | {resolved_count} |")
report.append(f"| Outstanding tickets | {outstanding_count} |")
report.append(f"| Resolution rate | {resolution_rate:.1f}% |")
report.append(f"| Outstanding rate | {outstanding_rate:.1f}% |")
report.append(f"| High priority | {high_priority_count} |")
report.append(f"| Medium priority | {medium_priority_count} |")

report.append("")
# Resolution time analysis
report.append("## Resolution Performance")
report.append("")

if resolution_times:
    report.append("| Metric | Duration |")
    report.append("|---|---:|")

    report.append(
        f"| Average resolution | {format_duration(average_time)} |"
    )

    report.append(
        f"| Median resolution | {format_duration(median_time)} |"
    )

    report.append(
        f"| Fastest resolution ({fastest_ticket}) | "
        f"{format_duration(resolution_times[fastest_ticket])} |"
    )

    report.append(
        f"| Longest resolution ({longest_ticket}) | "
        f"{format_duration(resolution_times[longest_ticket])} |"
    )

    report.append("")
    report.append("### Individual Resolution Times")
    report.append("")
    report.append("| Ticket | Elapsed Time |")
    report.append("|---|---:|")

    for issue_key, minutes in resolution_times.items():
        report.append(
            f"| {issue_key} | {format_duration(minutes)} |"
        )

else:
    report.append("No completed tickets available.")

report.append("")
report.append(
    "*Durations represent elapsed time between ticket creation "
    "and resolution, including nonworking hours.*"
)
report.append("")
# Incident correlation
report.append("## Incident Correlation")
report.append("")

report.append(
    f"- Total incident reports: {incident_count}"
)

report.append(
    f"- Unique investigation groups: {len(incident_groups)}"
)

report.append(
    f"- Long Island City network reports: {lic_reports}"
)

report.append("")
report.append("| Investigation | Related Tickets |")
report.append("|---|---|")

for number, group in enumerate(incident_groups, start=1):
    related_tickets = ", ".join(sorted(group))
    report.append(f"| Group {number} | {related_tickets} |")

report.append("")
report.append(
    "*Investigation groups are derived from Jira ticket "
    "relationships. Related tickets may require separate remediation.*"
)
report.append("")

# Issue category analysis
report.append("## Issue Category Analysis")
report.append("")
report.append("| Category | Tickets | Percentage |")
report.append("|---|---:|---:|")

for category, count in category_counts.most_common():
    percentage = (count / total_tickets) * 100
    report.append(f"| {category} | {count} | {percentage:.1f}% |")

report.append("")

if category_counts:
    report.append(f"**Primary issue category:** {primary_category}")
    report.append("")

# Geographic impact
report.append("## Geographic Impact")
report.append("")
report.append("| Location | Tickets |")
report.append("|---|---:|")

for location, count in location_counts.most_common():
    report.append(f"| {location} | {count} |")

report.append("")

if known_locations:
    report.append(f"**Most affected location:** {most_affected}")
    report.append("")
    # SLA data
report.append("## Service Level Agreement Data")
report.append("")
report.append("| Ticket | First Response | Resolution |")
report.append("|---|---:|---:|")

for ticket in tickets:
    issue_key = ticket[key_index]
    response_sla = ticket[response_sla_index].strip()
    resolution_sla = ticket[resolution_sla_index].strip()

    report.append(
        f"| {issue_key} | {response_sla} | {resolution_sla} |"
    )

report.append("")
report.append(
    "*SLA values are reproduced from the Jira export. "
    "Compliance requires independent verification.*"
)
report.append("")

# Outstanding tickets
report.append("## Outstanding Tickets")
report.append("")
report.append("| Ticket | Priority | Status |")
report.append("|---|---|---|")

for ticket in tickets:
    if ticket[status_index] not in ("Completed", "Resolved"):
        report.append(
            f"| {ticket[key_index]} | {ticket[priority_index]} | {ticket[status_index]} |"
        )

report.append("")
report.append("---")
report.append("")
report.append(
    "*Automatically generated using Python and Jira Service Management.*"
)
# Write the report to a Markdown file
report_file.write_text(
    "\n".join(report) + "\n",
    encoding="utf-8"
)

# Confirm successful report generation
print("\nREPORT GENERATION COMPLETE")
print("-" * 50)
print(f"Report saved to: {report_file}")
print("=" * 50)