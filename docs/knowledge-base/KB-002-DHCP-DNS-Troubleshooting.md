# KB-002 | Restore portal access after DHCP assigns the wrong DNS server

**QueensWorks IT Service Desk** · Simulated lab · Daniel Singh  
**Audience** – Service desk technicians and network administrators  
**Related incidents** – QW-2, QW-3 and QW-6 · Completed · Fixed

## When to use this guide

A Long Island City (LIC) workstation has an Ethernet connection and a valid IP address, but the employee cannot open the internal portal by name. Use this guide to check which DNS server the workstation is asking.

## Compare two lookups

On QW-LIC-PC01, open Command Prompt and run the following commands.

~~~bat
ipconfig /all
nslookup portal.queensworks.test
nslookup portal.queensworks.test 10.50.20.1
~~~

Record the active adapter's DHCP server, default gateway and DNS servers. The second lookup uses the expected LIC resolver for one query without changing Windows settings.

| Lab observation | What it tells you |
| --- | --- |
| Default lookup timed out at 10.50.20.254 | The configured resolver did not answer. |
| Direct lookup through 10.50.20.1 returned 10.50.10.10 | The expected LIC resolver could answer the same question. |
| Jamaica resolved the name through 10.50.10.1 and loaded the portal | The portal was available from another site. |

If both lookups fail, check reachability and DNS service health before changing DHCP. If both return the expected address, investigate the web connection separately.

## Confirm the configuration error

On QW-RTR01, compare the active dnsmasq configuration with the known-good lab copy.

~~~sh
diff /etc/dnsmasq.conf.healthy /etc/dnsmasq.conf
~~~

The LIC entry for DHCP option 6 supplied 10.50.20.254. The healthy configuration specified 10.50.20.1. Option 6 supplies the DNS server. Option 3 supplies the default gateway and was already correct.

## Correct the LIC scope

**Network administrator only.** If you lack change authorization, send the lookup results and configuration difference to the network team. The addresses and OpenRC commands below apply to this lab.

1. Back up the active configuration before editing. Preserve the healthy reference copy.
2. Replace the incorrect LIC option 6 line in `/etc/dnsmasq.conf` with the following line. Leave the Jamaica scope unchanged.

~~~ini
dhcp-option=tag:lic,6,10.50.20.1
~~~

3. Run `dnsmasq --test`. If the syntax check fails, correct the error before restarting.
4. Run `rc-service dnsmasq restart` and then `rc-service dnsmasq status`. Expect a status of `started`. If startup fails, restore the known-good configuration, test it and restart the service. Escalate if it remains unavailable.

## Verify from the affected workstation

~~~bat
ipconfig /renew "Ethernet"
ipconfig /flushdns
ipconfig /all
nslookup portal.queensworks.test
~~~

Renewing the lease retrieves DHCP settings. Flushing the cache clears saved DNS answers. Use the adapter name shown by Windows if it differs from Ethernet.

- Confirm that the DNS server is 10.50.20.1.
- Confirm that the default lookup returns 10.50.10.10 without specifying a server.
- Open [QueensWorks Employee Portal](http://portal.queensworks.test) inside the lab and verify that the page identifies QW-WEB01.
- Record the before-and-after DNS settings and portal test in Jira.

## Keep external timeouts separate

After the fix, the LIC client resolved www.microsoft.com, but Edge still timed out. DNS resolution alone did not establish an HTTPS connection. Keep QW-4, QW-5 and QW-7 open for separate investigation. The available evidence does not confirm a NAT fault.

## References

- [Microsoft Learn – ipconfig](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/ipconfig)
- [dnsmasq manual – DHCP options and syntax testing](https://thekelleys.org.uk/dnsmasq/docs/dnsmasq-man.html)
