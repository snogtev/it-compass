NORMALIZATION_RANGE = (1, 10)

def normalize_forward_metric_records(values):
    min_bound, max_bound = NORMALIZATION_RANGE
    bounds_difference = max_bound - min_bound
    max_value = max(values)
    min_value = min(values)

    normalized_records = [min_bound + (value - min_value) / (max_value - min_value) * bounds_difference
                  for value in values]

    return normalized_records

def normalize_backward_metric_records(values):
    min_bound, max_bound = NORMALIZATION_RANGE
    bounds_difference = max_bound - min_bound
    max_value = max(values)
    min_value = min(values)

    normalized_records = [min_bound + (max_value - value) / (max_value - min_value) * bounds_difference
                  for value in values]

    return normalized_records