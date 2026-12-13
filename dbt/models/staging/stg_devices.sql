select
    device_id,
    site,
    customer,
    cast(threshold_c as double) as threshold_c
from {{ ref('raw_devices') }}
