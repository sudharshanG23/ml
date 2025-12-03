import pandas as pd
import numpy as np


# -------------------------------------------------
# 1. Preprocess takes df directly
# -------------------------------------------------
def preprocess_data(df):
    df = df.dropna(subset=['CustomerID'])
    df['CustomerID'] = df['CustomerID'].astype(str).str.replace('.0', '', regex=False)

    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Month'] = df['InvoiceDate'].dt.month
    df['Week'] = df['InvoiceDate'].dt.isocalendar().week.astype(int)
    df['Weekday'] = df['InvoiceDate'].dt.dayofweek
    df['Hour'] = df['InvoiceDate'].dt.hour
    df['Minute'] = df['InvoiceDate'].dt.minute
    df['Decimal_Hour'] = df['Hour'] + df['Minute'] / 60

    return df


# -------------------------------------------------
# 2. Mean visit time
# -------------------------------------------------
def compute_mean_visit_time(df):
    return (
        df.groupby('CustomerID')['Decimal_Hour']
        .mean()
        .reset_index(name='MeanVisitHour')
    )


# -------------------------------------------------
# 3. Monthly & Weekly pattern probabilities
# -------------------------------------------------
def compute_patterns(df):
    month_matrix = df.groupby(['CustomerID', 'Month']).size().unstack(fill_value=0)
    month_prob = month_matrix.div(month_matrix.sum(axis=1), axis=0)
    month_prob.columns = [f"Month_{c}" for c in month_prob.columns]

    week_matrix = df.groupby(['CustomerID', 'Week']).size().unstack(fill_value=0)
    week_prob = week_matrix.div(week_matrix.sum(axis=1), axis=0)
    week_prob.columns = [f"Week_{c}" for c in week_prob.columns]

    return month_prob, week_prob


# -------------------------------------------------
# 4. Conditional probabilities (Day × Hour)
# -------------------------------------------------
def compute_conditional_probabilities(df, pattern_type="day-of-week"):
    if pattern_type == "day-of-week":
        days = list(range(7))
    else:
        days = list(range(1, 32))

    hours = list(range(24))
    customer_patterns = {}

    for cid, group in df.groupby('CustomerID'):
        pattern = pd.DataFrame(np.zeros((len(hours), len(days))), index=hours, columns=days)

        for date in group['InvoiceDate']:
            if pattern_type == "day-of-week":
                pattern.loc[date.hour, date.weekday()] += 1
            else:
                pattern.loc[date.hour, date.day] += 1

        joint_prob = pattern / pattern.values.sum()
        day_prob = joint_prob.sum(axis=0)
        conditional_prob = joint_prob.div(day_prob, axis=1).fillna(0)

        customer_patterns[cid] = conditional_prob

    return customer_patterns


# -------------------------------------------------
# 5. Convert conditional patterns → DataFrame
# -------------------------------------------------
def get_conditional_probabilities(customer_patterns, df):
    rows = []

    for cid, matrix in customer_patterns.items():
        cdf = df[df["CustomerID"].astype(str) == str(cid)]

        for day in matrix.columns:
            for hour in matrix.index:
                prob = matrix.loc[hour, day]

                if prob > 0:

                    match = cdf[
                        (cdf["InvoiceDate"].dt.weekday == int(day)) &
                        (cdf["InvoiceDate"].dt.hour == int(hour))
                    ]

                    timestamp = match["InvoiceDate"].iloc[0] if not match.empty else None

                    rows.append({
                        "CustomerID": cid,
                        "VisitingHour": int(hour),
                        "Day": int(day),
                        "Probability": round(prob, 4),
                        "Timestamp": str(timestamp) if timestamp is not None else None
                    })

    return pd.DataFrame(rows)
