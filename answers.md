# Zippto: answer table

| Q | Answer |
|---|---|
| 1 | 316,981 |
| 2 | Bengaluru 32,123,771.74 > Mumbai 29,164,027.49 > Gurugram 17,017,372.66 > Hyderabad 16,815,852.52 (INR) |
| 3 | 16.89% |
| 4 | Night 475.08; day 575.30 (INR) |
| 5 | Night 80.31%; day 66.58% |
| 6 | Night -21.52; day 97.17 (INR) |
| 7 | Hyderabad (-52.14 INR per order) |
| 8 | 85.72% |
| 9 | Night 2.719%; day 1.810% |
| 10 | 3,702 |
| 11 | 102,224 |
| 12 | Free 0.7467 vs control 0.6501 (all assigned users); lift +14.86% |

## Data quality

| Issue | Rows | Fix |
|---|---|---|
| Same order logged twice (app and legacy_pos) | 3,702 | Kept one row per order_id |
| UTC timestamps (legacy_pos), counted on raw rows | 102,224 | Added 5:30 to get IST |
| City spelling variants | all variants | Mapped to 4 cities |
| Test orders, after de-duplication | 900 | Removed |
| Cancelled orders, after de-duplication | 8,661 | Removed |
| Refunds as negative rows, after de-duplication | 10,005 | Joined to the parent order |

Counts: 340,249 raw, 336,547 after de-duplication, 316,981 delivered and clean.

## Assumption
Margin follows the cost sheet: 22% of (GMV - discount) + delivery fee - rider - packaging - night store cost. Refunds are not deducted. Deducting full refunds gives night -34.44 and day 86.76, so the conclusion holds.

## Queries

### Q1
```sql
SELECT count(*) AS delivered_orders FROM orders;
```

### Q2
```sql
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE since_launch GROUP BY city ORDER BY 2 DESC;
```

### Q3
```sql
SELECT round(100.0*count(*) FILTER (band='night')/count(*),2) AS night_share_pct FROM orders WHERE since_launch;
```

### Q4
```sql
SELECT band, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY band ORDER BY band;
```

### Q5
```sql
SELECT band, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY band ORDER BY band;
```

### Q6
```sql
SELECT band, round((sum(cm_before_store) - CASE WHEN band='night' THEN (SELECT sum(cost) FROM night_store) ELSE 0 END)/count(*),2) AS cm_per_order
FROM om WHERE since_launch GROUP BY band ORDER BY band;
```

### Q7
```sql
SELECT city, round((sum(cm_before_store)-any_value(cost))/count(*),2) AS night_cm_per_order
FROM om JOIN night_store USING(city) WHERE since_launch AND band='night' GROUP BY city ORDER BY 2;
```

### Q8
```sql
SELECT round(100.0*count(*) FILTER (n>=2)/count(*),2) AS night_repeat_pct FROM (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND band='night' GROUP BY 1);
```

### Q9
```sql
SELECT band, round(100.0*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM orders WHERE since_launch GROUP BY band ORDER BY band;
```

### Q10
```sql
SELECT (SELECT count(*) FROM raw)-(SELECT count(*) FROM dedup) AS duplicate_rows_removed;
```

### Q11
```sql
SELECT count(*) AS utc_raw_rows FROM raw WHERE created_at LIKE '%Z';
```

### Q12
```sql
WITH n AS (SELECT customer_id, count(*) c FROM orders WHERE since_launch AND band='night' GROUP BY 1)
SELECT experiment_group, count(*) AS users, sum(coalesce(c,0)) AS night_orders, round(avg(coalesce(c,0)),4) AS per_user
FROM exp LEFT JOIN n USING(customer_id) GROUP BY 1 ORDER BY 1;
```
