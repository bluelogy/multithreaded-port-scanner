#!/usr/bin/env python3
"""
Multi-Threaded Network Port Scanner
====================================
Demonstrates threading concepts through network port scanning.

OS Concepts Demonstrated:
- Thread creation and management
- Thread joining (waiting for completion)
- Mutex/Lock for thread-safe shared data access
- Performance comparison: sequential vs concurrent

Textbook Reference: Silberschatz Chapter 4 (Threads & Concurrency)

STUDENT TASK: Complete the 4 TODO items marked below.
              Read the code carefully to understand how it works!
"""

import socket
import threading
import time
import argparse
from typing import List, Tuple


class PortScanner:
    """
    A network port scanner with sequential and threaded modes.
    
    CONCEPT: Why Threading for Port Scanning?
    - Network I/O is slow (connection timeouts ~1 second)
    - While waiting for one port, we could be checking others
    - Threads allow concurrent connection attempts
    """
    
    def __init__(self, target: str, timeout: float = 1.0):
        """
        Initialize the scanner.
        
        Args:
            target: Hostname or IP to scan
            timeout: Connection timeout in seconds
        """
        self.target = target
        self.timeout = timeout
        
        # Resolve hostname to IP
        try:
            self.ip = socket.gethostbyname(target)
        except socket.gaierror:
            raise ValueError(f"Could not resolve host '{target}'")
        
        # ============================================================
        # SHARED DATA - Multiple threads will write to this list
        # ============================================================
        self.open_ports: List[int] = []
        
        # ============================================================
        # MUTEX LOCK - Protects access to shared data
        # ============================================================
        # Why do we need this?
        # Without it, two threads might try to append at the same time,
        # causing data corruption or lost results.
        self.lock = threading.Lock()
        
        # Statistics
        self.ports_scanned = 0
    
    def _is_port_open(self, port: int) -> bool:
        """
        Check if a single port is open using TCP connection.
        
        This tries to establish a TCP connection:
        - Success = port is open (service listening)
        - Failure = port is closed or filtered
        
        Args:
            port: Port number to check (1-65535)
            
        Returns:
            True if port is open, False otherwise
        """
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        
        try:
            # Try to connect - this is the slow part!
            result = sock.connect_ex((self.ip, port))
            sock.close()
            return result == 0  # 0 = success = port open
        except socket.error:
            return False
    
    def scan_port(self, port: int, verbose: bool = False) -> None:
        """
        Scan a single port and add to results if open.
        
        This method is called by each thread. Multiple threads
        will call this simultaneously with different port numbers.
        
        Args:
            port: Port number to scan
            verbose: Print status for each port
        """
        is_open = self._is_port_open(port)
        
        if verbose:
            status = "OPEN" if is_open else "closed"
            print(f"  [{port}] {status}")
        
        if is_open:
            # ============================================================
            # CRITICAL SECTION - Accessing shared data (self.open_ports)
            # ============================================================
            # Multiple threads might try to append at the same time!
            # We MUST use the lock to prevent race conditions.
            #
            # Pattern:
            #   1. Acquire lock (only one thread can hold it)
            #   2. Modify shared data
            #   3. Release lock (let other threads proceed)
            
            # ============================================================
            # TODO 1: Acquire the lock before modifying shared data
            # ============================================================
            # Hint: Use self.lock.acquire()
            # This ensures only this thread can access open_ports
            #
            # Write ONE line of code below:
            
            self.lock.acquire()
            
            # Now safe to modify shared data
            self.open_ports.append(port)
            
            # ============================================================
            # TODO 2: Release the lock after modifying shared data
            # ============================================================
            # Hint: Use self.lock.release()
            # This allows other threads to access open_ports
            #
            # Write ONE line of code below:
            
            self.lock.release()
    
    def scan_sequential(self, ports: List[int], verbose: bool = True) -> float:
        """
        Scan ports one at a time (sequential/single-threaded).
        
        This is the SLOW way - we wait for each port before
        trying the next one.
        
        Args:
            ports: List of ports to scan
            verbose: Print progress
            
        Returns:
            Time taken in seconds
        """
        self.open_ports = []  # Reset results
        start_time = time.time()
        
        if verbose:
            print("Scanning...")
        
        for port in ports:
            self.scan_port(port, verbose)
        
        elapsed = time.time() - start_time
        self.ports_scanned = len(ports)
        return elapsed
    
    def scan_threaded(self, ports: List[int], verbose: bool = True) -> float:
        """
        Scan ports using multiple threads (concurrent).
        
        This is the FAST way - multiple ports checked simultaneously.
        
        CONCEPT: Thread Workflow
        1. Create a thread for each port
        2. Start all threads (they begin executing)
        3. Join all threads (wait for them to finish)
        4. Results are collected in self.open_ports
        
        Args:
            ports: List of ports to scan
            verbose: Print progress
            
        Returns:
            Time taken in seconds
        """
        self.open_ports = []  # Reset results
        threads: List[threading.Thread] = []
        start_time = time.time()
        
        if verbose:
            print("Scanning...")
        
        # ============================================================
        # PHASE 1: Create and start all threads
        # ============================================================
        for port in ports:
            
            # ============================================================
            # TODO 3: Create a thread that will scan this port
            # ============================================================
            # Hint: threading.Thread(target=function, args=(arg1, arg2, ...))
            #
            # - target: the function to run (self.scan_port)
            # - args: tuple of arguments to pass (port, verbose)
            #
            # Write ONE line of code below:
            # t = threading.Thread(target=???, args=(???, ???))
            
            t = threading.Thread(target=self.scan_port, args=(port, verbose))
            
            t.start()  # Begin thread execution
            threads.append(t)  # Keep track of thread
        
        # ============================================================
        # PHASE 2: Wait for all threads to complete
        # ============================================================
        # Why do we need to join?
        # Without joining, we might print results before threads finish!
        
        for t in threads:
            
            # ============================================================
            # TODO 4: Wait for this thread to complete
            # ============================================================
            # Hint: Use t.join()
            # This blocks until the thread finishes its work
            #
            # Write ONE line of code below:
            
            t.join()
        
        elapsed = time.time() - start_time
        self.ports_scanned = len(ports)
        return elapsed
    
    def get_results(self) -> List[int]:
        """Return sorted list of open ports"""
        return sorted(self.open_ports)
    
    def print_results(self, elapsed: float):
        """Print scan results summary"""
        print()
        print("═" * 68)
        print("SCAN RESULTS".center(68))
        print("═" * 68)
        print()
        
        open_ports = self.get_results()
        if open_ports:
            print(f"Open Ports ({len(open_ports)}):")
            for port in open_ports:
                print(f"  Port {port} - open")
        else:
            print("No open ports found.")
        
        print()
        print("Scan Statistics:")
        print(f"  Total ports scanned: {self.ports_scanned}")
        print(f"  Open ports:          {len(open_ports)}")
        print(f"  Closed ports:        {self.ports_scanned - len(open_ports)}")
        print(f"  Scan time:           {elapsed:.2f} seconds")
        if elapsed > 0:
            print(f"  Ports per second:    {self.ports_scanned / elapsed:.2f}")
        print()
        print("═" * 68)


def print_header(mode: str, num_ports: int):
    """Print scanner header"""
    print()
    print("╔" + "═" * 66 + "╗")
    print("║" + "Network Port Scanner".center(66) + "║")
    print("║" + f"{mode} Mode".center(66) + "║")
    print("╚" + "═" * 66 + "╝")
    print()


def parse_ports(port_str: str) -> List[int]:
    """Parse port specification like '80' or '1-100' or '80,443,8080'"""
    ports = []
    
    for part in port_str.split(','):
        if '-' in part:
            start, end = map(int, part.split('-'))
            if start > end:
                start, end = end, start
            ports.extend(range(start, end + 1))
        else:
            ports.append(int(part))
    
    # Validate
    for p in ports:
        if not 1 <= p <= 65535:
            raise ValueError(f"Invalid port number {p}. Must be 1-65535.")
    
    return ports


def main():
    parser = argparse.ArgumentParser(description="Multi-Threaded Port Scanner")
    parser.add_argument("--target", "-t", required=True, help="Target host to scan")
    parser.add_argument("--ports", "-p", default="1-100", help="Ports to scan (e.g., '80', '1-100', '80,443')")
    parser.add_argument("--mode", "-m", choices=["sequential", "threaded"], default="threaded",
                        help="Scan mode")
    parser.add_argument("--timeout", type=float, default=1.0, help="Connection timeout")
    parser.add_argument("--compare", action="store_true", help="Run both modes and compare")
    parser.add_argument("--debug", action="store_true", help="Enable debug output")
    
    args = parser.parse_args()
    
    try:
        ports = parse_ports(args.ports)
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    
    try:
        scanner = PortScanner(args.target, timeout=args.timeout)
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    
    if args.compare:
        # Run both modes and compare
        print()
        print("╔" + "═" * 66 + "╗")
        print("║" + "Port Scanner - Performance Comparison".center(66) + "║")
        print("╚" + "═" * 66 + "╝")
        print()
        print(f"Target: {args.target}")
        print(f"Ports:  {args.ports} ({len(ports)} ports)")
        print()
        
        # Sequential
        print("Running Sequential Scan...")
        time_seq = scanner.scan_sequential(ports, verbose=False)
        results_seq = scanner.get_results()
        print(f"  Completed in {time_seq:.2f} seconds")
        print(f"  Found {len(results_seq)} open ports")
        print()
        
        # Threaded
        print("Running Threaded Scan...")
        time_thr = scanner.scan_threaded(ports, verbose=False)
        results_thr = scanner.get_results()
        print(f"  Completed in {time_thr:.2f} seconds")
        print(f"  Found {len(results_thr)} open ports")
        print()
        
        # Comparison
        print("═" * 68)
        print("COMPARISON RESULTS".center(68))
        print("═" * 68)
        print()
        print(f"{'':22} {'Sequential':>12} {'Threaded':>12}")
        print(f"{'':22} {'-'*12} {'-'*12}")
        print(f"{'Time:':<22} {time_seq:>10.2f}s {time_thr:>10.2f}s")
        print(f"{'Open Ports Found:':<22} {len(results_seq):>12} {len(results_thr):>12}")
        if time_seq > 0 and time_thr > 0:
            print(f"{'Ports/Second:':<22} {len(ports)/time_seq:>12.2f} {len(ports)/time_thr:>12.2f}")
        print()
        
        if time_thr > 0:
            speedup = time_seq / time_thr
            print(f"Speedup: {speedup:.1f}x faster with threading!")
        print()
        print("═" * 68)
        
    else:
        # Single mode
        print_header(args.mode.title(), len(ports))
        print(f"Target: {args.target} ({scanner.ip})")
        print(f"Ports:  {args.ports} ({len(ports)} ports)")
        print(f"Mode:   {args.mode.title()}")
        print()
        
        if args.mode == "sequential":
            elapsed = scanner.scan_sequential(ports)
        else:
            elapsed = scanner.scan_threaded(ports)
        
        scanner.print_results(elapsed)
    
    return 0


if __name__ == "__main__":
    exit(main())