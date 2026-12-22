# Part 3 | Investigate six linked Jira incidents

[Lab overview](../../README.md#lab-parts) · 3 of 5

I used the QueensWorks IT Service Desk project (QW) in Jira Service Management to track a simulated outage. The six reports arrived from 12:52 to 12:57 AM on December 22, 2026.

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

Open QW-2, choose **Link work item** and use **Relates** to connect QW-3 through QW-7. The export preserves those links for the Python analysis in [Part 5](05-reporting.md).

## 2. Compare the same name across sites

On QW-JAM-PC01, I confirmed the portal opened and the default resolver returned 10.50.10.10. On QW-LIC-PC01, I ran two queries for the same name.

~~~bat
nslookup portal.queensworks.test
nslookup portal.queensworks.test 10.50.20.1
~~~

The first query timed out at 10.50.20.254. The second returned 10.50.10.10. Supplying the server for one query isolated the resolver choice without changing the workstation.

## 3. Find and repair the incorrect setting

On QW-RTR01, compare the active configuration to the healthy copy.

~~~sh
cat -n /etc/dnsmasq.conf
diff /etc/dnsmasq.conf.healthy /etc/dnsmasq.conf
~~~

The simulated fault was on line 9. The gateway was already correct. I changed only the LIC option 6 entry, as shown in this repair diff.

~~~diff
-dhcp-option=tag:lic,6,10.50.20.254
+dhcp-option=tag:lic,6,10.50.20.1
~~~

Run `dnsmasq --test` first. Once it passes, restart with `rc-service dnsmasq restart` and check `rc-service dnsmasq status`.

## 4. Verify recovery and update Jira

Refresh the Ethernet lease and clear cached answers. Confirm the assigned DNS address before repeating the default lookup.

~~~bat
ipconfig /renew "Ethernet"
ipconfig /flushdns
ipconfig /all
nslookup portal.queensworks.test
nslookup www.microsoft.com
~~~

**Checkpoint** — LIC used 10.50.20.1 and the portal loaded from QW-WEB01. QW-2, QW-3 and QW-6 were marked fixed. The public lookup succeeded but Edge timed out. I left QW-4, QW-5 and QW-7 in progress.

[Review the evidence](../network-investigation.md) · [See proposed follow-up tests](../knowledge-base/KB-003-Network-Incident-Investigation.md)

---

[Part 2 · Configure DHCP, DNS and the employee portal](02-network-services.md) · [Part 4 · Manage MFA and a department transfer](04-identity.md)
