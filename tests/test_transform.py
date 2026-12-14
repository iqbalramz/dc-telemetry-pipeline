from src.etl.transform import transform_telemetry_batch, validate_record


def test_valid_record_passes():
    sample = {
        "rack_id": "rack-a01",
        "recorded_at": "2026-12-11T13:00:00+00:00",
        "temp_celcius": 24.5,
        "humidity_pct": 48.0,
        "power_usage_kw": 6.2,
        "cpu_load_pct": 45.0,
        "network_latency_ms": 1.2,
    }
    is_valid, reason = validate_record(sample)
    assert is_valid is True
    assert reason == ""


def test_null_temperature_fails():
    sample = {
        "rack_id": "RACK-A01",
        "recorded_at": "2026-12-11T13:00:00+00:00",
        "temp_celcius": None,
        "humidity_pct": 48.0,
        "power_usage_kw": 6.2,
        "cpu_load_pct": 45.0,
        "network_latency_ms": 1.2,
    }
    is_valid, reason = validate_record(sample)
    assert is_valid is False
    assert "temp_celcius" in reason


def test_sensor_glitch_temp_fails():
    sample = {
        "rack_id": "RACK-B02",
        "recorded_at": "2026-12-11T13:00:00+00:00",
        "temp_celcius": -999.0,
        "humidity_pct": 48.0,
        "power_usage_kw": 14.0,
        "cpu_load_pct": 70.0,
        "network_latency_ms": 2.1,
    }
    is_valid, reason = validate_record(sample)
    assert is_valid is False
    assert "temperature" in reason


def test_batch_separation_and_standardization():
    batch = [
        {
            "rack_id": "  rack-a02 ",
            "recorded_at": "2026-12-11T13:00:00Z",
            "temp_celcius": 23.456,
            "humidity_pct": 45.0,
            "power_usage_kw": -2.0,  # Anomali daya negatif
            "cpu_load_pct": 30.0,
            "network_latency_ms": 1.0,
        },
        {
            "rack_id": "  rack-a03 ",
            "recorded_at": "2026-12-11T13:00:00Z",
            "temp_celcius": 23.456,
            "humidity_pct": 45.0,
            "power_usage_kw": 5.5,
            "cpu_load_pct": 30.0,
            "network_latency_ms": 1.0,
        },
    ]
    clean, quarantine = transform_telemetry_batch(batch)
    assert len(clean) == 1
    assert len(quarantine) == 1
    assert clean[0]["rack_id"] == "RACK-A03"
    assert clean[0]["temp_celcius"] == 23.46
