"""Static configuration: tracked satellites, Pakistani monitoring points, alert rules."""
SATELLITES = [
    dict(id="badr-b",     name="Badr-B",     full="Badr-B (SUPARCO)",                         norad=27003, status="INACTIVE", orbit="LEO", color="#ff9f1c"),
    dict(id="paksat-1r",  name="PakSAT-1R",  full="PakSAT-1R Communication Satellite",        norad=37779, status="INACTIVE", orbit="GEO", color="#00ff9d"),
    dict(id="prss-1",     name="PRSS-1",     full="Pakistan Remote Sensing Satellite",        norad=43529, status="ACTIVE",   orbit="LEO", color="#22d3ee"),
    dict(id="paktes-1a",  name="PakTES-1A",  full="Pakistan Technology Evaluation Satellite", norad=43530, status="ACTIVE",   orbit="LEO", color="#ffd166"),
    dict(id="paksat-mm1", name="PakSAT-MM1", full="PakSAT Multi-Mission Satellite 1",         norad=59915, status="ACTIVE",   orbit="GEO", color="#ff6b35"),
    dict(id="eo-1",       name="EO-1",       full="PRSC-EO1 Earth Observation Satellite",     norad=62725, status="ACTIVE",   orbit="LEO", color="#c77dff"),
    dict(id="prsc-s1",    name="PRSC-S1",    full="PRSC-S1 (KS-1) Remote Sensing Satellite",  norad=65055, status="ACTIVE",   orbit="LEO", color="#4cc9f0"),
    dict(id="hs1",        name="HS1",        full="HS-1 Hyperspectral Satellite",             norad=66054, status="ACTIVE",   orbit="LEO", color="#80ed99"),
    dict(id="eo-3",       name="EO-3",       full="PRSC-EO3 Earth Observation Satellite",     norad=68835, status="ACTIVE",   orbit="LEO", color="#f72585"),
]
CITIES = [
    dict(name="Islamabad", lat=33.68, lon=73.05), dict(name="Karachi", lat=24.86, lon=67.01),
    dict(name="Lahore", lat=31.55, lon=74.34),    dict(name="Peshawar", lat=34.01, lon=71.58),
    dict(name="Quetta", lat=30.18, lon=66.99),    dict(name="Multan", lat=30.20, lon=71.47),
    dict(name="Gwadar", lat=25.12, lon=62.32),    dict(name="Gilgit", lat=35.92, lon=74.31),
]
MIN_ELEV = 10            # degrees above horizon for a usable pass
ALERT_WINDOW_MIN = 15    # city-proximity look-ahead
ALERT_RADIUS_KM = 500