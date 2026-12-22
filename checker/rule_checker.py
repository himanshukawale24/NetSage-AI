from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def check_duplicate_ips(ip_addresses):
    duplicates = []

    for ip in ip_addresses:
        if ip_addresses.count(ip) > 1 and ip not in duplicates:
            duplicates.append(ip)

    return duplicates


def check_subnet_mask(subnet_masks, expected_mask):
    incorrect = []

    for device, mask in subnet_masks.items():
        if mask != expected_mask:
            incorrect.append((device, mask))

    return incorrect


def check_gateway(gateways, expected_gateway):
    incorrect = []

    for device, gateway in gateways.items():
        if gateway != expected_gateway:
            incorrect.append((device, gateway))

    return incorrect


def check_interfaces(interface_status):
    problems = []

    for interface, status in interface_status.items():
        if status.strip().lower() != "up":
            problems.append((interface, status))

    return problems


def check_missing_vlans(expected_vlans, existing_vlans):
    missing = []

    for vlan in expected_vlans:
        if vlan not in existing_vlans:
            missing.append(vlan)

    return missing


def check_missing_routes(expected_routes, existing_routes):
    missing = []

    for route in expected_routes:
        if route not in existing_routes:
            missing.append(route)

    return missing


def check_dhcp_pool(expected_network, configured_network):
    if expected_network != configured_network:
        return True
    return False


def check_dns_address(expected_dns, configured_dns):
    if expected_dns != configured_dns:
        return True
    return False


def check_acl_block(expected_protocol, blocked_protocol):
    if expected_protocol.lower() == blocked_protocol.lower():
        return True
    return False


def check_nat_translation(inside_ip, translated_ip):
    if not translated_ip or translated_ip == "N/A":
        return False
    return inside_ip != translated_ip


def check_wireless_status(expected_status, actual_status):
    return expected_status.lower() != actual_status.lower()


# TEST DATA


if __name__ == "__main__":
    ip_addresses = ["192.168.1.10", "192.168.1.20", "192.168.1.10", "192.168.1.30"]

    subnet_masks = {
        "PC1": "255.255.255.0",
        "PC2": "255.255.0.0",
        "PC3": "255.255.255.0",
    }

    expected_mask = "255.255.255.0"

    gateways = {"PC1": "192.168.10.1", "PC2": "192.168.20.1", "PC3": "192.168.10.1"}

    expected_gateway = "192.168.10.1"

    interface_status = {"Fa0/1": "up", "Fa0/2": "administratively down", "Fa0/3": "up"}

    expected_vlans = [10, 20, 30]
    existing_vlans = [10, 20]

    expected_routes = ["192.168.10.0/24", "192.168.20.0/24", "192.168.30.0/24"]

    existing_routes = ["192.168.10.0/24", "192.168.20.0/24"]

    # RUN ALL CHECKS

    print("========================================")
    print("       NetSage AI Rule Checker")
    print("========================================")

    # 1. Duplicate IP
    duplicates = check_duplicate_ips(ip_addresses)

    print("\n[1] Duplicate IP Check")

    if duplicates:
        print("Problem detected:")
        for ip in duplicates:
            print("-", ip)
    else:
        print("No duplicate IP addresses detected.")

    # 2. Subnet Mask
    incorrect_masks = check_subnet_mask(subnet_masks, expected_mask)

    print("\n[2] Subnet Mask Check")

    if incorrect_masks:
        print("Problem detected:")
        for device, mask in incorrect_masks:
            print(f"- {device}: {mask}")
    else:
        print("All subnet masks are correct.")

    # 3. Gateway
    incorrect_gateways = check_gateway(gateways, expected_gateway)

    print("\n[3] Gateway Check")

    if incorrect_gateways:
        print("Problem detected:")
        for device, gateway in incorrect_gateways:
            print(f"- {device}: {gateway}")
    else:
        print("All gateways are correct.")

    # 4. Interface
    interface_problems = check_interfaces(interface_status)

    print("\n[4] Interface Check")

    if interface_problems:
        print("Problem detected:")
        for interface, status in interface_problems:
            print(f"- {interface}: {status}")
    else:
        print("All interfaces are up.")

    # 5. VLAN
    missing_vlans = check_missing_vlans(expected_vlans, existing_vlans)

    print("\n[5] VLAN Check")

    if missing_vlans:
        print("Problem detected:")
        for vlan in missing_vlans:
            print(f"- VLAN {vlan}")
    else:
        print("All required VLANs exist.")

    # 6. Route
    missing_routes = check_missing_routes(expected_routes, existing_routes)

    print("\n[6] Route Check")

    if missing_routes:
        print("Problem detected:")
        for route in missing_routes:
            print("-", route)
    else:
        print("All required routes exist.")

    print("\n========================================")
    print("          Check Complete")
    print("========================================")

    print("\n========================================")
    print("        Loading Case Dataset")
    print("========================================")

    cases = pd.read_csv(ROOT / "data/cases.csv")

    print(f"Total cases loaded: {len(cases)}")

    print("\nCase IDs:")
    print(cases["case_id"].tolist())

    print("\n========================================")
    print("        AI Diagnosis Input")
    print("========================================")

    case = cases.iloc[0]

    diagnosis_input = f"""
    Symptom:
    {case["symptom"]}

    Topology:
    {case["topology_note"]}

    Show Outputs:
    {case["show_outputs"]}

    Expected Fault:
    {case["expected_fault"]}
    """

    print(diagnosis_input)

    print("\n========================================")
    print("        DATASET VALIDATION")
    print("========================================")

    print("Total cases:", len(cases))

    print("\nConcepts found:")
    print(cases["concept"].value_counts())

    required_concepts = [
        "VLAN",
        "Gateway",
        "DHCP",
        "DNS",
        "Routing",
        "ACL",
        "NAT",
        "Wireless",
    ]

    print("\nChecking required concepts...")

    for concept in required_concepts:
        if concept in cases["concept"].values:
            print(f"[OK] {concept}: Present")
        else:
            print(f"[MISSING] {concept}: MISSING")

    print("\nChecking for missing information...")

    required_columns = [
        "case_id",
        "symptom",
        "topology_note",
        "show_outputs",
        "expected_fault",
        "osi_layer",
        "concept",
        "severity",
    ]

    for column in required_columns:
        missing = cases[column].isna().sum()

        if missing == 0:
            print(f"[OK] {column}: Complete")
        else:
            print(f"[MISSING] {column}: {missing} missing")
