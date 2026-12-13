-- Days on which a device breached its threshold, for the owning customer.
select
    device_id,
    day,
    site,
    customer,
    threshold_c,
    max_temp_c,
    breach_readings
from {{ ref('daily_device_temps') }}
where breach_readings > 0
