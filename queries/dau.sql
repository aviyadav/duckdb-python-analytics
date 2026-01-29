WITH cleaned as (
    SELECT
        user_id,
        CAST(event_time AS DATE) as event_date
    FROM read_parquet($events_path)
    WHERE user_id IS NOT NULL
)
SELECT
    event_date,
    COUNT(DISTINCT user_id) as dau
FROM cleaned
WHERE event_date BETWEEN $start_date AND $end_date
GROUP BY event_date
ORDER BY event_date;