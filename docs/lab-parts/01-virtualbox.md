# Part 1 | Build the two-site VirtualBox network

[Lab overview](../../README.md#lab-parts) · 1 of 5

I built two office networks so I could compare a working workstation with one reporting a problem. The employee portal lives in Jamaica. A client in Long Island City (LIC) has to cross the router to reach it.

![VirtualBox connections and IP addresses](../queensworks-network.svg)

## 1. Create the four machines

In Oracle VirtualBox, create each guest with **New**, select its installation media and set the memory and processors under **System**. I kept the virtual machines and installation images in separate folders. These are the settings from my saved machines.

| Machine | Role | RAM | vCPUs |
| --- | --- | ---: | ---: |
| QW-RTR01 | Linux router, DNS and DHCP | 512 MB | 1 |
| QW-WEB01 | Linux employee portal | 512 MB | 1 |
| QW-JAM-PC01 | Jamaica Windows 11 client | 4 GB | 2 |
| QW-LIC-PC01 | LIC Windows 11 client | 4 GB | 2 |

<details>
<summary>Router resources and installation media before connecting the offices</summary>

I attached the Alpine Linux image to QW-RTR01. The Oracle Linux label identifies the VirtualBox profile. The optical drive shows the installer I used.

![Router VM with 512 MB RAM and Alpine installation media](../evidence/router-vm.webp)

</details>

## 2. Connect the adapters

With each VM powered off, open **Settings → Network**. Enable the adapters below. For each **Internal Network** adapter, enter the exact network name. A matching name puts the adapters on the same virtual network.

| Machine | Adapter 1 | Adapter 2 | Adapter 3 |
| --- | --- | --- | --- |
| QW-RTR01 | NAT | QW-Jamaica | QW-LIC |
| QW-WEB01 | QW-Jamaica | Off | Off |
| QW-JAM-PC01 | QW-Jamaica | Off | Off |
| QW-LIC-PC01 | QW-LIC | Off | Off |

In the finished network, only the router uses the VirtualBox NAT adapter. A second NAT adapter on a workstation would give it another path that could bypass the network under test.

I checked the network names and the virtual cable on each router adapter before assigning addresses.

| Adapter 2 · Jamaica | Adapter 3 · LIC |
| --- | --- |
| ![Adapter 2 connected to QW-Jamaica](../evidence/jamaica-adapter.webp) | ![Adapter 3 connected to QW-LIC](../evidence/lic-adapter.webp) |

## 3. Assign router addresses

Boot the router and match the interface names to the adapters. I used DHCP on eth0 and static addresses on the internal interfaces. The first configuration used an overly broad /8 mask. I corrected both office interfaces to /24 so the router could distinguish the two networks.

| Interface | Address in the lab | Purpose |
| --- | --- | --- |
| eth0 | 10.0.2.15/24 | Upstream gateway 10.0.2.2 |
| eth1 | 10.50.10.1/24 | Jamaica gateway |
| eth2 | 10.50.20.1/24 | LIC gateway |

## 4. Check forwarding and routes

Enable IPv4 forwarding on the router. Check the running state and routing table from its console.

~~~sh
cat /proc/sys/net/ipv4/ip_forward
ip route
~~~

I repeated these checks during the later connectivity investigation. The router could list its routes, but neither firewall command was available to inspect NAT rules.

![IPv4 forwarding enabled and separate routes for both office subnets](../evidence/routing.png)

**Checkpoint** — The first command returned `1`. The route table showed the default route through 10.0.2.2 and dedicated routes to 10.50.10.0/24 on eth1 and 10.50.20.0/24 on eth2. The next part tests the complete path with the portal.

---

[Part 2 · Configure DHCP, DNS and the employee portal](02-network-services.md)
