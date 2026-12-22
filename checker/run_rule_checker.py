import json
import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def diagnose_case(case):

    concept = str(case["concept"]).strip().lower()
    evidence = str(case["show_outputs"]).strip().lower()
    if any(
        term in evidence
        for term in (
            "no duplicate",
            "no wrong",
            "not down",
            "no missing",
            "no interface down",
        )
    ):
        evidence = ""
    expected_fault = str(case.get("expected_fault", "")).strip()

    result = {
        "case_id": int(case["case_id"]),
        "concept": case["concept"],
        "expected_fault": expected_fault,
        "rule_triggered": "",
        "rule_result": "",
        "explanation": "",
    }

    # Strong evidence overrides

    if "missing subinterface" in evidence:
        return {
            "case_id": int(case["case_id"]),
            "concept": case["concept"],
            "expected_fault": str(case.get("expected_fault", "")),
            "rule_triggered": "Subinterface Check",
            "rule_result": "FAULT DETECTED",
            "explanation": (
                "The evidence explicitly states that the "
                "required router subinterface is missing."
            ),
        }

    if "interface down" in evidence:
        return {
            "case_id": int(case["case_id"]),
            "concept": case["concept"],
            "expected_fault": str(case.get("expected_fault", "")),
            "rule_triggered": "Interface Check",
            "rule_result": "FAULT DETECTED",
            "explanation": (
                "The evidence explicitly indicates that the relevant interface is down."
            ),
        }

    # VLAN

    if concept == "vlan":
        result["rule_triggered"] = "VLAN Check"

        if (
            "wrong vlan" in evidence
            or "vlan absent" in evidence
            or "vlan not allowed" in evidence
        ):
            result["rule_result"] = "FAULT DETECTED"
            result["explanation"] = (
                "The evidence explicitly indicates a VLAN configuration problem."
            )
        else:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "The available evidence is insufficient to confirm a VLAN fault."
            )

    # Gateway

    elif concept == "gateway":
        result["rule_triggered"] = "Gateway Check"

        if (
            "wrong gateway" in evidence
            or "different subnet" in evidence
            or "duplicate gateway" in evidence
        ):
            result["rule_result"] = "FAULT DETECTED"
            result["explanation"] = (
                "The evidence indicates an incorrect default gateway configuration."
            )
        else:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "The evidence does not explicitly confirm a gateway fault."
            )

    # DHCP

    elif concept == "dhcp":
        result["rule_triggered"] = "DHCP Check"

        if (
            "pool missing" in evidence
            or "wrong dhcp network" in evidence
            or "helper-address absent" in evidence
        ):
            result["rule_result"] = "FAULT DETECTED"
            result["explanation"] = (
                "The evidence explicitly indicates a DHCP configuration problem."
            )
        elif "show ip dhcp binding" in evidence:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "DHCP binding information is provided, "
                "but the available evidence does not "
                "directly identify the fault."
            )
        else:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = "Insufficient DHCP evidence."

    # DNS

    elif concept == "dns":
        result["rule_triggered"] = "DNS Check"

        if (
            "nslookup failed" in evidence
            or "incorrect record" in evidence
            or "wrong dns address" in evidence
        ):
            result["rule_result"] = "FAULT DETECTED"
            result["explanation"] = (
                "The evidence explicitly indicates a DNS "
                "configuration or resolution problem."
            )
        else:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = "Insufficient DNS evidence."

    # Routing

    elif concept == "routing":
        result["rule_triggered"] = "Routing Check"

        if "route missing" in evidence:
            result["rule_result"] = "FAULT DETECTED"
            result["explanation"] = (
                "The evidence explicitly indicates a missing routing entry."
            )

        elif "missing subinterface" in evidence:
            result["rule_result"] = "FAULT DETECTED"
            result["explanation"] = (
                "The evidence indicates a missing router "
                "subinterface required for inter-VLAN routing."
            )

        elif "show ip ospf neighbor" in evidence:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "OSPF neighbor information is provided, "
                "but the actual neighbor state is not included."
            )

        elif "show ip eigrp neighbors" in evidence:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "EIGRP neighbor information is provided, "
                "but the actual neighbor state is not included."
            )

        elif "show ip route" in evidence:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "Routing table evidence is provided, "
                "but the specific fault cannot be confirmed."
            )

        else:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = "Insufficient routing evidence."

    # ACL

    elif concept == "acl":
        result["rule_triggered"] = "ACL Check"

        if "show access-lists" in evidence:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "ACL evidence is provided, but the actual "
                "ACL entries and counters are not included."
            )
        else:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = "Insufficient ACL evidence."

    # NAT

    elif concept == "nat":
        result["rule_triggered"] = "NAT Check"

        if (
            "show ip nat translations" in evidence
            or "show ip nat statistics" in evidence
        ):
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "NAT evidence is provided, but the actual "
                "translation/statistics values are not included."
            )
        else:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = "Insufficient NAT evidence."

    # Wireless

    elif concept == "wireless":
        result["rule_triggered"] = "Wireless Check"

        if "show wireless security" in evidence:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "Wireless security evidence is provided, "
                "but the actual security configuration is not shown."
            )

        elif "show wireless" in evidence:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = (
                "Wireless status evidence is provided, "
                "but the actual wireless state is not shown."
            )

        else:
            result["rule_result"] = "REVIEW REQUIRED"
            result["explanation"] = "Insufficient wireless evidence."

    # Unknown concept

    else:
        result["rule_triggered"] = "Unknown"
        result["rule_result"] = "REVIEW REQUIRED"
        result["explanation"] = "No deterministic rule is defined for this concept."

    return result


# Run all cases


def main():
    cases = pd.read_csv(ROOT / "data/cases.csv")
    os.makedirs(ROOT / "rule_results", exist_ok=True)
    results = []

    print("========================================")
    print("       NetSage AI Rule Checker")
    print("========================================")

    for _, case in cases.iterrows():
        result = diagnose_case(case)

        results.append(result)

        case_id = result["case_id"]

        output_file = ROOT / f"rule_results/case_{case_id:02d}_rule.json"

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(result, file, indent=4)

        print(f"Case {case_id}: {result['rule_result']}")

    # Save combined results

    results_df = pd.DataFrame(results)

    results_df.to_csv(ROOT / "rule_results/rule_results.csv", index=False)

    print("\n========================================")
    print("       Rule Checking Complete")
    print("========================================")

    print(f"Total cases processed: {len(results_df)}")

    print("\nSaved:")
    print(ROOT / "rule_results/rule_results.csv")


if __name__ == "__main__":
    main()
