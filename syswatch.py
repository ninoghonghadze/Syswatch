#!/usr/bin/env python3
"""
SysWatch v3.1 Linux System Monitor
Author: Nino Ghonghadze
"""

import psutil
import time
import logging
import argparse
import json
import os
from pathlib import Path
from colorama import Fore, Style, init as color_init

def setup_logging(log_path: str):
    """Configure JSON structured logging."""
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        format="%(asctime)s %(message)s",
    )
def collect_metrics():
    """Collect system metrics and return as a dictionary."""
    io = psutil.net_io_counters()
    load1, load5, load15 = os.getloadavg()  # system load averages
    var_usage = psutil.disk_usage('/var').percent if os.path.exists('/var') else None
    home_usage = psutil.disk_usage(str(Path.home())).percent

    return {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage('/').percent,
        "var_usage": var_usage,
        "home_usage": home_usage,
        "load_avg_1": round(load1, 2),
        "load_avg_5": round(load5, 2),
        "load_avg_15": round(load15, 2),
        "net_sent_mb": round(io.bytes_sent / (1024 * 1024), 2),
        "net_recv_mb": round(io.bytes_recv / (1024 * 1024), 2),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
def print_colored(metrics):
    """Print metrics with color alerts."""
    cpu, mem, disk = metrics["cpu_percent"], metrics["memory_percent"], metrics["disk_percent"]
    line = (f"CPU: {cpu:.1f}% | MEM: {mem:.1f}% | "
            f"DISK: {disk:.1f}% | NET: {metrics['net_sent_mb']}MB ↑ / "
            f"{metrics['net_recv_mb']}MB ↓")

    if cpu > 80 or mem > 85:
        print(Fore.RED + line + " [HIGH LOAD]" + Style.RESET_ALL)
    elif disk > 90:
        print(Fore.YELLOW + line + " [DISK WARNING]" + Style.RESET_ALL)
    else:
        print(Fore.GREEN + line + Style.RESET_ALL)

def log_json(metrics):
    """Log metrics as JSON string."""
    logging.info(json.dumps(metrics))
def main():
    color_init(autoreset=True)

    parser = argparse.ArgumentParser(description="SysWatch – Advanced Linux System Monitor")
    parser.add_argument("--interval", type=int, default=60, help="Sampling interval in seconds")
    parser.add_argument("--log", type=str, default=str(Path.home() / "syswatch.log"),
                        help="Path to log file (default: ~/syswatch.log)")
    parser.add_argument("--no-console", action="store_true", help="Disable console output")
    parser.add_argument("--console", action="store_true", help="Force console output")

    args = parser.parse_args()

    setup_logging(args.log)
    print(Fore.CYAN + f"SysWatch started logging to {args.log}" + Style.RESET_ALL)
    try:
        while True:
            metrics = collect_metrics()
            log_json(metrics)

            if args.console and not args.no_console:
                print_colored(metrics)

            time.sleep(args.interval)
    except KeyboardInterrupt:
        print(Fore.CYAN + "SysWatch stopped manually." + Style.RESET_ALL)
    except Exception as e:
        logging.error(f"Error: {e}")
        print(Fore.RED + f"Error: {e}" + Style.RESET_ALL)
if __name__ == "__main__":
    main()
