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

## 2. Validate and start dnsmasq

I ran `dnsmasq --test` before serving leases. It flagged errors on lines 6 and 9. I corrected the entries, removed the duplicate line and repeated the check until it returned `syntax check OK`.

![Configuration corrections and successful dnsmasq syntax test](../evidence/dnsmasq-check.png)

I started dnsmasq, enabled it for future boots and confirmed its running state with OpenRC.

![OpenRC adds dnsmasq to the default runlevel and reports it started](../evidence/dnsmasq-start.png)

## 3. Serve the portal and publish its name

I assigned QW-WEB01 the static address `10.50.10.10/24` on QW-Jamaica. I used a temporary NAT adapter for installation, then kept only the office adapter for testing.

<details>
<summary>Install and start the web server</summary>

I installed nginx with `apk add nginx` and confirmed version 1.30.9 with `nginx -v`. I then started the service and enabled it at boot.

![Package installation and nginx version 1.30.9](../evidence/nginx-start.png)

</details>

I created the landing page in `/var/www/queensworks` and reloaded nginx. Fetching it by IP let me verify the page content independently of DNS. The response identified QW-WEB01.

![Local HTTP request returns the employee portal HTML](../evidence/local-http.webp)

I added the portal name to `/etc/hosts` on QW-RTR01 for dnsmasq to serve. I read the file back to check the spelling and address, then restarted dnsmasq.

![Router hosts file maps portal.queensworks.test to 10.50.10.10](../evidence/hosts.png)

To send replies to LIC, QW-WEB01 needed a route off its own subnet. I set its default gateway to `10.50.10.1` and confirmed all four pings to the LIC gateway returned.

![Web server default route and successful ping to 10.50.20.1](../evidence/return-route.png)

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

A different lease within the correct pool is valid. Before introducing the fault, I confirmed LIC could reach the server by IP and resolve its name through 10.50.20.1.

![LIC reaches the Jamaica server and resolves the portal to 10.50.10.10](../evidence/lic-baseline.webp)

## 5. Preserve a recovery point

Keep a healthy configuration copy at `/etc/dnsmasq.conf.healthy`. In VirtualBox, select each VM, open **Snapshots** and take a snapshot named after the machine followed by **- Healthy Baseline**.

**Checkpoint** — Both clients displayed QW-WEB01 by hostname. The LIC test also exercised routing between the two internal networks.

---

[Part 1 · Build the two-site VirtualBox network](01-virtualbox.md) · [Part 3 · Investigate six linked Jira incidents](03-incident-response.md)
