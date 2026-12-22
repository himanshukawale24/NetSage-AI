# NetSage AI

A network troubleshooting lab that compares Python rules with saved Gemini diagnoses and a human review of each case. Explore 30 examples across VLANs, gateways, DHCP, DNS, routing, ACLs, NAT and wireless networks.

**Try case 8.** A gateway problem comes with the observation `show arp: duplicate gateway`. The rule engine flags this explicit evidence. A command name alone, such as `show arp`, leaves the diagnosis open for review.

## Run locally

Tested with Python 3.12. The dashboard and offline reports work without a Gemini key.

```bash
git clone https://github.com/himanshukawale24/NetSage-AI.git
cd NetSage-AI
python -m venv .venv
```

Activate with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS and Linux. Then run

```bash
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

Choose a case to see the symptom, evidence, AI explanation, human correction, final diagnosis and rule result.

## Results on the bundled dataset

| Review outcome | Cases | Share |
| --- | ---: | ---: |
| Accepted as written | 18 | 60% |
| Edited by a reviewer | 12 | 40% |
| Rejected | 0 | 0% |

The rules flagged 15 cases and deferred 15. These counts describe evidence availability. The 60% acceptance rate measures reviewer agreement on this small educational dataset. It does not estimate accuracy on live networks. Rules use a supplied concept and short evidence phrases. AI prompts use symptom, topology and evidence, with the expected answer withheld.

[Case data](data/cases.csv) · [Comparison](ai_results/final_comparison_report.csv) · [Human review](ai_results/human_review.csv) · [Audit log](ai_results/responsible_ai_audit_log.csv)

## Packet Tracer lab

[Open the case 1 model](demo/NetSage_AI_Case1_Sample.pkt) in Cisco Packet Tracer. Compare the switch output from `show vlan brief` before and after moving Fa0/1 from VLAN 20 to VLAN 10. The archive contains one model and two screenshots. The other cases use recorded text.

| Before | After |
| --- | --- |
| ![Original switch evidence](demo/before.png) | ![Corrected switch evidence](demo/after.png) |

## Reproduce the reports

```bash
python run.py
python -m unittest discover -s tests -v
```

The offline workflow regenerates prompts, checks saved JSON, refreshes the review sheet by case ID, runs the rules and writes CSV, JSON and Excel reports. Edit review decisions in `ai_results/human_review.csv`. The spreadsheets are generated outputs. Keep a backup before changing the dataset. If an evaluated response changes for an already reviewed case, the refresh stops to protect the review. Assign new IDs to new scenarios, including revised inputs, so cached responses cannot be reused by mistake.

## Optional online inference

Install `requirements-ai.txt` in the same environment. Set `GEMINI_API_KEY` and `GEMINI_MODEL` in the environment using a model available to your account. Run `python checker/prompt_generator.py` followed by `python checker/gemini_batch.py` and then `python run.py`. The batch sends prompts for missing response files to Google and may incur charges. All 30 responses are already included. Use synthetic data and keep keys out of Git.

## Project background

Developed as a four-person student project covering LLM integration, Cisco Packet Tracer, Python diagnostics and responsible AI evaluation. Himanshu Kawale worked on the Python rule engine. This release preserves the original human decisions, fixes duplicate gateway detection, protects reviews on reruns and adds regression tests. Treat suggested commands and fixes as lab exercises requiring human verification.
