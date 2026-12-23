-- Q1
SELECT count(*) AS delivered_orders FROM orders;
-- Q2
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE since_launch GROUP BY city ORDER BY 2 DESC;
-- Q3
SELECT round(100.0*count(*) FILTER (band='night')/count(*),2) AS night_share_pct FROM orders WHERE since_launch;
-- Q4
SELECT band, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY band ORDER BY band;
-- Q5
SELECT band, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY band ORDER BY band;
-- Q6
SELECT band, round((sum(cm_before_store) - CASE WHEN band='night' THEN (SELECT sum(cost) FROM night_store) ELSE 0 END)/count(*),2) AS cm_per_order
FROM om WHERE since_launch GROUP BY band ORDER BY band;
-- Q7
SELECT city, round((sum(cm_before_store)-any_value(cost))/count(*),2) AS night_cm_per_order
FROM om JOIN night_store USING(city) WHERE since_launch AND band='night' GROUP BY city ORDER BY 2;
-- Q8
SELECT round(100.0*count(*) FILTER (n>=2)/count(*),2) AS night_repeat_pct FROM (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND band='night' GROUP BY 1);
-- Q9
SELECT band, round(100.0*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM orders WHERE since_launch GROUP BY band ORDER BY band;
-- Q10
SELECT (SELECT count(*) FROM raw)-(SELECT count(*) FROM dedup) AS duplicate_rows_removed;
-- Q11
SELECT count(*) AS utc_raw_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12
WITH n AS (SELECT customer_id, count(*) c FROM orders WHERE since_launch AND band='night' GROUP BY 1)
SELECT experiment_group, count(*) AS users, sum(coalesce(c,0)) AS night_orders, round(avg(coalesce(c,0)),4) AS per_user
FROM exp LEFT JOIN n USING(customer_id) GROUP BY 1 ORDER BY 1;
