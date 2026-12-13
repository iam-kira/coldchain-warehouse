select
    device_id,
    cast(ts as timestamp)      as reading_ts,
    cast(temp_c as double)     as temp_c,
    cast(door_open as boolean) as door_open,
    cast(seq as bigint)        as seq
from {{ ref('raw_readings') }}
