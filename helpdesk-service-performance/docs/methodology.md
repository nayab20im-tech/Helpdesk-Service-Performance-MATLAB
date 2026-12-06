# Methodology

## Data source and preparation
The analysis reads `data/helpdesk_tickets.csv` (200 records, 20 operating days). Request categories are Account, Network, and Software. Total ticket time is calculated as waiting time plus service time.

## Waiting-time classification
- On Time: 15 minutes or less
- Delayed: more than 15 and up to 25 minutes
- Critical: more than 25 minutes

## Descriptive analysis
Population mean, median, mode, population standard deviation, and population variance are calculated for `WaitMinutes`. Category-level means and critical-wait shares are also calculated.

## Outliers
Outliers are detected using Tukey's 1.5 × IQR fences. For this dataset Q1=13.00, Q3=21.00, IQR=8.00; the upper fence is 33.00 minutes.

## Association
Pearson correlation is calculated between `ServiceMinutes` and `WaitMinutes`. It describes linear association and must not be interpreted causally.

## Simulation
The MATLAB script generates synthetic arrival, waiting, and service times using specified distributions. The normal waiting-time scenario uses a chosen target mean of 12 minutes and standard deviation of 3 minutes. It is a hypothetical scenario, not observed intervention data.

## Sampling and experimental design
The script compares three 40-record sampling approaches using a fixed random seed. It also outlines a future control/treatment experiment. The existing dataset alone does not test a new queue-management system.
