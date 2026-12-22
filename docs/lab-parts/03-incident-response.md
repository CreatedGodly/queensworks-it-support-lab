# Part 3 | Investigate six linked Jira incidents

[Lab overview](../../README.md#lab-parts) · 3 of 5

I used the QueensWorks IT Service Desk project (QW) in Jira Service Management to track a simulated outage. The six reports arrived from 12:52 to 12:57 AM on December 22, 2026.

<details>
<summary>Lab setup · how I introduced the fault</summary>

I saved the healthy configuration, then changed only the LIC DNS address in DHCP option 6 to 10.50.20.254. The syntax check passed because the incorrect address was still valid syntax.

![Healthy backup and deliberate LIC resolver change on QW-RTR01](../evidence/fault.png)

</details>

## 1. Record the symptoms separately

In **Create**, select **[System] Incident** and **Report a system problem**. Record the site, affected service and user-visible error. I kept the symptoms separate so each report had a specific recovery test.

| Key | Symptom | Priority |
| --- | --- | --- |
| QW-2 | Internal employee portal unavailable | High |
| QW-3 | DNS errors for company resources | Medium |
| QW-4 | Internal and external websites unavailable | Medium |
| QW-5 | Web application timeouts | Medium |
| QW-6 | Portal inaccessible by hostname | Medium |
| QW-7 | Connectivity issues despite active Ethernet | Medium |

<details>
<summary>Why I raised QW-2 from Medium to High</summary>

Six simulated employees across four departments reported issues at the same site. I documented the wider impact in Jira before changing the priority.

![Internal Jira note documenting the scope and priority reassessment](../evidence/triage.webp)

</details>

Open QW-2, choose **Link work item** and use **Relates** to connect QW-3 through QW-7. The export preserves those links for the Python analysis in [Part 5](05-reporting.md).

![QW-3 through QW-7 linked to QW-2 in Jira](../evidence/linked.webp)

## 2. Compare the same name across sites

On QW-JAM-PC01, I confirmed the portal opened and the default resolver returned 10.50.10.10. On QW-LIC-PC01, I opened the same portal by hostname and then by IP. The IP worked, so I checked which DNS server the client was using.

| Portal by hostname | Portal by IP |
| --- | --- |
| ![Edge shows a DNS error for the portal](../evidence/hostname-failure.webp) | ![Edge loads QW-WEB01 at 10.50.10.10](../evidence/direct-ip.webp) |

I compared the default lookup with a query sent directly to the LIC router.

~~~bat
nslookup portal.queensworks.test
nslookup portal.queensworks.test 10.50.20.1
~~~

The first query timed out at 10.50.20.254. The second returned 10.50.10.10. Supplying the server for one query isolated the resolver choice without changing the workstation.

![Default lookup times out and explicit query to 10.50.20.1 succeeds](../evidence/resolver-comparison.webp)

## 3. Find and repair the incorrect setting

On QW-RTR01, compare the active configuration to the healthy copy.

~~~sh
cat -n /etc/dnsmasq.conf
diff /etc/dnsmasq.conf.healthy /etc/dnsmasq.conf
~~~

The comparison showed one difference on line 9. The active configuration supplied 10.50.20.254 for LIC DNS. The gateway and Jamaica settings matched the backup.

![Comparison of healthy and active DHCP option 6 values](../evidence/config-diff.png)

Because this was the only difference, I restored the saved configuration and ran the comparison again. An empty result confirmed that the files matched.

~~~sh
cp /etc/dnsmasq.conf.healthy /etc/dnsmasq.conf
diff /etc/dnsmasq.conf.healthy /etc/dnsmasq.conf
~~~

Run `dnsmasq --test` first. Once it passes, restart with `rc-service dnsmasq restart` and check `rc-service dnsmasq status`.

## 4. Verify recovery and update Jira

Refresh the Ethernet lease and clear cached answers. Confirm the assigned DNS address before repeating the default lookup.

~~~bat
ipconfig /release "Ethernet"
ipconfig /renew "Ethernet"
ipconfig /flushdns
ipconfig /all
nslookup portal.queensworks.test
nslookup www.microsoft.com
~~~

The renewed lease pointed to 10.50.20.1. Both the portal and www.microsoft.com resolved through that server.

![Successful internal and public DNS lookups after lease renewal](../evidence/dns-retest.webp)

I reopened the portal by hostname and checked the QW-WEB01 label. This verified the employee could reach the intended page.

![Employee portal loaded by hostname from LIC after the fix](../evidence/restored.webp)

## 5. Separate the remaining connectivity symptoms

<details>
<summary>External browsing still timed out</summary>

Edge timed out opening microsoft.com. A trace to 8.8.8.8 reached 10.50.20.1, then received no further replies. The captured TCP 443 test was still running. These checks left the cause of the timeout unresolved.

![Edge reports an external connection timeout](../evidence/timeout.webp)

</details>

**Checkpoint** — I marked QW-2, QW-3 and QW-6 fixed. QW-4, QW-5 and QW-7 still required external connectivity testing.

![Jira shows three remaining LIC reports in progress](../evidence/open-tickets.webp)

[Review the evidence](../network-investigation.md) · [See proposed follow-up tests](../knowledge-base/KB-003-Network-Incident-Investigation.md)

---

[Part 2 · Configure DHCP, DNS and the employee portal](02-network-services.md) · [Part 4 · Manage MFA and a department transfer](04-identity.md)
