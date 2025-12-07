pitstoptimes = [
    24.846,
    24.191,
    24.592,
    24.592,
    25.396,
    37.116,
    24.693,
    24.895,
    25.990,
    24.771,
    24.315,
    24.350,
    24.035,
    24.241,
    24.100,
    24.900,
    24.640,
    25.093,
    24.958,
    24.291,
    24.506,
    24.832,
    28.067,
    24.340,
    24.802,
    24.826,
    25.394,
    25.242,
    24.562,
    24.600,
    24.498,
    24.143,
    24.044,
    24.611,
    24.807,
    26.493,
    26.518,
    25.033,
    29.822,
    24.791,
    24.876,
    25.265,
    24.229
]
import math
print('Number of pit stops:')
print(len(pitstoptimes))
def trimmed_mean(data, proportion):
    data_sorted = sorted(data)
    n = len(data_sorted)
    k = int(n * proportion)
    trimmed_data = data_sorted[k:n - k]
    return sum(trimmed_data) / len(trimmed_data)
def trimmed_standarddeviation(data, proportion):
    data_sorted = sorted(data)
    n = len(data_sorted)
    k = int(n * proportion)
    trimmed_data = data_sorted[k:n - k]
    mean_trimmed = sum(trimmed_data) / len(trimmed_data)
    variance = sum((x - mean_trimmed) ** 2 for x in trimmed_data) / len(trimmed_data)
    return math.sqrt(variance)
print('Trimmed mean of pit stop times (10%):')
print(trimmed_mean(pitstoptimes, 0.1))
print('Trimmed standard deviation of pit stop times (10%):')
print(trimmed_standarddeviation(pitstoptimes, 0.1))

import fastf1
