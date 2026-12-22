# Why the portal recovered while web requests still timed out

[Project overview](../README.md) · QW-2 through QW-7 · December 22, 2026

## Isolate the failure

I compared the same hostname across both sites and then changed only the resolver for a single query. The table summarizes the recorded terminal and browser results.

| Test | Observed result | Interpretation |
| --- | --- | --- |
| Jamaica default lookup | 10.50.10.1 returned 10.50.10.10 and the portal loaded | The server could serve requests from Jamaica. |
| LIC default lookup | 10.50.20.254 timed out | The configured resolver did not reply. |
| LIC direct lookup | 10.50.20.1 returned 10.50.10.10 | The expected site resolver knew the record. |

~~~bat
nslookup portal.queensworks.test
nslookup portal.queensworks.test 10.50.20.1
~~~

## Change one setting

The difference between the faulty and healthy dnsmasq configurations was the DNS address advertised to LIC clients. This excerpt shows the correction.

~~~diff
-dhcp-option=tag:lic,6,10.50.20.254
+dhcp-option=tag:lic,6,10.50.20.1
~~~

The default gateway already matched the healthy configuration. I left it unchanged. The dnsmasq syntax check passed and the service reported that it had started after restart.

## Verify from LIC

The client at 10.50.20.150 listed 10.50.20.1 as its DNS server. The default query returned 10.50.10.10 and the portal displayed QW-WEB01. These results supported closing QW-2, QW-3 and QW-6.

A public lookup for www.microsoft.com returned addresses, but Edge displayed `ERR_TIMED_OUT`. IPv4 forwarding was enabled on the router. Neither that setting nor the VirtualBox NAT adapter proves that client traffic reached the public site.

**Next diagnostic step** — Compare TCP 443 connectivity from both offices to the same destination. Record the resolved address and result at each site before changing gateway settings. This test remained pending at export.

[DNS repair guide](knowledge-base/KB-002-DHCP-DNS-Troubleshooting.md) · [Handoff and closure checks](knowledge-base/KB-003-Network-Incident-Investigation.md)
