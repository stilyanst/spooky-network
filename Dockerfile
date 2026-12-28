FROM python:3.12-slim

# scapy needs libpcap at runtime to compile BPF filters. The DNS-spoofing path
# sniffs with a filter (sniff(filter=...)), so without this the tool crashes
# with "libpcap is not available. Cannot compile filter" inside the container.
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpcap0.8 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

# Use the no cache flag to spare some space on the image
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
