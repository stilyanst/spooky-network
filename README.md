# Spooky network
- By Stilyan Staykov

## What it can do so far

Discovery: send an ARP sweep across a subnet (given as an IP and mask) and list
every device that answers, with its IP and MAC.

ARP poisoning: send forged ARP replies so chosen victims map an IP you pick to
your MAC. You can target a single
host or several at once. Targeting many just means telling all of them the same thing
("the server is at my MAC"). It does not yet forge a different
identity per victim.

Demo: Isolated Docker network with victims, servers and devices that showcases the capabilities
of the project so far. Please reference the corresponding section of more info.

DNS Spoofing:
### In-LAN DNS server
```mermaid
sequenceDiagram
    participant V as Victim
    participant A as Attacker (MitM)
    participant D as In-LAN Destination

    V->>A: Network packet
    A->>A: Inspect packet

    alt DNS request matches spoofing rules
        A-->>V: Spoofed DNS response (impersonate DNS server)
    else Does not match spoofing rules
        A->>D: Forward original packet (source IP = Victim)
        D-->>V: Return response directly
    end
```
In the in-LAN architecture, the attacker intercepts traffic between the victim and another device on the local network through ARP poisoning. ARP poisoning manipulates the relationship between IP addresses and MAC addresses, causing selected traffic to be delivered to the attacker's network interface instead of directly to its intended recipient.

After receiving an intercepted frame, the attacker can inspect the Ethernet, IP and transport-layer headers. This provides enough information to identify the packet's source and destination addresses, protocol and port numbers. Since the tool only needs to identify DNS requests and compare them against its spoofing rules, it does not need to interpret the application-layer contents of unrelated traffic.

When an intercepted packet is identified as a DNS request matching the configured rules, the attacker creates a forged DNS response. To impersonate the expected DNS server, the response uses that server's IP address as its source IP address. The response is then delivered to the victim as though it originated from the legitimate DNS server.

For packets that do not match the spoofing rules, the attacker forwards the original packet towards its intended in-LAN destination without changing its application-layer contents. The victim's source IP address is retained, allowing the destination to recognise the victim as the original sender. The destination can then send its response back to the victim through the local network.

The important point is that forwarding does not require the attacker to understand the application-layer protocol. The attacker can operate on the packet headers and forward the original payload without interpreting it. Application-layer inspection is only necessary if the tool needs to understand or modify application data.

This architecture therefore separates packet inspection from application-layer processing: the attacker examines the information required for classification, selectively generates forged DNS responses, and forwards unrelated traffic without modifying its contents.

### Out-LAN DNS server
```mermaid
sequenceDiagram
    participant V as Victim
    participant A as Attacker (MitM)
    participant G as Gateway
    participant D as External DNS / Destination

    V->>A: Network packet
    A->>A: Inspect packet

    alt DNS request matches spoofing rules
        A-->>V: Spoofed DNS response (impersonate DNS server)
    else Does not match spoofing rules
        A->>G: Forward packet (source IP = Victim)
        G->>D: Route packet to destination
        D-->>G: Return response
        G-->>V: Deliver response directly
    end
```
In the out-of-LAN architecture, the attacker is positioned between the victim and the gateway using ARP poisoning. ARP poisoning works at the Data Link Layer (Layer 2) by manipulating the victim's ARP cache, causing the victim to associate the gateway's IP address with the attacker's MAC address. Consequently, Ethernet frames intended for the gateway are delivered to the attacker first.

Once the attacker receives these frames, they can inspect their contents, including the network-layer IP header and transport-layer information such as TCP or UDP ports. This is sufficient for the tool's packet-classification process because it only needs to determine whether a packet is a DNS request, based on its destination port and DNS request indicator, and whether it matches the configured spoofing rules. The tool does not need to understand or modify the application-layer contents of ordinary packets.

If a packet is a DNS request that matches the spoofing rules, the attacker generates a forged DNS response. The response is constructed to appear as though it came from the expected DNS server, including using the expected DNS server IP address as its source IP address. This allows the victim to associate the response with its original DNS query.

If the packet does not match the spoofing rules, it is forwarded towards the gateway rather than being modified at the application layer. The original victim source IP address is preserved so that the destination can identify the victim as the communicating host. The gateway then routes the packet towards its intended destination. Responses can subsequently return to the victim through the normal network path, depending on the routing and network configuration.

Therefore, the attacker does not need to interpret the application-layer contents of every packet. The tool only needs to inspect the relevant headers to classify traffic, selectively generate forged DNS responses, and leave unrelated traffic unchanged.


### SSL Strip
Here is how I plan to make the SSL strip work if server is inLAN:
```mermaid
sequenceDiagram
    participant V as Victim
    participant A as Attacker (Kali)
    participant S as Local Server

    A -->> V: ARP spoofing (impersonate Server)
    A -->> S: ARP spoofing (impersonate Victim)

    V ->> A: HTTP request
    A ->> S: Forward request
    S ->> A: HTTP response
    A ->> V: Forward responsemermaid
```
Here is how I plan to make the SSL strip work if server is outLAN:

```mermaid
sequenceDiagram
    participant V as Victim
    participant A as Attacker (MitM)
    participant G as Gateway
    participant S as Server

    A -->> V: ARP poisoning (impersonate Gateway)
    A -->> G: ARP poisoning (impersonate Victim)

    V ->> A: HTTP request
    A ->> G: Forward HTTP request
    G ->> S: Forward request
    S ->> G: HTTPS response / redirect
    G ->> A: HTTPS response
    A ->> A: Maintain HTTPS connection to Server
    A ->> V: HTTP response (downgraded)

    V ->> A: HTTP data
    A ->> A: Can inspect or modify unencrypted data
    A ->> S: Forward data over HTTPS

    
```


## How to run
> Note, the logger uses UTC time exlicitly and intentionaly. The log time may differ from your local time.

To run w/o Docker:
```bash
python3 main.py
```
To run with Docker:
```bash
docker build -t spooky_network .

docker run --rm -it \
    --network host \
    --cap-add NET_RAW \
    --cap-add NET_ADMIN \
    spooky_network
```

Note that `--network host` puts the tool on your real LAN so only use it on a
network that you actually want to attack (and you are allowed to).
**To test or demo without breaking your LAN, use the lab below.**

## Lab

The lab/ directory creates an isolated Docker network with dummy devices, so
you can run discovery and poisoning without touching a real network:

```bash
cd lab
./demo arp single   # poison one target
./demo arp many     # poison several targets at once
./demo arp down     # clean up

./demo dns inlan    # hijack a domain by impersonating an in-LAN DNS server
./demo dns outlan   # same, but the DNS server is off-segment: impersonate the gateway and forward
./demo dns down     # clean up
```

See lab/README.md for the network layout, the interactive walkthrough, and how
to add more attacks.


How I look working on the tool:


⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣾⣿⣿⣿⣿⣶⣦⣤⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠉⠛⠿⢿⣿⣿⣿⣿⣷⣦⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣤⣶⣶⣿⣶⣭⣿⣿⣿⣿⣿⣿⣶⣷⣶⣶⣶⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣴⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡛⠛⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣼⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠸⣿⣿⡿⣫⣿⣿⣿⣿⣿⣿⣿⠿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢰⣿⣿⡿⡟⠋⣩⠎⣆⠳⡌⢿⣿⣿⣿⣿⡝⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠛⠋⠀⢀⣔⢣⡙⢤⠓⡬⣹⠹⣿⣿⣿⣿⠈⠛⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣴⣾⢟⡻⡘⢦⡙⠴⡇⠀⠙⠿⠿⠏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⣾⡿⢭⣶⣥⡙⢢⡙⢼⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣴⣶⣶⣦⣄⣸⣠⡿⠋⠀⢀⣤⣌⢻⢣⠜⣹⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⣱⠋⠀⢰⣯⣿⠋⠀⠀⠀⣿⣾⣿⢾⣧⢋⡏⠀⣀⡤⢄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢯⠀⠀⠈⠙⣻⠀⠀⠀⠀⠈⠉⢁⣼⢣⢎⣧⢺⣵⡞⢣⠳⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠑⢒⡶⣚⣭⠷⣄⣀⣀⣀⡤⣞⣥⣫⢒⡭⣻⣻⢇⣳⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣠⢤⠴⡲⢖⡺⢱⠩⢎⡜⢆⢣⣓⡼⠛⠉⣾⡥⢣⡞⠴⠵⠛⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⢖⠯⡘⢎⣱⣑⣮⠴⠷⡛⣖⣸⣬⠚⢱⠇⠀⢸⣿⣇⢣⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⠺⣡⡾⠜⠻⠝⠉⢠⢇⣏⢶⡽⠚⠉⠀⠀⢘⣀⡤⣿⣿⡔⢣⠺⣄⠀⠀⠀⠀⣀⣀⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠠⠿⠒⠋⠁⠀⠀⠀⠀⠘⠞⠛⢸⢑⣀⣤⠴⠖⠚⠉⠁⢹⣟⠱⣊⢆⡛⠖⡦⢤⢤⠿⣿⣿⣦⢄⢀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⡴⠚⢹⠃⠀⣀⣀⣠⠤⣖⠻⡌⠳⡌⢦⡙⡜⡌⢇⠎⡜⣿⣿⣿⡄⠑⣄⠉⠒⠤⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣤⡶⢾⡺⡝⢭⠫⡝⣡⠓⣌⠳⣌⠱⣌⣳⠼⠦⠕⠚⠚⠚⣷⣾⣿⣿⣿⣷⠀⠈⢧⠀⠀⠈⠑⢄⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⣳⢫⠗⡱⢜⢢⠓⡬⢡⣋⡴⠗⠚⠉⠁⠀⠀⠀⠀⠀⠀⡴⠉⢻⣿⣿⣿⣿⡆⠀⠈⢣⠀⠀⠀⠀⠑⡄⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢰⢣⢃⠞⡱⢊⣦⠽⠖⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⠁⠀⢸⣿⣿⣿⣿⣇⠀⠀⠈⣆⠀⠀⠀⠀⠈⢆⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠸⢇⣎⠼⠓⠉⠀⢠⢷⣖⠦⡤⢤⠤⣤⡀⠀⠀⠀⠀⠀⣈⣳⡀⣼⣿⣿⣿⣿⣿⠀⢀⠔⠁⠀⠀⠀⠀⠀⠈⢆⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣠⣏⣯⡟⠶⢭⣊⣵⢢⠹⡆⠀⠀⠀⢸⠀⠀⠀⣿⣿⣿⣿⣿⣿⠀⠉⠒⠒⡄⠀⠀⠀⠀⠀⠘⡄⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣰⢿⣯⠹⣍⠣⡜⡤⢛⣆⠀⠀⠀⡯⣑⢳⠀⠀⠀⢨⡇⠀⠀⣿⣿⣿⣿⣿⣿⠂⠀⠀⢸⠃⡇⠀⠀⢰⠀⠀⢱⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⡼⢓⣬⠏⡟⡍⢯⣏⠹⣧⡘⣧⣀⣀⡷⢡⢻⡄⠀⢀⡆⢧⠀⢸⣿⣿⣿⣿⣿⣿⡁⠀⠀⢸⢰⠁⠀⠀⠘⡆⠀⠈⡇⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠠⣿⣴⡷⢯⠤⡿⣬⢿⣰⢻⡿⡴⣡⠳⣼⢇⠣⡾⠀⠀⡜⠀⢸⠀⣸⣿⣿⣿⣿⣿⣿⡄⠀⠀⡾⢸⠀⠀⠀⠐⡃⠀⠀⢱⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⠞⣱⣻⣻⡺⢵⢦⣑⡎⣍⢛⠿⢷⡡⡓⢼⡏⣼⠇⠀⡼⠀⠀⢸⢀⣿⣿⣿⣿⣿⣿⣿⡆⠀⠀⡇⡇⠀⠀⠀⠀⡇⠀⠀⠘⡄⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡍⣾⠛⣇⠲⣙⠾⡜⠬⣏⡷⢫⣞⡰⢛⡍⢺⠱⡞⠀⡼⠁⠀⠀⢸⢸⣿⣿⣿⣿⣿⣿⣿⡆⠀⢰⢱⠇⠀⠀⠀⠀⡇⠀⠀⠀⡇⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⢰⠙⡆⢹⢣⡜⢸⡌⢳⢸⡇⡏⣾⢱⢩⡜⢡⢻⠃⣼⠁⠀⠀⢠⠃⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⡜⢸⠀⠀⠀⠀⠐⠃⠀⠀⠀⢰⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⢎⡱⣙⠻⣄⢣⠳⣜⢢⢃⠞⡌⣟⡇⢮⠰⣋⢼⣰⠃⠀⠀⢀⠏⣼⣿⣿⣿⣿⣿⣿⣿⣿⡁⢀⡇⡏⠀⠀⠀⠀⢸⠃⠀⠀⠀⢸⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢦⡳⢌⠦⡙⡜⢮⡎⣜⣸⢏⡏⣆⠳⣌⢻⠁⠀⠀⢀⠎⢠⣿⣿⣿⣿⣿⣿⣿⣿⣿⠁⣸⣰⡁⠀⠀⠀⠀⢸⠀⠀⠀⠀⠈⡀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢮⡒⢭⡘⢦⢹⠦⡇⠸⡗⣌⠳⣌⠹⢦⡤⠤⠞⢀⣾⣿⣿⣿⣿⣿⣿⣿⣿⠿⠙⢤⠀⠀⠀⠀⠀⠀⣸⠀⠀⠀⠀⠀⡇
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠦⣙⠆⣏⠚⢧⠀⠚⠚⠓⣞⠓⢾⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠱⠀⠀⠀⠀⠀⡇⠀⠀⠀⠀⠀⡇
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⡩⣓⢯⡲⠀⠀⠀⠀⠸⠀⢸⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⠴⠃⠀⠀⠀⠀⠀⡇
⡀⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡇⢯⠱⡇⠀⠀⠀⠀⠀⠀⢘⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⠠⠤⠔⠒⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⡁
