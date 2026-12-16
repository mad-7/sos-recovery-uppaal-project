# UPPAAL models and verification campaign for SOS recovery and cooperative assistance

Artifact accompanying the paper *Formal Specification and Verification of SOS Recovery and Cooperative Assistance for Wireless Mobile Collaborative Robots in Industry 4.0 Delivery* (M. Kahoul, M. Ramdani, L. Kahloul, M. Khalgui), submitted to ICICDC 2027.

It contains every model, query, script and raw verifier log behind the results in the paper, and nothing else. All verdicts were produced with **UPPAAL 5.0.0** (`verifyta`). UPPAAL is not included; obtain it from <https://uppaal.org> under its own licence.

## Layout

```
stage-a/                    Baseline protocol (paper Section V, Table III)
  models/
    baseline-bounded.xml            nominal configuration
    baseline-bounded-sos-fixed.xml  SOS configuration (initial batteries in [16,60])
  queries/
    baseline-smoke.q                nominal queries
    sos-scenario.q                  SOS queries
    sos-diagnostics.q               extra SOS handover/deadlock diagnostics (timeouts)
  run_queries.py                    one verifyta call per query, writes a timestamped run
  results/                          raw runs: verification.csv, per-query .log/.q/.command.json
stage-bc/                   Instrumented model (paper Sections VI-VII, Tables IV-V)
  gen_stagebc.py                    generates all models and query files
  run_campaign.py                   runs one query per verifyta call
  generated/
    manifest.csv                    134 configurations
    models/                         134 UPPAAL models (S0-S9, B0/B1 baselines, negative controls, 108 sweep models)
    queries/                        full.q, noobs.q, sweep.q and their -index.csv files
  results/
    B_20261211T152830Z/             Stage B: 532 queries, scenarios and controls
    NC_20261211T152928Z/            negative controls: 193 queries
    C_20261211T153106Z/             Stage C sweep: 972 queries
SHA256SUMS.txt              checksums of every file in this repository
```

Each results folder holds `results.csv` (verdict, time and model checksum per query), `environment.json` (verifyta version and checksum) and a `logs/` folder with the raw output of every query. In total 1,697 instrumented-model queries were decided, each in at most 0.42 s.

## Reproducing

Requirements: UPPAAL 5.0.0 and Python 3.

```bash
cd stage-bc
python gen_stagebc.py                              # regenerates generated/ (compare with the shipped files via SHA256SUMS.txt)
python run_campaign.py --help                      # set the path to verifyta and the stage to run
```

Model `generated/models/S1_P.xml` with queries from `generated/queries/full.q` is the main scenario: the helper is selected by policy P and the worst-case recovery time is L = 9 model units. To check by hand, open the model in the UPPAAL GUI and paste a query.

Stage A is run with `stage-a/run_queries.py` (see `--help`) on the two baseline models and the three query files. Time bound per query was 300 s.

## Scope and limits

- Times are model units on a fixed layout with one fault per mission; they are not measurements or probabilities.
- The instrumented model is a re-specification of the baseline protocol. Its fidelity to the deployed application has not been validated against laboratory traces.
- Stage A results include deliberate negative findings (deadlock under SOS, unresolved recovery) that motivate the instrumented model.

## Licence and citation

Code, models and data are released under the MIT licence (`LICENSE`). Please cite this repository through `CITATION.cff` or the Zenodo DOI once it is issued.
