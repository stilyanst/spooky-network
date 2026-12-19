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
