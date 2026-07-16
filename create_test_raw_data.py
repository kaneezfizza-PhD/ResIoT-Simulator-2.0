import numpy as np
import pandas as pd


# ==========================================================
# Reproducibility
# ==========================================================

np.random.seed(42)


# ==========================================================
# Create Normal IoT Dataset
# ==========================================================

rows = 250


data = pd.DataFrame({

    # ------------------------------------------------------
    # General metadata
    # ------------------------------------------------------

    "Timestamp":

        pd.date_range(

            start="2026-07-01 10:00:00",

            periods=rows,

            freq="min"

        ),

    "DeviceID":

        ["IoT_Device_01"] * rows,


    # ------------------------------------------------------
    # AS1: Sensing
    # ------------------------------------------------------

    "Temperature":

        np.random.normal(
            25,
            0.5,
            rows
        ),

    "Pressure":

        np.random.normal(
            100,
            1.0,
            rows
        ),

    "Vibration":

        np.random.normal(
            5,
            0.2,
            rows
        ),


    # ------------------------------------------------------
    # AS2: Data Transmission
    # ------------------------------------------------------

    "PacketReceived":

        np.ones(
            rows,
            dtype=int
        ),

    "PacketLatency":

        np.random.normal(
            100,
            15,
            rows
        ),

    "GatewayStatus":

        np.ones(
            rows,
            dtype=int
        ),


    # ------------------------------------------------------
    # AS3: Data Analytics
    # ------------------------------------------------------

    "AnalyticsStatus":

        np.ones(
            rows,
            dtype=int
        ),

    "ModelError":

        np.random.normal(
            0.10,
            0.02,
            rows
        ),
    # ------------------------------------------------------
    # AS4: Information Transmission
    # ------------------------------------------------------

    "InformationLatency":

        np.random.normal(

            0.5,

            0.1,

            rows

        ),

    # ------------------------------------------------------
    # AS5: Actuation
    # ------------------------------------------------------

    "ActuatorStatus":

        np.ones(

            rows,

            dtype=int

        ),

})


# ==========================================================
# Inject AS1 Faults
# ==========================================================

# SensorNoise
data.loc[
    30,
    "Temperature"
] = 50.0


# MissingData
data.loc[
    60,
    "Vibration"
] = np.nan


# SensorDrift
data.loc[
    90:97,
    "Temperature"
] = (

    data.loc[
        90:97,
        "Temperature"
    ]

    + 4.0

)


# ==========================================================
# Inject AS2 Faults
# ==========================================================

# CommunicationLoss
data.loc[
    120,
    "PacketReceived"
] = 0


# PacketDelay
data.loc[
    140,
    "PacketLatency"
] = 1200.0


# GatewayFailure
data.loc[
    160,
    "GatewayStatus"
] = 0


# ==========================================================
# Inject AS3 Faults
# ==========================================================

# AnalyticsFailure
data.loc[
    180,
    "AnalyticsStatus"
] = 0


# ModelDrift
#
# Sustained increase in model error
data.loc[
    200:207,
    "ModelError"
] = 0.60

# ==========================================================
# Inject AS4 Fault
# ==========================================================

# InformationDelay
data.loc[
    220,
    "InformationLatency"
] = 8.5


# ==========================================================
# Inject AS5 Fault
# ==========================================================

# ActuatorFailure
data.loc[
    235,
    "ActuatorStatus"
] = 0


# ==========================================================
# Save Dataset
# ==========================================================

output_file = (

    "input/"
    "example_raw_iot_data.csv"

)


data.to_csv(

    output_file,

    index=False

)


# ==========================================================
# Print Summary
# ==========================================================

print()

print("=" * 70)

print(
    "AS1 + AS2 + AS3 Multi-Fault Test Dataset Created"
)

print("=" * 70)

print(
    f"File : {output_file}"
)

print(
    f"Rows : {len(data)}"
)

print()

print(
    "Injected Faults"
)

print("-" * 70)

print()

print(
    "AS1 - Sensing"
)

print(
    "  Row 30       : SensorNoise"
)

print(
    "  Row 60       : MissingData"
)

print(
    "  Rows 90-97   : SensorDrift"
)

print()

print(
    "AS2 - Data Transmission"
)

print(
    "  Row 120      : CommunicationLoss"
)

print(
    "  Row 140      : PacketDelay"
)

print(
    "  Row 160      : GatewayFailure"
)

print()

print(
    "AS3 - Data Analytics"
)

print(
    "  Row 180      : AnalyticsFailure"
)

print(
    "  Rows 200-207 : ModelDrift"
)

print()

print("=" * 70)

print()

print(
    "AS4 - Information Transmission"
)

print(
    "  Row 220      : InformationDelay"
)

print()

print(
    "AS5 - Actuation"
)

print(
    "  Row 235      : ActuatorFailure"
)