# QueensWorks | IT support and identity management lab

Six reports came in from Long Island City within five minutes. Employees described DNS errors, application timeouts and a portal they could no longer open. I used a working workstation in Jamaica to narrow the search, traced the portal failure to a DHCP setting and verified the fix from the affected site. Three reports stayed open because the external web test still failed.

This simulated service desk combines a four-VM VirtualBox network with Microsoft Entra ID, Jira Service Management and a Python reporting script.

[Network investigation](docs/network-investigation.md) · [Access review](docs/access-review.md) · [Service desk report](reporting/reports/service_desk_report.md) · [Python source](reporting/ticket_report.py)

## Lab Parts

| Lab Part | Skills Covered |
| --- | --- |
| [Part 1: Build the two-site VirtualBox network](docs/lab-parts/01-virtualbox.md) | VM sizing, NAT, internal adapters, IPv4 addressing and routing |
| [Part 2: Configure DHCP, DNS and the employee portal](docs/lab-parts/02-network-services.md) | dnsmasq scopes, Windows leases, DNS records and baseline snapshots |
| [Part 3: Investigate six linked Jira incidents](docs/lab-parts/03-incident-response.md) | Incident linking, cross-site diagnostics, DHCP repair and escalation |
| [Part 4: Manage MFA and a department transfer](docs/lab-parts/04-identity.md) | Microsoft Entra ID, authenticator registration, group changes and audit logs |
| [Part 5: Automate Jira reporting with Python](docs/lab-parts/05-reporting.md) | JQL, CSV validation, incident correlation, resolution metrics and Markdown |

## Lab architecture

![QueensWorks network with two Windows 11 clients, a shared router and a web server in Jamaica](docs/queensworks-network.svg)

The router provides DNS and DHCP on both internal networks. Hosting the portal in Jamaica gives the LIC workstation a cross-site service to test. Microsoft Entra ID and Jira are cloud services outside the four-VM topology.

## Lab accomplishments

![Tools and skills demonstrated across networking, identity, service desk and automation](docs/tools-and-skills.svg)

## Case notes

| Jira work | Action and outcome |
| --- | --- |
| QW-2, QW-3, QW-6 · Portal and DNS | Corrected DHCP option 6 for LIC. The client resolved the portal through its default DNS server and loaded QW-WEB01. |
| QW-4, QW-5, QW-7 · Connectivity | Linked the reports, documented the remaining timeout and defined a separate recovery check for each ticket. |
| QW-1 · MFA recovery | Re-registered an authenticator after a simulated phone replacement. The sign-in log showed a previously satisfied MFA requirement, so a fresh challenge remains unverified. |
| QW-8 · Department transfer | Removed Operations membership, added Finance and retained company-wide access. Verified both changes in Entra audit logs. The simulated approval remained pending in Jira. |

## Reproduce the report

The [sample export](reporting/data/queensworks_tickets.csv) contains seven incidents and one service request. I removed the employee name and internal Jira IDs while preserving ticket keys and relationship columns.

From the repository root, run the following command with Python 3.14. The script uses only the standard library.

~~~powershell
python reporting/ticket_report.py
~~~

The script reads the CSV, groups incidents using Jira's **Relates** links and writes [service_desk_report.md](reporting/reports/service_desk_report.md). A fresh run updates the timestamp.

| Check | Expected result |
| --- | --- |
| Completed or resolved | 5 of 8 tickets (62.5%) |
| Still in progress | QW-4, QW-5 and QW-7 |
| Median elapsed time for resolved tickets | 1 h 28 min |
| Linked incident groups | 2, including one standalone MFA incident |

The resolution rate counts tickets. It does not measure SLA compliance. Six related reports describe a shared investigation, and the confirmed DNS fault explains only part of it.

## Technician guides

- [KB-001 · Recover MFA after a phone replacement](docs/knowledge-base/KB-001-Entra-MFA-Recovery.md)
- [KB-002 · Restore portal access after DHCP assigns the wrong DNS server](docs/knowledge-base/KB-002-DHCP-DNS-Troubleshooting.md)
- [KB-003 · Investigate related network incidents across offices](docs/knowledge-base/KB-003-Network-Incident-Investigation.md)

---

Built and documented by **Daniel Singh** · IT Support Technician based in Queens, NY

- [LinkedIn](https://www.linkedin.com/in/danielsinghh/)
