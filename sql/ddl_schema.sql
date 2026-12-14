-- ===========================================================================
-- DDL Schema: Data Center Telemetry Data Warehouse (PostgreSQL)
-- ===========================================================================

CREATE TABLE IF NOT EXISTS dim_racks (
    rack_id VARCHAR(20) PRIMARY KEY,
    zone_location VARCHAR(50) NOT NULL,
    cooling_unit_id VARCHAR(20) NOT NULL,
    max_temp_threshold DECIMAL(5, 2) NOT NULL DEFAULT 32.00,
    max_power_kw DECIMAL(6, 2) NOT NULL DEFAULT 15.00,
    installed_date DATE NOT NULL,
    update_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fact_server_telemetry (
    telemetry_id BIGSERIAL PRIMARY KEY,
    rack_id VARCHAR(20) NOT NULL REFERENCES dim_racks(rack_id),
    recorded_at TIMESTAMP WITH TIME ZONE NOT NULL,
    temp_celcius DECIMAL(5, 2) NOT NULL,
    humidity_pct DECIMAL(5, 2) NOT NULL,
    power_usage_kw DECIMAL(6, 3) NOT NULL,
    cpu_load_pct DECIMAL(5, 2) NOT NULL,
    network_latency_ms DECIMAL(6, 2) NOT NULL,
    is_temp_warning BOOLEAN GENERATED ALWAYS AS (temp_celcius >= 29.00) STORED,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_telemetry_rack_time
ON fact_server_telemetry (rack_id, recorded_at DESC);

CREATE INDEX IF NOT EXISTS idx_telemetry_warning
ON fact_server_telemetry (recorded_at DESC)
WHERE is_temp_warning = TRUE;

CREATE TABLE IF NOT EXISTS quarantine_telemetry_anomalies (
    anomaly_id BIGSERIAL PRIMARY KEY,
    raw_payload JSONB NOT NULL,
    failure_reason VARCHAR(255) NOT NULL,
    detected_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO dim_racks (rack_id, zone_location, cooling_unit_id, max_temp_threshold, max_power_kw, installed_date)
VALUES
    ('RACK-A01', 'Zone-A-Standard', 'CRAC-01', 30.00, 10.00, '2024-01-15'),
    ('RACK-A02', 'Zone-A-Standard', 'CRAC-01', 30.00, 10.00, '2024-01-15'),
    ('RACK-A03', 'Zone-A-Standard', 'CRAC-01', 30.00, 10.00, '2024-02-10'),
    ('RACK-A04', 'Zone-A-Standard', 'CRAC-02', 30.00, 10.00, '2024-02-10'),
    ('RACK-A05', 'Zone-A-Standard', 'CRAC-02', 30.00, 10.00, '2024-03-05'),
    ('RACK-B01', 'Zone-B-HighDensity', 'CRAC-03', 34.00, 20.00, '2024-06-20'),
    ('RACK-B02', 'Zone-B-HighDensity', 'CRAC-03', 34.00, 20.00, '2024-06-20'),
    ('RACK-B03', 'Zone-B-HighDensity', 'CRAC-03', 34.00, 20.00, '2024-07-12'),
    ('RACK-B04', 'Zone-B-HighDensity', 'CRAC-04', 34.00, 20.00, '2024-08-01'),
    ('RACK-B05', 'Zone-B-HighDensity', 'CRAC-04', 34.00, 20.00, '2024-06-01')
ON CONFLICT (rack_id) DO NOTHING;