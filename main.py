#!/usr/bin/env python3

import subprocess
import sys
import os
from urllib.parse import urlparse
from banner import zxHeader


def extract_domain(user_input):
    """Extract domain from user input, removing https:// if present"""
    user_input = user_input.strip()

    if "https://" in user_input.lower():
        user_input = user_input.replace("https://", "").replace("HTTPS://", "")
    if "http://" in user_input.lower():
        user_input = user_input.replace("http://", "").replace("HTTP://", "")

    # Remove trailing slash and path if any
    domain = user_input.split("/")[0]

    return domain


def create_output_directory(target):
    """Create output directory for target domain"""
    output_dir = f"zxoutput/{target}"

    try:
        os.makedirs(output_dir, exist_ok=True)
        print(f"[✓] Output directory created: {output_dir}")
        return output_dir
    except Exception as e:
        print(f"[!] Error creating output directory: {e}")
        sys.exit(1)


def run_command(command, description):
    """Execute shell command and handle errors"""
    print(f"\n[*] {description}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        print(f"[✓] {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[!] Error in {description}: {e.stderr}")
        return False


def check_tool(tool_name):
    """Check if required tool is installed"""
    try:
        subprocess.run(
            f"which {tool_name}",
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        return True
    except subprocess.CalledProcessError:
        return False


def check_requirements():
    """Check if all required tools are installed"""
    required_tools = [
        "subfinder",
        "assetfinder",
        "chaos",
        "dnsx",
        "httpx",
        "katana",
        "nuclei",
    ]
    missing_tools = []

    print("\n[*] Checking required tools...")
    for tool in required_tools:
        if check_tool(tool):
            print(f"[✓] {tool} found")
        else:
            print(f"[✗] {tool} not found")
            missing_tools.append(tool)

    if missing_tools:
        print(f"\n[!] Missing tools: {', '.join(missing_tools)}")
        print("[!] Please install missing tools before running this script")
        return False

    return True


def subdomain_enumeration(target, output_dir):
    """Run subdomain enumeration using multiple tools"""
    print("\n" + "=" * 50)
    print("PHASE 1: SUBDOMAIN ENUMERATION")
    print("=" * 50)

    commands = [
        (
            f"subfinder -d {target} -all -recursive -silent -o {output_dir}/subs1.txt",
            "Subfinder enumeration",
        ),
        (
            f"assetfinder -subs-only {target} > {output_dir}/subs2.txt",
            "Assetfinder enumeration",
        ),
        (f"chaos -d {target} -silent -o {output_dir}/subs3.txt", "Chaos enumeration"),
    ]

    for cmd, desc in commands:
        run_command(cmd, desc)

    # Merge and deduplicate
    run_command(
        f"cat {output_dir}/subs1.txt {output_dir}/subs2.txt {output_dir}/subs3.txt | sort -u > {output_dir}/subs_all.txt",
        "Merging subdomains",
    )

    # Count total subdomains
    try:
        with open(f"{output_dir}/subs_all.txt", "r") as f:
            total_subs = len(f.readlines())
        print(f"\n[✓] Total unique subdomains found: {total_subs}")
    except:
        print("[!] Could not count subdomains")


def dns_resolution(target, output_dir):
    """Resolve subdomains using dnsx"""
    print("\n" + "=" * 50)
    print("PHASE 2: DNS RESOLUTION")
    print("=" * 50)

    run_command(
        f"dnsx -l {output_dir}/subs_all.txt -silent > {output_dir}/subs_resolved.txt",
        "DNS resolution",
    )

    try:
        with open(f"{output_dir}/subs_resolved.txt", "r") as f:
            resolved = len(f.readlines())
        print(f"[✓] Resolved subdomains: {resolved}")
    except:
        print("[!] Could not count resolved subdomains")


def probe_alive_hosts(output_dir):
    """Probe for alive hosts using httpx"""
    print("\n" + "=" * 50)
    print("PHASE 3: HTTP PROBING")
    print("=" * 50)

    run_command(
        f"httpx -l {output_dir}/subs_resolved.txt -silent -mc 200,301,302,401,403 > {output_dir}/subs_alive.txt",
        "HTTP probing",
    )

    try:
        with open(f"{output_dir}/subs_alive.txt", "r") as f:
            alive = len(f.readlines())
        print(f"[✓] Alive hosts: {alive}")
    except:
        print("[!] Could not count alive hosts")


def js_reconnaissance(output_dir):
    """Discover JavaScript files using katana"""
    print("\n" + "=" * 50)
    print("PHASE 4: JAVASCRIPT RECONNAISSANCE")
    print("=" * 50)

    run_command(
        f'katana -list {output_dir}/subs_alive.txt -jc -d 2 -silent | grep -Ei "\\.js(\\?|$)" | sort -u > {output_dir}/katanaJS.txt',
        "JavaScript file discovery",
    )

    try:
        with open(f"{output_dir}/katanaJS.txt", "r") as f:
            js_files = len(f.readlines())
        print(f"[✓] JavaScript files found: {js_files}")
    except:
        print("[!] Could not count JS files")


def nuclei_scanning(output_dir):
    """Run Nuclei vulnerability scanning"""
    print("\n" + "=" * 50)
    print("PHASE 5: NUCLEI VULNERABILITY SCANNING")
    print("=" * 50)

    run_command(
        f"nuclei -l {output_dir}/subs_alive.txt -severity medium,high,critical -o {output_dir}/nuclei.txt",
        "Nuclei scanning (medium/high/critical)",
    )

    run_command(
        f"nuclei -l {output_dir}/subs_alive.txt -t /home/zhaenx/nuclei-templates/http/exposures -o {output_dir}/nuclei_exposure.txt",
        "Nuclei exposure scanning",
    )

    try:
        with open(f"{output_dir}/nuclei.txt", "r") as f:
            findings = len(f.readlines())
        print(f"[✓] Nuclei findings: {findings}")
    except:
        print("[!] Could not count nuclei findings")


def cleanup_temp_files(output_dir):
    """Remove temporary files"""
    print("\n[*] Cleaning up temporary files...")
    temp_files = [
        "subs1.txt",
        "subs2.txt",
        "subs3.txt",
        "subs_all.txt",
        "subs_resolved.txt",
    ]

    for file in temp_files:
        try:
            filepath = f"{output_dir}/{file}"
            if os.path.exists(filepath):
                os.remove(filepath)
                print(f"[✓] Removed {file}")
        except Exception as e:
            print(f"[!] Could not remove {file}: {e}")


def display_results(output_dir):
    """Display summary of results"""
    print("\n" + "=" * 50)
    print("RECONNAISSANCE COMPLETED")
    print("=" * 50)
    print(f"\n[*] All results saved in: {output_dir}/")
    print("\n[*] Output files:")
    print(f"  → {output_dir}/subs_alive.txt       : Alive subdomains")
    print(f"  → {output_dir}/katanaJS.txt         : JavaScript files")
    print(f"  → {output_dir}/nuclei.txt           : Vulnerability findings")
    print(f"  → {output_dir}/nuclei_exposure.txt  : Exposure findings")
    print("\n[✓] Bug bounty reconnaissance completed successfully!")


def main():
    zxHeader()

    try:

        # Get target from user
        target_input = input(
            "\n[?] Enter target domain (e.g., example.com or https://example.com): "
        )

        if not target_input:
            print("[!] No target provided. Exiting...")
            sys.exit(1)

        # Extract clean domain
        target = extract_domain(target_input)
        print(f"\n[✓] Target domain: {target}")

        # Create output directory
        output_dir = create_output_directory(target)

        # Check requirements
        if not check_requirements():
            sys.exit(1)

        # Confirm before starting
        confirm = input(f"\n[?] Start reconnaissance on {target}? (y/n): ")
        if confirm.lower() != "y":
            print("[!] Reconnaissance cancelled.")
            sys.exit(0)
    except KeyboardInterrupt:
        print("\n\n[!] Reconnaissance interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[!] An error occurred: {e}")
        sys.exit(1)

    try:
        # Execute reconnaissance phases
        subdomain_enumeration(target, output_dir)
        dns_resolution(target, output_dir)
        probe_alive_hosts(output_dir)
        js_reconnaissance(output_dir)
        nuclei_scanning(output_dir)
        cleanup_temp_files(output_dir)
        display_results(output_dir)

    except KeyboardInterrupt:
        print("\n\n[!] Reconnaissance interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[!] An error occurred: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
