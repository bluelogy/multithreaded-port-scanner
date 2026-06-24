# Multi-Threaded Network Port Scanner

A Python port scanner that demonstrates threading and concurrency concepts by comparing sequential vs. multi-threaded TCP port scanning performance.

## What It Does

- Scans TCP ports on a target host to find open ones
- Supports two modes: **sequential** (one port at a time) and **threaded** (one thread per port)
- Includes a **comparison mode** that runs both and prints a side-by-side performance report
- Resolves hostnames to IPs automatically
- Accepts flexible port specifications: single ports (`80`), ranges (`1-100`), and lists (`80,443,8080`)

## How Multithreading Is Used

Port scanning is an **I/O-bound** task - each connection attempt blocks for up to 1 second waiting for a timeout. The threaded mode creates one thread per port so that all connection attempts run concurrently, collapsing the total wait time from the **sum** of all timeouts to roughly the **duration of a single timeout**.

Key threading primitives used:

| Primitive             | Where                              | Purpose                                                        |
|-----------------------|------------------------------------|----------------------------------------------------------------|
| `threading.Thread`    | `scan_threaded()`                  | One thread per port, each calling `scan_port()`                |
| `threading.Lock`      | `scan_port()` critical section     | Protects `self.open_ports` list from concurrent append races   |
| `Thread.start()`      | Thread creation loop               | Launches each thread (returns immediately)                     |
| `Thread.join()`       | Completion loop                    | Blocks the main thread until all threads finish               |

The mutex lock wraps the `self.open_ports.append(port)` call - without it, two threads could overwrite each other's results (a classic **race condition**).

## Usage

```bash
# Threaded scan (default) of ports 1-100 on localhost
python scanner.py --target localhost --ports 1-100

# Sequential scan
python scanner.py -t scanme.nmap.org -p 1-50 --mode sequential

# Compare both modes and print a performance report
python scanner.py -t localhost -p 8070-8100 --compare

# Custom timeout
python scanner.py -t 192.168.1.1 -p 1-1000 --timeout 0.5
```

### Arguments

| Flag          | Short | Default     | Description                                  |
|---------------|-------|-------------|----------------------------------------------|
| `--target`    | `-t`  | *(required)*| Target hostname or IP to scan                |
| `--ports`     | `-p`  | `1-100`     | Ports: `80`, `1-100`, or `80,443,8080`       |
| `--mode`      | `-m`  | `threaded`  | `sequential` or `threaded`                   |
| `--timeout`   |       | `1.0`       | Connection timeout in seconds                |
| `--compare`   |       | *(flag)*    | Run both modes and compare performance       |

## Example Output

### Single scan (threaded mode)

```
╔══════════════════════════════════════════════════════════════════╗
║                      Network Port Scanner                        ║
║                         Threaded Mode                            ║
╚══════════════════════════════════════════════════════════════════╝

Target: localhost (127.0.0.1)
Ports:  8070-8100 (31 ports)
Mode:   Threaded

Scanning...

════════════════════════════════════════════════════════════════════
                          SCAN RESULTS
════════════════════════════════════════════════════════════════════

Open Ports (3):
  Port 8080 - open
  Port 8081 - open
  Port 8082 - open

Scan Statistics:
  Total ports scanned: 31
  Open ports:          3
  Closed ports:        28
  Scan time:           1.02 seconds
  Ports per second:    30.49

════════════════════════════════════════════════════════════════════
```

### Comparison mode (31 ports, localhost)

```
                      Sequential        Threaded
                      ------------   ------------
Time:                     28.30s          1.02s
Open Ports Found:             3              3
Ports/Second:              1.10          30.49

Speedup: 27.7x faster with threading!
```

## Requirements

- **Python 3.7+**
- No external libraries required - uses only the Python standard library (`socket`, `threading`, `argparse`, `typing`)

## Concepts Demonstrated

This project was built to demonstrate operating system threading concepts:

- **Thread creation & lifecycle** - `threading.Thread()`, `start()`, `join()`
- **Mutex / critical sections** - `threading.Lock()` protects shared data
- **Race conditions** - what happens without the lock
- **I/O-bound vs. CPU-bound** - why threading is effective for network I/O
