% UNIVERSITY IT HELPDESK - SERVICE PERFORMANCE ANALYSIS
% MATLAB analysis of ticket waiting times, service times, sampling, and experiment design.
% Place helpdesk_tickets.csv in data/ and run this script from the repository root.

clear; clc; close all;

if ~exist('outputs', 'dir')
    mkdir('outputs');
end
if isfile(fullfile('data', 'helpdesk_tickets.csv'))
    dataFile = fullfile('data', 'helpdesk_tickets.csv');
elseif isfile('helpdesk_tickets.csv')
    dataFile = 'helpdesk_tickets.csv';
else
    error('Dataset not found. See data/README.md for the required CSV columns.');
end

seed = 318;
fprintf('Seed used: %d\n', seed);

%% 1. Data preparation and ticket classification
fprintf('\n================ Q1 ================\n');

% Q1a
data = readtable(dataFile);
disp('First five records:');
disp(data(1:5, :));
fprintf('Dataset Dimensions: %d rows x %d columns\n', size(data,1), size(data,2));

data.RequestType = categorical(data.RequestType);
cats = categories(data.RequestType);
catCounts = countcats(data.RequestType);

fprintf('\nTickets per request category:\n');
for i = 1:length(cats)
    fprintf('%s: %d\n', cats{i}, catCounts(i));
end

% Q1b
totalTime = computeTotalTime(data.WaitMinutes, data.ServiceMinutes);
data.TotalMinutes = totalTime;
disp('First five total times (wait + service):');
disp(data(1:5, {'TicketID','WaitMinutes','ServiceMinutes','TotalMinutes'}));

% Q1c
N = height(data);
waitClass = strings(N,1);

for i = 1:N
    if data.WaitMinutes(i) <= 15
        waitClass(i) = "On Time";
    elseif data.WaitMinutes(i) <= 25
        waitClass(i) = "Delayed";
    else
        waitClass(i) = "Critical";
    end
end
data.WaitClass = waitClass;

onTime   = sum(waitClass == "On Time");
delayed  = sum(waitClass == "Delayed");
critical = sum(waitClass == "Critical");

fprintf('\nWaiting Time Classification:\n');
fprintf('On Time : %d tickets (%.2f%%)\n', onTime,   (onTime/N)*100);
fprintf('Delayed : %d tickets (%.2f%%)\n', delayed,  (delayed/N)*100);
fprintf('Critical: %d tickets (%.2f%%)\n', critical, (critical/N)*100);

%% 2. Descriptive statistics and visualisation
fprintf('\n================ Q2 ================\n');

wait = data.WaitMinutes;
svc  = data.ServiceMinutes;

% Q2a
meanW   = mean(wait);
medianW = median(wait);
modeW   = mode(wait);
stdW    = std(wait, 1);
varW    = var(wait, 1);

fprintf('Waiting Time Statistics:\n');
fprintf('Mean               = %.4f\n', meanW);
fprintf('Median             = %.4f\n', medianW);
fprintf('Mode               = %.4f\n', modeW);
fprintf('Standard Deviation = %.4f\n', stdW);
fprintf('Variance           = %.4f\n', varW);

meanByCat = zeros(length(cats), 1);
fprintf('\nMean Waiting Time by Request Category:\n');
for i = 1:length(cats)
    categoryWait = wait(data.RequestType == cats{i});
    meanByCat(i) = mean(categoryWait);
    fprintf('%s : %.4f\n', cats{i}, meanByCat(i));
end

% Q2b
figure('Name', 'Q2b Waiting time distribution');
subplot(1,2,1);
histogram(wait);
xlabel('Waiting time (minutes)');
ylabel('Frequency');
title('Histogram of Waiting Time');
subplot(1,2,2);
boxplot(wait);
ylabel('Waiting time (minutes)');
title('Box Plot of Waiting Time');
exportgraphics(gcf, fullfile('outputs', 'waiting_time_distribution.png'), 'Resolution', 200);

q    = prctile(wait, [25 75]);
Q1v  = q(1);
Q3v  = q(2);
IQRv = Q3v - Q1v;
lowerFence = Q1v - 1.5*IQRv;
upperFence = Q3v + 1.5*IQRv;
isOut = wait < lowerFence | wait > upperFence;

fprintf('\nQ1 = %.4f, Q3 = %.4f, IQR = %.4f\n', Q1v, Q3v, IQRv);
fprintf('Lower fence = %.4f, Upper fence = %.4f\n', lowerFence, upperFence);
fprintf('Number of outliers: %d\n', sum(isOut));
if any(isOut)
    disp('Outlier ticket IDs:');
    disp(data(isOut, {'TicketID','RequestType','WaitMinutes'}));
else
    disp('No outliers detected.');
end

% Q2c
figure('Name', 'Q2c Wait vs Service');
scatter(svc, wait, 50, 'b', 'filled');
xlabel('Service time (minutes)');
ylabel('Waiting time (minutes)');
title('Waiting Time vs Service Time');
grid on;
exportgraphics(gcf, fullfile('outputs', 'waiting_vs_service.png'), 'Resolution', 200);

R = corrcoef(svc, wait);
r = R(1,2);
fprintf('\nCorrelation between service and waiting time: r = %.4f\n', r);
if abs(r) < 0.3
    disp('Relationship: weak');
elseif abs(r) < 0.7
    disp('Relationship: moderate');
else
    disp('Relationship: strong');
end
if r > 0
    disp('Direction: positive');
else
    disp('Direction: negative');
end

[~, iWorst] = max(meanByCat);
fprintf('\nCategory with highest mean waiting time: %s\n', cats{iWorst});
for k = 1:length(cats)
    rows = (data.RequestType == cats{k});
    pctCritical = 100 * sum(wait(rows) > 25) / sum(rows);
    fprintf('%-10s mean wait = %.2f, Critical = %.1f%%, outliers = %d\n', ...
        cats{k}, meanByCat(k), pctCritical, sum(isOut(rows)));
end

%% 3. Probability distributions and simulation
fprintf('\n================ Q3 ================\n');
rng(seed);

% Q3a
simArrival = 60 * rand(N, 1);
edges = 0:5:60;

figure('Name', 'Q3a Arrival minutes');
subplot(1,2,1);
histogram(data.ArrivalMinute, edges);
title('Observed Arrival Minutes');
xlabel('Minute');
ylabel('Frequency');
subplot(1,2,2);
histogram(simArrival, edges);
title('Simulated Arrival Minutes (Uniform)');
xlabel('Minute');
ylabel('Frequency');
exportgraphics(gcf, fullfile('outputs', 'arrival_minutes_comparison.png'), 'Resolution', 200);

% Q3b
mu = 12;
sigma = 3;
simWait = mu + sigma * randn(N, 1);
for i = 1:N
    while simWait(i) < 0
        simWait(i) = mu + sigma * randn;
    end
end

% Q3c
simService = randi([5, 15], N, 1);
simTotal = computeTotalTime(simWait, simService);

% Q3d
x = linspace(min(simWait), max(simWait), 100);
pdf_vals = normpdf(x, mu, sigma);

figure('Name', 'Q3d Simulated waiting time');
histogram(simWait, 'Normalization', 'pdf');
hold on
plot(x, pdf_vals, 'r', 'LineWidth', 2);
hold off
title('Simulated Waiting Time Histogram with Normal Curve');
xlabel('Waiting time (minutes)');
ylabel('Density');
legend('Simulated', 'Normal PDF');
exportgraphics(gcf, fullfile('outputs', 'simulated_waiting_times.png'), 'Resolution', 200);

fprintf('Simulated waiting time: mean = %.4f, std = %.4f\n', mean(simWait), std(simWait));

fprintf('\nObserved mean total time  = %.4f minutes\n', mean(data.TotalMinutes));
fprintf('Simulated mean total time = %.4f minutes\n', mean(simTotal));
fprintf('Observed  %% waiting > 20 min = %.2f%%\n', 100 * mean(wait > 20));
fprintf('Simulated %% waiting > 20 min = %.2f%%\n', 100 * mean(simWait > 20));
fprintf('Observed mean wait = %.2f (target 12)\n', meanW);
fprintf('Observed std of wait = %.2f (target 3)\n', stdW);
fprintf('Reduction needed in mean wait to reach target = %.2f minutes\n', meanW - mu);

%% 4. Sampling and representativeness
fprintf('\n================ Q4 ================\n');
rng(seed);
n = 40;

% Q4a
idxSRS = randperm(N, n)';

% Q4b
sizes = round(n * catCounts / N);
[~, big] = max(catCounts);
sizes(big) = sizes(big) + (n - sum(sizes));

idxStr = [];
for k = 1:length(cats)
    rows = find(data.RequestType == cats{k});
    pick = rows(randperm(length(rows), sizes(k)));
    idxStr = [idxStr; pick];
end

disp('Stratified sampling sizes:');
for k = 1:length(cats)
    fprintf('%-10s population = %d, sample = %d\n', cats{k}, catCounts(k), sizes(k));
end

% Q4c
interval = floor(N / n);
startPos = randi(interval);
idxSys = (startPos:interval:N)';
fprintf('\nSystematic sampling: interval = %d, start = %d\n', interval, startPos);

% Q4d
popMean = mean(wait);
popVar  = var(wait, 1);
popProp = catCounts / N;
fprintf('\nPopulation: mean = %.4f, variance = %.4f\n', popMean, popVar);
for k = 1:length(cats)
    fprintf('%-10s : %d\n', cats{k}, catCounts(k));
end

idxAll = {idxSRS, idxStr, idxSys};
sampleNames = {'Simple random', 'Stratified', 'Systematic'};
score = zeros(1, 3);

for s = 1:3
    idx = idxAll{s};
    w = wait(idx);
    counts = countcats(data.RequestType(idx));
    m = mean(w);
    v = var(w);

    fprintf('\n--- %s sample ---\n', sampleNames{s});
    disp('Selected ticket IDs:');
    disp(string(data.TicketID(idx))');
    for k = 1:length(cats)
        fprintf('%-10s : %d\n', cats{k}, counts(k));
    end
    fprintf('Mean = %.4f, Variance = %.4f\n', m, v);

    score(s) = abs(m - popMean)/popMean + abs(v - popVar)/popVar ...
               + sum(abs(counts/n - popProp));
end

[~, best] = min(score);
fprintf('\nScores (lower is better): %.4f  %.4f  %.4f\n', score);
fprintf('Best representative sample: %s\n', sampleNames{best});

%% 5. Experimental design and recommendations
fprintf('\n================ Q5 ================\n');
rng(seed);

disp('Research question: Does the new queue system reduce mean waiting time');
disp('compared with the current system?');
disp('Experimental unit    : one support ticket');
disp('Independent variable : queue system (current or new)');
disp('Dependent variable   : waiting time in minutes');
disp('Control group        : tickets handled by the current system');
disp('Treatment group      : tickets handled by the new system');

group = strings(N, 1);
for d = 1:20
    for k = 1:length(cats)
        rows = find(data.Day == d & data.RequestType == cats{k});
        rows = rows(randperm(length(rows)));
        half = floor(length(rows) / 2);
        group(rows(1:half)) = "Treatment";
        group(rows(half+1:end)) = "Control";
    end
end
fprintf('\nExample allocation: Control = %d, Treatment = %d\n', ...
    sum(group == "Control"), sum(group == "Treatment"));

dayMeans = zeros(20, 1);
for d = 1:20
    dayMeans(d) = mean(wait(data.Day == d));
end

figure('Name', 'Q5 Mean wait per day');
plot(1:20, dayMeans, '-o');
xlabel('Day');
ylabel('Mean waiting time (minutes)');
title('Mean Waiting Time by Day');
grid on;
exportgraphics(gcf, fullfile('outputs', 'mean_wait_by_day.png'), 'Resolution', 200);

nPerGroup = ceil(2 * ((1.96 + 0.84) * std(wait) / 3)^2);
fprintf('Approximate tickets needed per group: %d\n', nPerGroup);

%% Local function
function total = computeTotalTime(waitMin, serviceMin)
    total = waitMin + serviceMin;
end