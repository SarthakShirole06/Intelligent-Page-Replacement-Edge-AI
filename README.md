# 🧠 Intelligent Page Replacement for Edge AI

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Data_Vis-orange)
![Domain](https://img.shields.io/badge/Domain-Embedded_Systems_%26_AI-success)
![Course](https://img.shields.io/badge/Course-Operating_Systems_(OE--02)-lightgrey)

## 📌 Executive Summary
As Artificial Intelligence migrates from cloud servers to resource-constrained "Edge" devices (e.g., IoT sensors, microcontrollers), memory limitations become a critical bottleneck. Standard Operating Systems utilize generic page replacement algorithms like **Least Recently Used (LRU)**. However, LRU is "unaware" of the unique, repetitive memory access patterns of Convolutional Neural Networks (CNNs), leading to frequent "Page Faults" and system latency known as **Thrashing**.

This project bridges the gap between Hardware (Core) and Artificial Intelligence. I developed a **Trace-Driven OS Memory Simulator** that implements an application-aware "Smart-AI" paging policy. By simulating AI Loop Tiling (Chunking), we mathematically demonstrate that a domain-specific algorithm can reduce page faults by **~45%** compared to industry-standard LRU.

---

## ⚠️ The Problem: The "Memory Wall"
Deep Learning models require fetching massive matrices from memory. Edge devices have highly limited physical RAM.
1. **Temporal Locality (Weights):** AI loops over the same filter weights thousands of times.
2. **Spatial Locality (Inputs):** AI reads a stream of input image pixels sequentially, once.

When physical RAM is full, standard LRU evicts the oldest page. Because the AI streams inputs continuously, LRU assumes the "Weights" are old and evicts them. Milliseconds later, the AI needs those weights again, forcing the OS to pause and fetch them from the disk. This destroys the active processing chunk and causes extreme latency.

## 💡 The Solution: Smart-AI Policy
This custom algorithm injects "intelligence" into the OS Memory Management Unit (MMU). 
* **The Rule:** If the RAM is full, the OS actively searches for an "Input" page (flagged by specific memory thresholds) to evict *before* it evicts a "Weight" page, regardless of recency.
* **The Result:** The heavily reused AI Weights are safely "pinned" to the physical RAM, while the inputs cycle through a revolving door, drastically reducing expensive disk reads.

---

## ⚙️ System Architecture

The project is modularized into four key system components:
1. **Workload Generator:** Generates massive synthetic trace files (`.txt`) simulating CNN Loop Tiling and random desktop workloads.
2. **OS Simulator Engine:** Simulates the physical RAM buffer constraints and tracks memory hits/faults.
3. **Replacement Algorithms:**
   * **FIFO** (First-In, First-Out) - Baseline metric.
   * **LRU** (Least Recently Used) - Industry standard metric.
   * **Smart-AI Policy** - Custom innovation.
4. **Data Visualization:** Utilizes `matplotlib` to dynamically render comparative performance charts.

---

## 📊 Benchmarking Results
The simulator runs two distinct tests to validate the stability and performance of the algorithm:
* **Test 1 (AI Workload):** The Smart-AI policy reduces page faults by **~45%** (from 2200 down to 1200 faults) by safely prioritizing weights over sequential inputs.
  
<p align="center">
  <img src="ai_graph.png" alt="AI Workload Graph" width="600"/>
</p>

* **Test 2 (Control Variable):** When fed standard, non-AI random desktop data, the Smart-AI policy intelligently detects the lack of AI signatures and falls back to standard LRU behavior. This proves the algorithm is 100% safe for general OS use.
  
<p align="center">
  <img src="random_graph.png" alt="Random Workload Graph" width="600"/>
</p>
---

## 🚀 How to Run the Simulation

**1. Install Dependencies:**
Ensure you have Python installed, then install the required visualization library using the provided requirements file:
```bash
pip install -r requirements.txt
