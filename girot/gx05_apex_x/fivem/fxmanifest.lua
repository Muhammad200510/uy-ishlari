fx_version 'cerulean'
game 'gta5'

name 'gx05apex'
description "G'IROT GX05 Apex-X"
version '1.0.0'

files { 'data/handling.meta', 'data/vehicles.meta', 'data/carvariations.meta' }

data_file 'HANDLING_FILE' 'data/handling.meta'
data_file 'VEHICLE_METADATA_FILE' 'data/vehicles.meta'
data_file 'VEHICLE_VARIATION_FILE' 'data/carvariations.meta'

client_scripts { 'names.lua', 'thrust.lua' }
