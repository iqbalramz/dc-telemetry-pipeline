-- ============================================================================
-- DATA CENTER TELEMETRY ANALYTICS QUERIES
-- Mengubah data fakta & dimensi menjadi wawasan operasional (SLA, Daya, Suhu)
-- ============================================================================

-- 1. Ringkasan Suhu, Beban CPU, dan Kejadian Hotspot per Zona & Rak
SELECT
    d.zone_location,
    d.rack_id,
    d.cooling_unit_id,
    COUNT(f.telemetry_id) AS total_readings,
    ROUND(AVG(f.temp_celcius), 2) AS avg_temp_c,
    MAX(f.temp_celcius) AS peak_temp_c,
    ROUND(AVG(f.cpu_load_pct), 2) AS avg_cpu_pct,
    COUNT(*) FILTER (WHERE f.is_temp_warning = TRUE) AS hotspot_event
FROM fact_server_telemetry f
JOIN dim_racks d ON f.rack_id = d.rack_id
GROUP BY d.zone_location, d.rack_id, d.cooling_unit_id
ORDER BY hotspot_event DESC, avg_temp_c DESC;


-- 2. Audit Kapasitas Daya & Deteksi Risiko Overload (Utilisasi >= 80% Kapasitas Rak)
SELECT
    d.zone_location,
    d.rack_id,
    d.max_power_kw AS rated_capacity_kw,
    ROUND(AVG(f.power_usage_kw),2) AS avg_power_kw,
    MAX(f.power_usage_kw) AS peak_power_kw,
    ROUND((MAX(f.power_usage_kw) / d.max_power_kw) * 100, 1) AS peak_utilization_pct
FROM fact_server_telemetry f
JOIN dim_racks d ON f.rack_id = d.rack_id
GROUP BY d.rack_id, d.zone_location, d.max_power_kw
ORDER BY peak_utilization_pct DESC;


-- 3. Pemantauan Tren Suhu Antar-Pembacaan (Window Function: LAG)
SELECT
    rack_id,
    recorded_at,
    temp_celcius,
    LAG(temp_celcius) OVER (PARTITION BY rack_id ORDER BY recorded_at) AS prev_temp_celcius,
    ROUND(
        temp_celcius - LAG(temp_celcius) OVER (PARTITION BY rack_id ORDER BY recorded_at),
        2
    ) AS temp_delta_c,
    is_temp_warning
FROM fact_server_telemetry
ORDER BY rack_id, recorded_at DESC
LIMIT 25;


-- 4. Laporan Kualitas Data & Ringkasan Anomali Karantina
SELECT
    failure_reason,
    COUNT(*) AS rejected_records,
    MIN(detected_at) AS first_seen_utc,
    MAX(detected_at) AS last_seen_utc
FROM quarantine_telemetry_anomalies
GROUP BY failure_reason
ORDER BY rejected_records DESC;