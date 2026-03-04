-- HackerAd: customers with more than 3 failure events in their campaigns.
-- Output: customer (full name), failures count; ordered by failures DESC.
-- Secure: no SELECT *, explicit columns, clear JOINs, correct aggregation.

SELECT
    c.first_name || ' ' || c.last_name AS customer,
    COUNT(e.dt) AS failures
FROM customers c
JOIN campaigns cp ON cp.customer_id = c.id
JOIN events e ON e.campaign_id = cp.id AND e.status = 'failure'
GROUP BY c.id, c.first_name, c.last_name
HAVING COUNT(e.dt) > 3
ORDER BY failures DESC;
