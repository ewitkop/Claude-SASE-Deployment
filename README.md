# SASE lab: Versa dual-gateway topology (EVE-NG)

`eve-ng/SASE-lab.unl` reproduces the "SASE lab" EVE-NG canvas: the head-end (Concerto, vDirector,
vAnalytics, Controller-1), two FlexVNF SASE gateways (WEST = Seattle-1, EAST = Boston-1), the
MPLS and Internet transports, and the Windows/Linux test hosts. `eve-ng/preview.png` is a render of
the file for a quick visual check. `eve-ng/gen_unl.py` regenerates the file if you want to change it.

## Import
1. EVE-NG > Import (or copy to `/opt/unetlab/labs/`), then run
   `/opt/unetlab/wrappers/unl_wrapper -a fixpermissions`.
2. Set the image of the nodes marked `REPLACE-ME` (Linux, Win, Win-2, Winserver) to the
   image folder names on your EVE host. Versa images assume these folders:
   `versadir-concerto-13-1-1`, `versadir-23.1-2`, `versaana-23.1.2`, `versafvnf-23.1.2`.
3. `SSE-GW-Versa-Lab-Network` is a `pnet0` cloud (bridged to the EVE management network
   10.73.108.0/24). All other networks are internal EVE bridges.

## Networks
| Network | Type | Subnet | Purpose |
|---|---|---|---|
| SSE-GW-Versa-Lab-Network | pnet0 | 10.73.108.0/24 (.230-.240) | Northbound / management, AD (Winserver) |
| Southbound | bridge | 192.168.1.0/24 | Director/Analytics/Concerto to Controller |
| Internet | bridge | 192.168.10.0/24 | Internet transport |
| MPLS | bridge | 192.168.20.0/24 | MPLS transport |
| Seattle-SW | bridge | 192.168.100.0/24 | WEST LAN |
| Boston-SW | bridge | 192.168.200.0/24 | EAST LAN |

## Nodes and addressing
| Node | Image | Interface | Network | IP |
|---|---|---|---|---|
| Concerto | versadir-concerto-13-1-1 | eth0 / eth1 | Mgmt / Southbound | 10.73.108.230 / 192.168.1.230 |
| vDirector | versadir-23.1-2 | eth0 / eth1 | Mgmt / Southbound | 10.73.108.231 / 192.168.1.231 |
| vAnalytics | versaana-23.1.2 | eth0 / eth1 | Mgmt / Southbound | 10.73.108.232 / 192.168.1.232 |
| Controller-1 | versafvnf-23.1.2 | eth-0/0 | Mgmt | 10.73.108.233 |
| | | vni-0/0 | Internet | 192.168.10.233/24 |
| | | vni-0/1 | MPLS | 192.168.20.233/24 |
| | | vni-0/2 | Southbound | 192.168.1.233/24 |
| Seattle-1 (WEST) | versafvnf-23.1.2 | eth-0/0 | Mgmt | (unaddressed in plan) |
| | | vni-0/0 | Internet | 192.168.10.40/24 |
| | | vni-0/1 | MPLS | 192.168.20.40/24 |
| | | vni-0/2 | Seattle-SW (LAN) | 192.168.100.1/24 |
| | | vni-0/3 | Mgmt / AD segment | 10.73.108.234 |
| Boston-1 (EAST) | versafvnf-23.1.2 | eth-0/0 | Mgmt | (unaddressed in plan) |
| | | vni-0/0 | Internet | 192.168.10.20/24 |
| | | vni-0/1 | MPLS | 192.168.20.20/24 |
| | | vni-0/2 | Boston-SW (LAN) | 192.168.200.1/24 |
| | | vni-0/3 | Mgmt / AD segment | 10.73.108.235 |
| Winserver (AD) | winserver | e0 | Mgmt | 10.73.108.239 |
| Win, Win-2 | win-10x64-PRO | e0 | Mgmt | DHCP |
| Linux | linux | e0 | Seattle-SW | 192.168.100.x (gw .1) |

## Notes
- Controller vni-0/0 = Internet, vni-0/1 = MPLS, vni-0/2 = Southbound (confirmed).
- Both gateways have eth-0/0 and vni-0/3 on the mgmt cloud (confirmed; the PNG showed only EAST's eth-0/0).
- CPU/RAM: Director, Analytics, Concerto 4 vCPU / 16 GB; Controller 4 / 8 GB; branches 2 / 8 GB.
- The Director Cloud-Security licence is a later step (gateway deployment), not part of the topology.
