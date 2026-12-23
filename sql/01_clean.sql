CREATE OR REPLACE TABLE raw AS SELECT * FROM read_csv('orders.csv', header=true, types={'created_at':'VARCHAR'});
CREATE OR REPLACE TABLE std AS
SELECT order_id, customer_id, store_id, rider_id,
 CASE lower(trim(city)) WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
   WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai' WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
   WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city,
 CASE WHEN created_at LIKE '%Z' THEN strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + INTERVAL '330 minutes'
   ELSE strptime(created_at,'%Y-%m-%d %H:%M:%S') END AS ts_ist,
 status, gmv, discount, delivery_fee, promised_minutes, delivered_minutes, is_test
FROM raw;
-- one row per order_id (same order logged by app and legacy_pos)
CREATE OR REPLACE TABLE dedup AS SELECT * FROM std QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY ts_ist)=1;
CREATE OR REPLACE TABLE refunds AS SELECT regexp_replace(order_id,'-R$','') AS order_id, sum(-gmv) AS refund
 FROM dedup WHERE status='REFUNDED' AND NOT is_test GROUP BY 1;
CREATE OR REPLACE TABLE orders AS
SELECT d.*, coalesce(r.refund,0) AS refund,
 CASE WHEN hour(ts_ist)<4 THEN 'night' ELSE 'day' END AS band,
 ts_ist >= TIMESTAMP '2026-09-28' AS since_launch
FROM dedup d LEFT JOIN refunds r USING(order_id) WHERE status='DELIVERED' AND NOT is_test;
CREATE OR REPLACE TABLE rider AS SELECT * FROM 'cost_rider_by_hour.csv';
CREATE OR REPLACE TABLE stores AS SELECT * FROM 'stores.csv';
CREATE OR REPLACE TABLE exp AS SELECT * FROM 'experiment_assignment.csv';
-- contribution margin per cost sheet
CREATE OR REPLACE VIEW om AS SELECT o.*, 0.22*(gmv-discount)+delivery_fee - r.rider_cost_per_order - 7 AS cm_before_store
 FROM orders o JOIN rider r ON r.hour=hour(o.ts_ist);
CREATE OR REPLACE VIEW night_store AS SELECT city, count(*)*2300.0*(SELECT date_diff('day', DATE '2026-09-28', max(ts_ist)::DATE)+1 FROM orders) AS cost
 FROM stores WHERE night_enabled GROUP BY city;
