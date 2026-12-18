-- ============================================================================
-- SEED DATA: MASTER DIMENSI RAK SERVER (dim_racks)
-- Mengisi 10 rak server (Zona A: Standard Density, Zona B: High Density)
-- ============================================================================

INSERT INTO dim_racks (rack_id, zone_name, cooling_type, max_power_kw, installed_date)
VALUES
    -- Zona A: Standard Enterprise Racks
    ('RACK-A01', 'Zone-A (Standard)', 'CRAC Air-Cooled', 8.00, '2024-01-15'),
    ('RACK-A02', 'Zone-A (Standard)', 'CRAC Air-Cooled', 8.00, '2024-01-15'),
    ('RACK-A03', 'Zone-A (Standard)', 'CRAC Air-Cooled', 8.00, '2024-02-01'),
    ('RACK-A04', 'Zone-A (Standard)', 'CRAC Air-Cooled', 8.00, '2024-02-01'),
    ('RACK-A05', 'Zone-A (Standard)', 'CRAC Air-Cooled', 8.00, '2024-03-10'),

    -- Zona B: High-Density Compute / AI Racks
    ('RACK-B01', 'Zone-B (High-Density)', 'In-Row Liquid Assisted', 18.00, '2024-06-20'),
    ('RACK-B02', 'Zone-B (High-Density)', 'In-Row Liquid Assisted', 18.00, '2024-06-20'),
    ('RACK-B03', 'Zone-B (High-Density)', 'In-Row Liquid Assisted', 20.00, '2024-07-05'),
    ('RACK-B04', 'Zone-B (High-Density)', 'In-Row Liquid Assisted', 18.00, '2024-07-05'),
    ('RACK-B05', 'Zone-B (High-Density)', 'In-Row Liquid Assisted', 20.00, '2024-08-12')
ON CONFLICT (rack_id) DO NOTHING;