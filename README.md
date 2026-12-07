# RIU Distributed Database: Design, Build, and Break

## Project Overview
This project demonstrates the design, implementation, and failure testing of a distributed database using **MongoDB 7.0** and **Docker**. The system simulates a university environment with 200,000+ student records distributed across three campuses (M, L, F). The project is divided into three deliverables:

*   **Deliverable 1 (Part A):** Design & Single-Node Baseline Benchmark.
*   **Deliverable 2 (Part B):** Distributed Build (Sharding + Replication).
*   **Deliverable 3 (Part C):** Break It & Prove It (Failure, Partition, and Concurrency Tests).

---

## Repository Structure
```text
riu-distributed-db/
├── part-a-baseline/         # Single-node setup & baseline benchmark
│   ├── docker-compose.yml
│   ├── generate_data.py
│   ├── benchmark_v2.py
│   └── make_graph.py
├── part-b-cluster/          # Sharded cluster setup (Config servers, Shards, Mongos)
│   ├── docker-compose-cluster.yml
│   └── init-cluster.sh
├── part-c-failure-tests/    # Scripts for T1, T2, T3, T4
│   ├── test_primary_failure.sh
│   ├── test_network_partition.sh
│   └── test_concurrency.py
├── results/                 # CSVs, logs, and chart images
└── README.md
