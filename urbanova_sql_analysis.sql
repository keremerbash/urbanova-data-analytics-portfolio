-- ============================================================================
-- URBANOVA: City Discovery App — SQL Business Intelligence & Analytics Queries
-- Database: SQLite (urbanova.db) | Tables: users, venues, bookings
-- ============================================================================

-- 1. Monthly Growth Trend: Completed Bookings, GMV, Commission Revenue & MoM Growth
WITH monthly_metrics AS (
    SELECT
        strftime('%Y-%m', booking_date) AS year_month,
        COUNT(booking_id) AS completed_bookings,
        ROUND(SUM(ticket_price_try), 2) AS total_gmv_try,
        ROUND(SUM(commission_try), 2) AS commission_revenue_try,
        ROUND(AVG(commission_try), 2) AS avg_commission_try
    FROM bookings
    WHERE booking_status = 'Completed'
    GROUP BY 1
)
SELECT
    year_month,
    completed_bookings,
    total_gmv_try,
    commission_revenue_try,
    avg_commission_try,
    ROUND(
        (commission_revenue_try - LAG(commission_revenue_try) OVER (ORDER BY year_month)) * 100.0 /
        NULLIF(LAG(commission_revenue_try) OVER (ORDER BY year_month), 0),
        1
    ) AS mom_revenue_growth_pct
FROM monthly_metrics
ORDER BY year_month;


-- 2. Impact of 360-Degree Venue Previews on Cancellation Rate, Rating & Avg Ticket Price
SELECT
    CASE WHEN used_360_preview = 1 THEN 'Used 360° Preview' ELSE 'No 360° Preview' END AS preview_group,
    COUNT(*) AS total_bookings,
    SUM(CASE WHEN booking_status = 'Completed' THEN 1 ELSE 0 END) AS completed_bookings,
    ROUND(SUM(CASE WHEN booking_status = 'Cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 2) AS cancellation_rate_pct,
    ROUND(AVG(CASE WHEN booking_status = 'Completed' THEN rating END), 2) AS avg_user_rating,
    ROUND(AVG(CASE WHEN booking_status = 'Completed' THEN ticket_price_try END), 2) AS avg_ticket_price_try
FROM bookings
GROUP BY used_360_preview;


-- 3. User Segment & Premium Tier Performance (Bookings per User & Commission ARPU)
SELECT
    u.segment,
    CASE WHEN u.is_premium = 1 THEN 'Premium' ELSE 'Free' END AS tier,
    COUNT(DISTINCT u.user_id) AS active_users,
    COUNT(b.booking_id) AS completed_bookings,
    ROUND(COUNT(b.booking_id) * 1.0 / COUNT(DISTINCT u.user_id), 2) AS bookings_per_user,
    ROUND(SUM(b.commission_try), 2) AS total_commission_try,
    ROUND(SUM(b.commission_try) / COUNT(DISTINCT u.user_id), 2) AS commission_arpu_try
FROM users u
JOIN bookings b ON u.user_id = b.user_id
WHERE b.booking_status = 'Completed'
GROUP BY u.segment, u.is_premium
ORDER BY commission_arpu_try DESC;


-- 4. District x Mood Demand Matrix (Top İzmir Neighborhoods by Mood)
SELECT
    v.district,
    b.mood_tag,
    COUNT(b.booking_id) AS completed_bookings,
    ROUND(SUM(b.commission_try), 2) AS commission_revenue_try,
    ROUND(AVG(b.rating), 2) AS avg_rating
FROM bookings b
JOIN venues v ON b.venue_id = v.venue_id
WHERE b.booking_status = 'Completed'
GROUP BY v.district, b.mood_tag
ORDER BY completed_bookings DESC;


-- 5. Top 10 Venues Ranked by Commission Revenue (Using Window Function)
SELECT
    v.venue_name,
    v.district,
    v.category,
    CASE WHEN v.has_360_preview = 1 THEN 'Yes' ELSE 'No' END AS has_360,
    COUNT(b.booking_id) AS completed_bookings,
    ROUND(SUM(b.commission_try), 2) AS total_commission_try,
    ROUND(AVG(b.rating), 2) AS avg_rating,
    RANK() OVER (ORDER BY SUM(b.commission_try) DESC) AS revenue_rank
FROM bookings b
JOIN venues v ON b.venue_id = v.venue_id
WHERE b.booking_status = 'Completed'
GROUP BY v.venue_id
ORDER BY revenue_rank
LIMIT 10;


-- 6. Category Performance & Repeat-User Share
WITH user_cat_counts AS (
    SELECT
        v.category,
        b.user_id,
        COUNT(*) AS user_bookings
    FROM bookings b
    JOIN venues v ON b.venue_id = v.venue_id
    WHERE b.booking_status = 'Completed'
    GROUP BY v.category, b.user_id
)
SELECT
    category,
    COUNT(DISTINCT user_id) AS unique_users,
    SUM(user_bookings) AS total_bookings,
    ROUND(SUM(CASE WHEN user_bookings > 1 THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS repeat_user_pct
FROM user_cat_counts
GROUP BY category
ORDER BY total_bookings DESC;
