-- Per device per day: temperature summary + how many readings breached the
-- device's own threshold (temp warmer than threshold_c), attributed to the
-- customer/site that owns the device.
with r as (select * from {{ ref('stg_readings') }}),
     d as (select * from {{ ref('stg_devices') }})

select
    r.device_id,
    cast(r.reading_ts as date)                               as day,
    d.site,
    d.customer,
    d.threshold_c,
    min(r.temp_c)                                            as min_temp_c,
    max(r.temp_c)                                            as max_temp_c,
    round(avg(r.temp_c), 2)                                  as avg_temp_c,
    count(*)                                                 as n_readings,
    sum(case when r.temp_c > d.threshold_c then 1 else 0 end) as breach_readings
from r
join d using (device_id)
group by 1, 2, 3, 4, 5
