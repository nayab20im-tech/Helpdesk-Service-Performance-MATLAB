# Methodology

## Preparation
Import the CSV into a MATLAB table, convert request type to a categorical variable, calculate total ticket time, and classify waits as On Time (≤15 minutes), Delayed (>15 and ≤25), or Critical (>25).

## Descriptive analysis
Calculate population mean, median, mode, standard deviation, and variance. Calculate mean waiting time by request type, detect outliers using the 1.5 × IQR rule, and measure Pearson correlation between service time and waiting time.

## Simulation
Generate arrival minutes from a continuous uniform distribution over 0–60. Generate waiting times from a normal distribution with mean 12 and standard deviation 3, resampling negative values. Generate service durations as integers from 5 to 15.

## Sampling
Select simple random, proportional stratified, and systematic samples of 40 records. Compare category counts, mean, and variance with the population. The reported ranking is specific to the selected seed and samples.

## Experimental design
Compare current-system tickets (control) with new-system tickets (treatment), blocking by operating day and request type. A valid experiment must collect real outcomes under both systems.
