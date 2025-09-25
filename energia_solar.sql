DROP DATABASE IF EXISTS energia_solar;
CREATE DATABASE energia_solar;
USE energia_solar;
CREATE TABLE solar_potential (
    region_name VARCHAR(20) PRIMARY KEY,
    state_name VARCHAR(100),
    lat_max FLOAT,
    lat_min FLOAT,
    lng_max FLOAT,
    lng_min FLOAT,
    lat_avg FLOAT,
    lng_avg FLOAT,
    yearly_sunlight_kwh_kw_threshold_avg FLOAT,
    count_qualified INT,
    percent_covered FLOAT,
    percent_qualified FLOAT,
    number_of_panels_n INT,
    number_of_panels_s INT,
    number_of_panels_e INT,
    number_of_panels_w INT,
    number_of_panels_f INT,
    number_of_panels_median FLOAT,
    number_of_panels_total FLOAT,
    kw_median FLOAT,
    kw_total FLOAT,
    yearly_sunlight_kwh_n FLOAT,
    yearly_sunlight_kwh_s FLOAT,
    yearly_sunlight_kwh_e FLOAT,
    yearly_sunlight_kwh_w FLOAT,
    yearly_sunlight_kwh_f FLOAT,
    yearly_sunlight_kwh_median FLOAT,
    yearly_sunlight_kwh_total FLOAT,
    install_size_kw_buckets VARCHAR(255),
    carbon_offset_metric_tons FLOAT,
    existing_installs_count INT,
    center_point VARCHAR(100)
);

ALTER TABLE solar_potential 
MODIFY install_size_kw_buckets VARCHAR(400);

