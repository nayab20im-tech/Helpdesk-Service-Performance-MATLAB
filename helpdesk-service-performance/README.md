# University IT Helpdesk — Service Performance Analysis

<p align="center">
  <img src="assets/project-banner.svg" alt="University IT Helpdesk Service Performance Analysis" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/MATLAB-R2021a%2B-orange?logo=mathworks">
  <img src="https://img.shields.io/badge/Dataset-200%20tickets-blue">
  <img src="https://img.shields.io/badge/Analysis-Data--driven-success">
</p>

A reproducible analysis of **200 university IT helpdesk tickets across 20 operating days**. The project examines waiting-time behaviour, request categories, service duration, outliers, probability-based simulation, sampling methods, and an experimental design for evaluating a future queue-management change.

All descriptive findings and the animated plots below are generated from the included `data/helpdesk_tickets.csv`. The animations reveal the actual observations progressively; they are not decorative mock data. All plots use a restrained, consistent navy/teal palette with muted amber and red threshold markers.

## Questions explored

- How are tickets distributed across Account, Network, and Software requests?
- How long do users wait, and how often do waits cross the defined service thresholds?
- Which request category has the highest average wait and critical-wait share?
- Is waiting time associated with service duration?
- How does a selected target-based simulation compare with observed performance?
- How can sampling and a controlled experiment support further evaluation?

## Dataset

| Property | Value |
|---|---:|
| Records | 200 |
| Operating days | 20 |
| Columns | 6 |
| Request categories | 3 |
| Mean waiting time | 17.24 min |
| Mean service time | 11.16 min |
| Mean total time (wait + service) | 28.40 min |

The CSV contains ticket ID, operating day, request type, arrival minute, waiting time, and service time. It does not contain names, email addresses, or phone numbers. Review the data's ownership and sharing permissions before making the repository public.

## Main findings (recomputed from the included CSV)

### Request category distribution

| Category | Tickets | Share | Mean wait | Critical wait share |
|---|---:|---:|---:|---:|
| Account | 100 | 50.0% | 14.82 min | 3.0% |
| Network | 60 | 30.0% | 21.67 min | 15.0% |
| Software | 40 | 20.0% | 16.65 min | 0.0% |

<p align="center"><img src="assets/category_wait_comparison.gif" alt="Actual category means are revealed one by one" width="90%"></p>

Network requests have the highest average wait (**21.67 minutes**) and the highest critical-wait share (**15.0%**).

### Waiting-time distribution

Waiting-time classes are defined as:
- **On Time:** 15 minutes or less
- **Delayed:** more than 15 and up to 25 minutes
- **Critical:** more than 25 minutes

| Class | Tickets | Share |
|---|---:|---:|
| On Time | 87 | 43.5% |
| Delayed | 101 | 50.5% |
| Critical | 12 | 6.0% |

**Mean:** 17.24 min · **Median:** 17 min · **Mode:** 17 min · **Population SD:** 6.7248 min · **Population variance:** 45.2224 min².

<p align="center"><img src="assets/waiting_distribution_build.gif" alt="Histogram builds as the actual 200 ticket waits are revealed" width="95%"></p>

This animation progressively adds the real ticket observations to the histogram. The running mean and the 15- and 25-minute thresholds update as records are revealed.

### Daily pattern

<p align="center"><img src="assets/daily_wait_trend.gif" alt="Daily average waiting times revealed in operating-day order" width="95%"></p>

Each point is the actual mean wait for that operating day. This is a descriptive trend, not proof that day number caused a change in waiting time.

### Waiting time and service time

- Pearson correlation: **r = 0.3068**.
- Mean total time (waiting + service): **28.40 minutes**.

<p align="center"><img src="outputs/wait_vs_service.png" alt="Observed waiting time versus service time scatter plot" width="90%"></p>

Correlation describes association, not causation.

### Outlier detection

Using the 1.5 × IQR rule:
- Q1 = 13.00, Q3 = 21.00, IQR = 8.00
- Lower fence = 1.00, upper fence = 33.00
- Outliers detected: **4** (44, 48, 51, 46 minutes)

The detected outlier ticket IDs are: T014, T087, T159, T194.

## Simulation and sampling

The MATLAB assignment includes a normal-distribution waiting-time simulation with a selected target mean of 12 minutes and standard deviation of 3 minutes, plus simulated arrival and service times. These are **assumed scenario parameters**, not measured results from a deployed queue system. The simulation is useful for illustrating a target scenario; it does not establish that a real process change will achieve it.

The MATLAB script also compares simple random, proportional stratified, and systematic samples of 40 tickets. Sampling results depend on the fixed random seed and the selected sample.


## Original MATLAB assignment outputs

The following figures are the **actual output images supplied from the MATLAB assignment**. They are included as provided, without recolouring, redrawing, or replacing their plotted values. They document the original MATLAB results separately from the additional CSV-driven visualisations in this repository.

### Q2b — Waiting-time histogram and box plot

![Original MATLAB histogram and box plot](outputs/original_matlab_figures/Q2b_waiting_time_distribution_and_boxplot.webp)

### Q2c — Waiting time versus service time

![Original MATLAB scatter plot](outputs/original_matlab_figures/Q2c_waiting_time_vs_service_time.webp)

### Q3a — Observed and simulated arrival minutes

![Original MATLAB arrival-minute comparison](outputs/original_matlab_figures/Q3a_observed_vs_simulated_arrival_minutes.webp)

### Q3d — Simulated waiting-time histogram with normal curve

![Original MATLAB simulated waiting-time histogram](outputs/original_matlab_figures/Q3d_simulated_waiting_time_with_normal_curve.webp)

### Q5 — Mean waiting time by day

![Original MATLAB daily mean waiting-time plot](outputs/original_matlab_figures/Q5_mean_waiting_time_by_day.webp)

**Figure provenance:** These five images were provided by the project author as screenshots of the MATLAB assignment outputs. They are retained as original reference figures. The animated charts are separate visual explanations generated from the included CSV; simulation animations/values are not presented as observed ticket data.

## Project structure

```text
helpdesk-service-performance/
├── assets/
│   ├── project-banner.svg
│   ├── waiting_distribution_build.gif
│   ├── daily_wait_trend.gif
│   └── category_wait_comparison.gif
├── data/
│   ├── helpdesk_tickets.csv
│   └── README.md
├── docs/
│   └── methodology.md
├── outputs/
│   ├── waiting_time_distribution.png
│   ├── mean_wait_by_category.png
│   ├── wait_vs_service.png
│   └── daily_mean_wait.png
├── src/
│   └── helpdesk_service_analysis.m
├── .gitignore
├── LICENSE
└── README.md
```

## Run the MATLAB analysis

1. Install MATLAB (R2021a or later recommended).
2. Clone/download this repository.
3. Open MATLAB with the repository root as the Current Folder.
4. Run:

```matlab
run('src/helpdesk_service_analysis.m')
```

The script uses a fixed random seed (`318`) for repeatable simulation and sampling. It reads the included CSV and exports additional plots into `outputs/`.

## Reproducibility notes

- The descriptive statistics above were independently recalculated from the included CSV.
- MATLAB simulation and sampling outputs depend on the script's random seed and MATLAB's random-number implementation.
- The GIFs are generated from the supplied CSV and show observations in their original row/day order.
- The included animations are visual explanations of actual plots, not predictions or claims about a real-time service system.

## Limitations

- The dataset covers 200 tickets and 20 operating days; it may not represent all periods or all university helpdesk activity.
- Observational data cannot establish that request type or service duration causes longer waits.
- The simulation is an assumed scenario and should not be interpreted as a measured improvement.
- A queue-management intervention requires a controlled trial with clearly defined treatment and control groups.

## License

See [LICENSE](LICENSE). Confirm that you have permission to publish the dataset before making this repository public.
