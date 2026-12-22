# Part 2 | Configure DHCP, DNS and the employee portal

[Lab overview](../../README.md#lab-parts) · 2 of 5

I used dnsmasq on QW-RTR01 to give each workstation a local gateway and DNS resolver. I kept the portal address fixed so both sites could use the same hostname.

## 1. Configure the two address pools

Install dnsmasq on the router and edit `/etc/dnsmasq.conf`. These are the healthy scope settings reconstructed from the configuration listing and its comparison with the saved baseline.

~~~ini
interface=eth1
interface=eth2
bind-interfaces
dhcp-range=set:jam,10.50.10.100,10.50.10.199,255.255.255.0,8h
dhcp-option=tag:jam,3,10.50.10.1
dhcp-option=tag:jam,6,10.50.10.1
dhcp-range=set:lic,10.50.20.100,10.50.20.199,255.255.255.0,8h
dhcp-option=tag:lic,3,10.50.20.1
dhcp-option=tag:lic,6,10.50.20.1
~~~

The tags keep the settings separate. Option 3 supplies the gateway and option 6 supplies DNS. Both pools issue eight-hour leases.

## 2. Set up the portal

1. Assign QW-WEB01 the address `10.50.10.10/24` on QW-Jamaica. Use `10.50.10.1` as the gateway so the server can reply to LIC.
2. Serve an HTTP landing page headed **QueensWorks Employee Portal**. I included employee resources, the two locations and the server name **QW-WEB01** so I could identify the responding host.
3. Point `portal.queensworks.test` to `10.50.10.10`. One way to reproduce the recorded mapping is to add the following entry to the router's `/etc/hosts` when dnsmasq reads that file. The screenshots verify the lookup result but do not identify the original record file.

~~~text
10.50.10.10 portal.queensworks.test
~~~

## 3. Validate the service

~~~sh
dnsmasq --test
rc-service dnsmasq restart
rc-service dnsmasq status
~~~

I corrected configuration typos before restarting. Continue only after the syntax check succeeds. The final status should show `started`.

## 4. Check both Windows clients

Set Ethernet to obtain IPv4 and DNS settings automatically. Run these checks on each client, then open `http://portal.queensworks.test` in Edge.

~~~bat
ipconfig /all
nslookup portal.queensworks.test
~~~

| Client | Observed lease | Healthy gateway and DNS | Portal address |
| --- | --- | --- | --- |
| Jamaica | 10.50.10.192 | 10.50.10.1 | 10.50.10.10 |
| LIC | 10.50.20.150 | 10.50.20.1 | 10.50.10.10 |

The LIC values are from the post-repair check. A different lease within the correct pool is valid.

## 5. Preserve a recovery point

Keep a healthy configuration copy at `/etc/dnsmasq.conf.healthy`. In VirtualBox, select each VM, open **Snapshots** and take a snapshot named after the machine followed by **- Healthy Baseline**.

**Checkpoint** — Both clients displayed QW-WEB01 by hostname. The LIC test also exercised routing between the two internal networks.

---

[Part 1 · Build the two-site VirtualBox network](01-virtualbox.md) · [Part 3 · Investigate six linked Jira incidents](03-incident-response.md)
