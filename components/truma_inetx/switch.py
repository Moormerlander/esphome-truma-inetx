import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import switch
from esphome.const import CONF_TYPE

from . import OPTIONAL_KEY_SCHEMA, register_listener, truma_ns, validate_key_or_type

DEPENDENCIES = ["truma_inetx"]

CONF_ON_VALUE = "on_value"
CONF_OFF_VALUE = "off_value"

TrumaSwitch = truma_ns.class_("TrumaSwitch", switch.Switch)

# ble_link: on = the ESP holds the Bluetooth link to the panel; off = link
# released (clean disconnect, bond kept) so the Truma app can connect. Comes
# back on by itself after release_timeout.
STATUS_TYPES = {"ble_link": 9}

CONFIG_SCHEMA = cv.All(
    switch.switch_schema(TrumaSwitch)
    .extend(OPTIONAL_KEY_SCHEMA)
    .extend(
        {
            cv.Optional(CONF_TYPE): cv.one_of(*STATUS_TYPES, lower=True),
            cv.Optional(CONF_ON_VALUE, default=1): cv.int_,
            cv.Optional(CONF_OFF_VALUE, default=0): cv.int_,
        }
    ),
    validate_key_or_type(CONF_TYPE),
)


async def to_code(config):
    var = await switch.new_switch(config)
    await register_listener(var, config)
    if CONF_TYPE in config:
        cg.add(var.set_status_type(STATUS_TYPES[config[CONF_TYPE]]))
    cg.add(var.set_on_off(config[CONF_ON_VALUE], config[CONF_OFF_VALUE]))
