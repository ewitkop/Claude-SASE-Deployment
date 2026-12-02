import base64, uuid, sys, json
from xml.sax.saxutils import quoteattr as qa
out = sys.argv[1]
U = lambda s: str(uuid.uuid5(uuid.NAMESPACE_DNS, "sase-lab-"+s))

VQ = "-machine type=pc,accel=kvm -cpu host -serial mon:stdio -nographic -no-user-config -nodefaults -rtc base=utc"
WQ = ("-machine type=pc,accel=kvm -cpu host,+pcid,+kvm_pv_unhalt,+kvm_pv_eoi,hv_spinlocks=0x1fff,hv_vapic,hv_time,"
      "hv_reset,hv_vpindex,hv_runtime,hv_relaxed,hv_synic,hv_stimer -vga std -usbdevice tablet -boot order=cd")
LQ = "-machine type=pc,accel=kvm -vga virtio -usbdevice tablet -boot order=cd"

# networks: id, name, type, left, top
NETS = [
 (1, "SSE-GW-Versa-Lab-Network", "pnet0", 900, 80),   # 10.73.108.0/24, bridged to EVE mgmt
 (2, "Southbound", "bridge", 920, 445),               # 192.168.1.0/24
 (3, "MPLS", "bridge", 800, 615),                     # 192.168.20.0/24
 (4, "Internet", "bridge", 995, 610),                 # 192.168.10.0/24
 (5, "Seattle-SW", "bridge", 490, 855),               # 192.168.100.0/24
 (6, "Boston-SW", "bridge", 1418, 858),               # 192.168.200.0/24
]
N = {n[1]: n[0] for n in NETS}
VF = ["eth-0/0","vni-0/0","vni-0/1","vni-0/2","vni-0/3","vni-0/4"]
# id, name, template, image, console, cpu, ram, eth, icon, left, top, qemu, {ifindex: (ifname, net)}
NODES = [
 (1,"Concerto","versadir","versadir-concerto-13-1-1","telnet",4,16384,2,"Desktop.png",712,270,VQ,
    {0:("eth0","SSE-GW-Versa-Lab-Network"),1:("eth1","Southbound")}),
 (2,"vDirector","versadir","versadir-23.1-2","telnet",4,16384,2,"Desktop.png",1130,265,VQ,
    {0:("eth0","SSE-GW-Versa-Lab-Network"),1:("eth1","Southbound")}),
 (3,"vAnalytics","versaana","versaana-23.1.2","telnet",4,16384,2,"Server.png",1297,262,VQ,
    {0:("eth0","SSE-GW-Versa-Lab-Network"),1:("eth1","Southbound")}),
 (4,"Controller-1","versafvnf","versafvnf-23.1.2","telnet",4,8192,6,"Router.png",1493,258,VQ,
    {0:("eth-0/0","SSE-GW-Versa-Lab-Network"),1:("vni-0/0","Internet"),2:("vni-0/1","MPLS"),3:("vni-0/2","Southbound")}),
 (5,"Seattle-1","versafvnf","versafvnf-23.1.2","telnet",2,8192,6,"Router.png",643,850,VQ,
    {0:("eth-0/0","SSE-GW-Versa-Lab-Network"),1:("vni-0/0","Internet"),2:("vni-0/1","MPLS"),3:("vni-0/2","Seattle-SW"),4:("vni-0/3","SSE-GW-Versa-Lab-Network")}),
 (6,"Boston-1","versafvnf","versafvnf-23.1.2","telnet",2,8192,6,"Router.png",1255,850,VQ,
    {0:("eth-0/0","SSE-GW-Versa-Lab-Network"),1:("vni-0/0","Internet"),2:("vni-0/1","MPLS"),3:("vni-0/2","Boston-SW"),4:("vni-0/3","SSE-GW-Versa-Lab-Network")}),
 (7,"Linux","linux","linux-REPLACE-ME","vnc",1,2048,1,"Linux.png",360,845,LQ,{0:("e0","Seattle-SW")}),
 (8,"Win","win","win-10x64-PRO-REPLACE-ME","vnc",2,4096,1,"Desktop.png",760,55,WQ,{0:("e0","SSE-GW-Versa-Lab-Network")}),
 (9,"Winserver","winserver","winserver-REPLACE-ME","vnc",2,8192,1,"Server.png",1365,105,WQ,{0:("e0","SSE-GW-Versa-Lab-Network")}),
 (10,"Win-2","win","win-10x64-PRO-REPLACE-ME","vnc",2,4096,1,"Desktop.png",1700,65,WQ,{0:("e0","SSE-GW-Versa-Lab-Network")}),
]

def shape(i, l, t, w, h, fill):
    html = (f'<div id="customShape{i}" class="customShape customShape{i} context-menu" data-type="square" '
            f'data-left="{l}" data-top="{t}" style="display: inline; position: absolute; left: {l}px; top: {t}px; '
            f'cursor: move; z-index: 1001;" width="{w}px" height="{h}px"><svg width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" rx="20" ry="20" fill="{fill}" stroke-width="1" stroke="#000000" '
            f'style="stroke-width:1;fill:{fill};stroke:#000000"></rect></svg></div>')
    return (i, f"square{i}", "square", html)
def text(i, l, t, s, size):
    html = (f'<div id="customText{i}" class="customShape customText context-menu" data-type="text" '
            f'data-left="{l}" data-top="{t}" style="display: inline; position: absolute; left: {l}px; top: {t}px; '
            f'cursor: move; z-index: 1002;"><p align="left" style="vertical-align: top; color: rgb(0, 0, 0); '
            f'background-color: rgba(255, 255, 255, 0); font-size: {size}px; font-weight: normal;">{s}</p></div>')
    return (i, f"txt{i}", "text", html)

OBJ = [
 shape(1, 262, 193, 533, 340, "#e1e18f"),   # Concerto zone (yellow)
 shape(2, 1077, 197, 533, 340, "#eac196"),  # head-end zone (orange)
 shape(3, 258, 715, 532, 340, "#9d9de6"),   # WEST (purple)
 shape(4, 1083, 710, 532, 340, "#b4e1e1"),  # EAST (teal)
 text(5, 410, 40, "SASE lab", 64),
 text(6, 460, 660, "WEST", 40),
 text(7, 1298, 660, "EAST", 40),
 text(8, 1395, 52, "10.73.108.230-240", 18),
 text(9, 888, 518, "192.168.1.0/24", 18),
 text(10, 788, 594, "192.168.20.0/24", 18),
 text(11, 998, 594, "192.168.10.0/24", 18),
 text(12, 460, 922, "192.168.100.1/24", 18),
 text(13, 1298, 930, "192.168.200.1/24", 18),
 text(14, 630, 626, "10.73.108.234", 18),
 text(15, 1168, 632, "10.73.108.235", 18),
]

L = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
     f'<lab name="SASE-lab" id="{U("lab")}" version="1" scripttimeout="300" lock="0" author="">',
     '  <description>Versa SASE dual-gateway lab: Concerto, Director, Analytics, Controller-1, WEST (Seattle-1) and EAST (Boston-1) FlexVNF gateways over MPLS and Internet.</description>',
     '  <topology>', '    <nodes>']
for (i,name,tpl,img,con,cpu,ram,eth,icon,l,t,q,ifs) in NODES:
    L.append(f'      <node id="{i}" name={qa(name)} type="qemu" template="{tpl}" image="{img}" console="{con}" cpu="{cpu}" '
             f'cpulimit="0" ram="{ram}" ethernet="{eth}" uuid="{U(name)}" qemu_options={qa(q)} qemu_version="" '
             f'qemu_arch="x86_64" delay="0" icon="{icon}" left="{l}" top="{t}" config="0">')
    for k in sorted(ifs):
        ifn, net = ifs[k]
        L.append(f'        <interface id="{k}" name="{ifn}" type="ethernet" network_id="{N[net]}"/>')
    L.append('      </node>')
L += ['    </nodes>', '    <networks>']
for (i,name,typ,l,t) in NETS:
    L.append(f'      <network id="{i}" type="{typ}" name="{name}" left="{l}" top="{t}" visibility="1"/>')
L += ['    </networks>', '  </topology>', '  <objects>', '    <textobjects>']
for (i,name,typ,html) in OBJ:
    L.append(f'      <textobject id="{i}" name="{name}" type="{typ}"><data>{base64.b64encode(html.encode()).decode()}</data></textobject>')
L += ['    </textobjects>', '  </objects>', '</lab>', '']
open(out,"w").write("\n".join(L))
json.dump({"nets":NETS,"nodes":[n[:11]+(n[12],) for n in NODES]}, open(out+".json","w"))
