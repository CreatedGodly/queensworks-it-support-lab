# KB-003 | Investigate related network incidents across office locations

**QueensWorks IT Service Desk** · Simulated lab · Daniel Singh  
**Audience** – Service desk technicians and network support  
**Related incidents** – QW-2 through QW-7 · December 22, 2026

## When to use this guide

Several employees report connectivity problems within minutes of one another. Group the reports by site and symptom, then test each affected service. A shared ticket link helps coordinate the investigation. Each ticket still needs its own recovery check.

## Group the reports in Jira

Six Long Island City (LIC) reports arrived between 12:52 and 12:57 AM. QW-2 links to the other five through **Relates**. Use it to find the group and record shared findings. Keep the original symptoms visible in each ticket.

| Ticket | Reported symptom | Status at export |
| --- | --- | --- |
| QW-2 | Employee portal unavailable | Completed |
| QW-3 | DNS errors accessing company resources | Completed |
| QW-6 | Portal hostname failed | Completed |
| QW-4 | Internal and external websites unavailable | Work in progress |
| QW-5 | Web applications timed out | Work in progress |
| QW-7 | Connectivity problems with Ethernet connected | Work in progress |

## Compare the affected site with a working site

Use the same hostname on both workstations. Record the resolver, returned address and browser result separately.

| Workstation | DNS evidence | Browser evidence |
| --- | --- | --- |
| QW-JAM-PC01 · Jamaica | 10.50.10.1 returned 10.50.10.10 | Employee portal loaded |
| QW-LIC-PC01 · Before correction | 10.50.20.254 timed out. A direct query to 10.50.20.1 returned 10.50.10.10 | Employees reported portal failures |
| QW-LIC-PC01 · After correction | Default resolver 10.50.20.1 returned 10.50.10.10 | Employee portal loaded |

The LIC DHCP scope advertised the wrong DNS server through option 6. See [KB-002 – Restore portal access](KB-002-DHCP-DNS-Troubleshooting.md) for the configuration change and verification steps.

**Why three tickets stayed open**  
The LIC workstation resolved www.microsoft.com after the DNS correction, but Edge returned `ERR_TIMED_OUT`. The portal test established internal recovery. External web access and the remaining application symptoms still needed individual checks.

## Investigate the remaining symptoms

The following checks are proposed follow-up work. The lab evidence does not include their results.

1. For QW-4, retest both the internal portal and the external website. For QW-5, record the exact application and failing action. For QW-7, identify the destination that fails while Ethernet is connected.
2. Run the same checks in PowerShell on LIC and Jamaica within a few minutes of each other. Use the reported application hostname and port when testing QW-5.

~~~powershell
nslookup www.microsoft.com
Test-NetConnection www.microsoft.com -Port 443 -InformationLevel Detailed
~~~

3. Record the time, source address, remote address and `TcpTestSucceeded` value. Repeat the browser action and capture the error. Different sites may resolve the same public name to different addresses.

| Result | Next action |
| --- | --- |
| Lookup fails | Check the assigned resolver and compare with the working site. |
| TCP fails only at LIC | Ask network support to review the LIC route, outbound policy and address translation. Include both sites' results. |
| TCP fails at both sites | Check another approved destination and investigate shared dependencies before assigning a site-specific cause. |
| TCP succeeds but the page times out | Review browser proxy settings, TLS errors and application availability. A TCP connection alone cannot verify page delivery. |

## Suggested Jira handoff

> QW-4, QW-5 and QW-7 remain open. The LIC workstation now uses 10.50.20.1 for DNS and loads the internal portal at 10.50.10.10. The public hostname www.microsoft.com resolves, but Edge times out. Please compare outbound TCP 443 from LIC and Jamaica and review the relevant gateway logs. The cause of the external timeout remains unconfirmed.

## Close each ticket against its original symptom

- **QW-4** – Confirm that both requested websites load.
- **QW-5** – Confirm the user can complete the original application action without a timeout.
- **QW-7** – Confirm the affected service works over Ethernet. Record the service tested.

Add the test time, result and user confirmation to each ticket. If external access is intentionally restricted in the lab, document the restriction and agree on the appropriate disposition before closing.

## Reference

[Microsoft Learn – Test-NetConnection](https://learn.microsoft.com/en-us/powershell/module/nettcpip/test-netconnection?view=windowsserver2025-ps)
