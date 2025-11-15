-- ============================================
-- استعلامات BigQuery للوحة التحكم
-- Percepta AI - Dashboard Queries
-- ============================================

-- 1. معدل النقر على التوصيات (CTR)
SELECT 
  COUNTIF(event_type = 'click_recommendation') / COUNT(*) * 100 as ctr_percentage,
  COUNT(*) as total_views,
  COUNTIF(event_type = 'click_recommendation') as total_clicks
FROM `percepta_ai_data.user_events`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
AND event_type IN ('view_recommendation', 'click_recommendation');

-- 2. معدل التحويل (Conversion Rate)
SELECT 
  COUNTIF(event_type = 'purchase') as purchases,
  COUNTIF(event_type = 'view') as views,
  COUNTIF(event_type = 'purchase') / COUNTIF(event_type = 'view') * 100 as conversion_rate
FROM `percepta_ai_data.user_events`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY);

-- 3. متوسط قيمة الطلب (AOV)
SELECT 
  AVG(total) as average_order_value,
  COUNT(DISTINCT purchase_id) as total_orders,
  SUM(total) as total_revenue
FROM `percepta_ai_data.purchases`
WHERE purchase_date >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY);

-- 4. المنتجات الأكثر توصية
SELECT 
  p.product_name,
  p.category,
  COUNT(*) as recommendation_count,
  COUNTIF(e.event_type = 'purchase') as purchases,
  COUNTIF(e.event_type = 'purchase') / COUNT(*) * 100 as purchase_rate
FROM `percepta_ai_data.user_events` e
JOIN `percepta_ai_data.products` p ON e.product_id = p.product_id
WHERE e.timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
AND e.event_type = 'view_recommendation'
GROUP BY p.product_name, p.category
ORDER BY recommendation_count DESC
LIMIT 20;

-- 5. المستخدمين الأكثر نشاطاً
SELECT 
  u.user_id,
  u.email,
  COUNT(DISTINCT e.event_id) as total_events,
  COUNTIF(e.event_type = 'purchase') as purchases,
  SUM(CASE WHEN e.event_type = 'purchase' THEN 1 ELSE 0 END) as total_purchases
FROM `percepta_ai_data.users` u
JOIN `percepta_ai_data.user_events` e ON u.user_id = e.user_id
WHERE e.timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY u.user_id, u.email
ORDER BY total_events DESC
LIMIT 20;

-- 6. توزيع الأحداث حسب النوع
SELECT 
  event_type,
  COUNT(*) as count,
  COUNT(*) * 100.0 / SUM(COUNT(*)) OVER() as percentage
FROM `percepta_ai_data.user_events`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY event_type
ORDER BY count DESC;

-- 7. عدد المستخدمين النشطين يومياً
SELECT 
  DATE(timestamp) as date,
  COUNT(DISTINCT user_id) as active_users,
  COUNT(*) as total_events
FROM `percepta_ai_data.user_events`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY date
ORDER BY date DESC;

-- 8. أفضل الفئات أداءً
SELECT 
  p.category,
  COUNT(DISTINCT e.user_id) as unique_users,
  COUNT(*) as total_interactions,
  COUNTIF(e.event_type = 'purchase') as purchases,
  SUM(CASE WHEN e.event_type = 'purchase' THEN pur.total ELSE 0 END) as revenue
FROM `percepta_ai_data.user_events` e
JOIN `percepta_ai_data.products` p ON e.product_id = p.product_id
LEFT JOIN `percepta_ai_data.purchases` pur ON e.user_id = pur.user_id AND e.product_id = pur.product_id
WHERE e.timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY p.category
ORDER BY revenue DESC;

-- 9. المنتجات التي يتم شراؤها معاً (Frequently Bought Together)
SELECT 
  p1.product_id as product_1,
  p1.product_name as product_1_name,
  p2.product_id as product_2,
  p2.product_name as product_2_name,
  COUNT(*) as frequency
FROM `percepta_ai_data.purchases` pur1
JOIN `percepta_ai_data.purchases` pur2 
  ON pur1.user_id = pur2.user_id 
  AND pur1.purchase_date = pur2.purchase_date
  AND pur1.product_id < pur2.product_id
JOIN `percepta_ai_data.products` p1 ON pur1.product_id = p1.product_id
JOIN `percepta_ai_data.products` p2 ON pur2.product_id = p2.product_id
WHERE pur1.purchase_date >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
GROUP BY product_1, product_1_name, product_2, product_2_name
ORDER BY frequency DESC
LIMIT 20;

-- 10. أداء التوصيات حسب نوع الصفحة
SELECT 
  CASE 
    WHEN session_id LIKE '%home%' THEN 'home'
    WHEN session_id LIKE '%product%' THEN 'product'
    WHEN session_id LIKE '%cart%' THEN 'cart'
    WHEN session_id LIKE '%checkout%' THEN 'checkout'
    ELSE 'other'
  END as page_type,
  COUNT(*) as total_recommendations,
  COUNTIF(event_type = 'click_recommendation') as clicks,
  COUNTIF(event_type = 'purchase') as purchases,
  COUNTIF(event_type = 'click_recommendation') / COUNT(*) * 100 as ctr
FROM `percepta_ai_data.user_events`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
AND event_type IN ('view_recommendation', 'click_recommendation', 'purchase')
GROUP BY page_type
ORDER BY total_recommendations DESC;

