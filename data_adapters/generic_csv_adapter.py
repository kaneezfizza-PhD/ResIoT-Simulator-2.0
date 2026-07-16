"""
==========================================================
ResIoT Simulator 2.0

Module : generic_csv_adapter.py

Author : Kaneez Fizza

Description
-----------
Generic adapter for raw IoT CSV datasets.

The adapter:

1. Loads raw CSV data
2. Identifies numerical measurement columns
3. Detects anomalous observations using a rolling z-score
4. Groups simultaneous anomalies into fault events
5. Maps detected anomalies to existing ResIoT fault types

This adapter provides generic raw-data support when no
dataset-specific adapter is available.
==========================================================
"""

import numpy as np
import pandas as pd

from data_adapters.base_adapter import BaseDataAdapter
from failures import get_fault


class GenericCSVAdapter(BaseDataAdapter):

    # ======================================================
    # Constructor
    # ======================================================

    # ======================================================
    # Constructor
    # ======================================================

    # ======================================================
    # Constructor
    # ======================================================

    def __init__(
            self,
            filepath,
            timestamp_column=None,
            device_column=None,
            window_size=20,
            z_threshold=3.0,
            drift_threshold=2.0,
            drift_min_points=4,
            packet_loss_value=0,
            packet_delay_threshold=500,
            gateway_failure_value=0,
            analytics_failure_value=0,
            model_error_threshold=0.30,
            model_drift_min_points=4
    ):

        super().__init__(
            filepath
        )

        # --------------------------------------------------
        # General dataset configuration
        # --------------------------------------------------

        self.timestamp_column = (
            timestamp_column
        )

        self.device_column = (
            device_column
        )

        # --------------------------------------------------
        # AS1 configuration
        # --------------------------------------------------

        self.window_size = (
            window_size
        )

        self.z_threshold = (
            z_threshold
        )

        self.drift_threshold = (
            drift_threshold
        )

        self.drift_min_points = (
            drift_min_points
        )

        # --------------------------------------------------
        # AS2 configuration
        # --------------------------------------------------

        self.packet_loss_value = (
            packet_loss_value
        )

        self.packet_delay_threshold = (
            packet_delay_threshold
        )

        self.gateway_failure_value = (
            gateway_failure_value
        )

        # --------------------------------------------------
        # AS3 configuration
        # --------------------------------------------------

        self.analytics_failure_value = (
            analytics_failure_value
        )

        self.model_error_threshold = (
            model_error_threshold
        )

        self.model_drift_min_points = (
            model_drift_min_points
        )

        # --------------------------------------------------
        # Known AS3 lifecycle monitoring columns
        # --------------------------------------------------

        self.as3_columns = {

            "AnalyticsStatus",

            "ModelError"

        }

        # --------------------------------------------------
        # AS4 configuration
        # --------------------------------------------------

        self.information_delay_threshold = 5.0

        # --------------------------------------------------
        # Known AS4 lifecycle monitoring columns
        # --------------------------------------------------

        self.as4_columns = {

            "InformationLatency",

            "InformationStatus"

        }

        # --------------------------------------------------
        # AS5 configuration
        # --------------------------------------------------

        self.actuator_failure_value = 0

        # --------------------------------------------------
        # Known AS5 lifecycle monitoring columns
        # --------------------------------------------------

        self.as5_columns = {

            "ActuatorStatus"

        }

        # --------------------------------------------------
        # Column groups
        # --------------------------------------------------

        self.numeric_columns = []

        self.sensor_columns = []

        self.detected_events = []

        # --------------------------------------------------
        # Known AS2 lifecycle monitoring columns
        # --------------------------------------------------

        self.as2_columns = {

            "PacketReceived",

            "PacketLatency",

            "GatewayStatus"

        }

        # --------------------------------------------------
        # Column groups
        # --------------------------------------------------

        self.numeric_columns = []

        self.sensor_columns = []

        self.detected_events = []

        # --------------------------------------------------
        # Known AS2 lifecycle monitoring columns
        # --------------------------------------------------

        self.as2_columns = {

            "PacketReceived",

            "PacketLatency",

            "GatewayStatus"

        }
    # ======================================================
    # Load Raw CSV
    # ======================================================

    def load_data(self):

        # ------------------------------------------
        # Check file type
        # ------------------------------------------

        if (
            self.filepath.suffix.lower()
            != ".csv"
        ):

            raise ValueError(

                "GenericCSVAdapter currently "
                "supports CSV files only."

            )

        # ------------------------------------------
        # Load dataset
        # ------------------------------------------

        self.data = pd.read_csv(
            self.filepath
        )

        print()

        print(
            f"Loaded File : {self.filepath}"
        )

        print(
            f"Rows        : {len(self.data)}"
        )

        print(
            f"Columns     : {len(self.data.columns)}"
        )

        return self.data

    # ======================================================
    # Validate Raw Dataset
    # ======================================================

    # ======================================================
    # Validate Dataset
    # ======================================================

    def validate_data(self):

        # --------------------------------------------------
        # Check that data has been loaded
        # --------------------------------------------------

        if self.data is None:
            raise ValueError(
                "Dataset has not been loaded."
            )

        # --------------------------------------------------
        # Check that dataset is not empty
        # --------------------------------------------------

        if self.data.empty:
            raise ValueError(
                "The input dataset is empty."
            )

        # --------------------------------------------------
        # Validate configured timestamp column
        # --------------------------------------------------

        if self.timestamp_column is not None:

            if (
                    self.timestamp_column
                    not in self.data.columns
            ):
                raise ValueError(

                    f"Timestamp column "
                    f"'{self.timestamp_column}' "
                    f"not found in dataset."

                )

        # --------------------------------------------------
        # Validate configured device column
        # --------------------------------------------------

        if self.device_column is not None:

            if (
                    self.device_column
                    not in self.data.columns
            ):
                raise ValueError(

                    f"Device column "
                    f"'{self.device_column}' "
                    f"not found in dataset."

                )

        # --------------------------------------------------
        # Identify all numerical columns
        # --------------------------------------------------

        self.numeric_columns = (

            self.data

            .select_dtypes(
                include="number"
            )

            .columns

            .tolist()

        )

        # --------------------------------------------------
        # Remove lifecycle monitoring columns from AS1
        #
        # These columns describe communication/system
        # behaviour rather than sensor measurements.
        # --------------------------------------------------

        lifecycle_columns = (

                self.as2_columns
                |
                self.as3_columns

        )

        self.sensor_columns = [

            column

            for column in self.numeric_columns

            if column
               not in lifecycle_columns

        ]

        # --------------------------------------------------
        # Check that at least one usable column exists
        # --------------------------------------------------

        if (
                len(self.sensor_columns) == 0
                and
                not any(
                    column in self.data.columns
                    for column in (
                            self.as2_columns
                            |
                            self.as3_columns
                    )
                )
        ):
            raise ValueError(
                "No supported AS1, AS2, or AS3 "
                "dataset columns found."
            )

        # --------------------------------------------------
        # Print validation summary
        # --------------------------------------------------

        print()

        print(
            "Dataset Validation Successful"
        )

        print()

        print(
            "AS1 Numerical Measurement Columns:"
        )

        if self.sensor_columns:

            for column in self.sensor_columns:
                print(
                    f"  - {column}"
                )

        else:

            print(
                "  None"
            )

        print()

        print(
            "AS2 Communication Columns Found:"
        )

        as2_found = False

        for column in sorted(
                self.as2_columns
        ):

            if column in self.data.columns:
                print(
                    f"  - {column}"
                )

                as2_found = True

        if not as2_found:
            print(
                "  None"
            )

        print()

        print(
            "AS3 Analytics Columns Found:"
        )

        as3_found = False

        for column in sorted(
                self.as3_columns
        ):

            if column in self.data.columns:
                print(
                    f"  - {column}"
                )

                as3_found = True

        if not as3_found:
            print(
                "  None"
            )

        # ======================================================
        # AS4 Information Transmission Columns
        # ======================================================

        # ======================================================
        # AS4 Information Transmission Columns
        # ======================================================

        possible_as4 = [

            "InformationStatus",
            "InformationLatency"

        ]

        for col in possible_as4:

            if col in self.data.columns:
                self.as4_columns.add(col)

        if self.as4_columns:

            print()

            print("AS4 Information Transmission Columns Found:")

            for c in self.as4_columns:
                print(f"  - {c}")

        # ======================================================
        # AS5 Actuation Columns
        # ======================================================

        possible_as5 = [

            "ActuatorStatus"

        ]

        for col in possible_as5:

            if col in self.data.columns:
                self.as5_columns.add(col)

        if self.as5_columns:

            print()

            print("AS5 Actuation Columns Found:")

            for c in self.as5_columns:
                print(f"  - {c}")

        return True


    def _add_event_metadata(
            self,
            event,
            index
    ):

        # ------------------------------------------
        # Preserve timestamp
        # ------------------------------------------

        if self.timestamp_column is not None:
            event["timestamp"] = (

                self.data.loc[
                    index,
                    self.timestamp_column
                ]

            )

        # ------------------------------------------
        # Preserve device identifier
        # ------------------------------------------

        if self.device_column is not None:
            event["device_id"] = (

                self.data.loc[
                    index,
                    self.device_column
                ]

            )

        return event

    # ======================================================
    # Create AS2 Fault Event
    # ======================================================

    def _create_as2_event(
            self,
            row_index,
            fault_name,
            measurement,
            value,
            detection_method
    ):

        event = {

            "row_index":
                int(row_index),

            "measurement":
                measurement,

            "value":
                value,

            "z_score":
                np.nan,

            "detected_fault":
                fault_name,

            "stage":
                "AS2",

            "detection_method":
                detection_method,

            "source":
                "raw_iot_data"

        }

        event = self._add_event_metadata(

            event,

            row_index

        )

        return event

    # ======================================================
    # Create AS3 Fault Event
    # ======================================================

    def _create_as3_event(
            self,
            row_index,
            fault_name,
            measurement,
            value,
            detection_method,
            **extra_metadata
    ):

        event = {

            "row_index": int(row_index),

            "measurement": measurement,

            "value": value,

            "z_score": None,

            "detected_fault": fault_name,

            "stage": "AS3",

            "detection_method": detection_method,

            "source": "raw_iot_data"

        }

        # Add optional metadata
        event.update(extra_metadata)

        # Add timestamp and device information
        event = self._add_event_metadata(
            event,
            row_index
        )

        return event

    # ======================================================
    # Create AS4 Event
    # ======================================================

    def _create_as4_event(
            self,
            row_index,
            fault_name,
            measurement,
            value,
            detection_method
    ):

        event = {

            "row_index": int(row_index),

            "measurement": measurement,

            "value": value,

            "detected_fault": fault_name,

            "stage": "AS4",

            "detection_method": detection_method,

            "source": "raw_iot_data"

        }

        event = self._add_event_metadata(
            event,
            row_index
        )

        return event

    # ======================================================
    # Create AS5 Event
    # ======================================================

    def _create_as5_event(
            self,
            row_index,
            fault_name,
            measurement,
            value,
            detection_method
    ):

        event = {

            "row_index": int(row_index),

            "measurement": measurement,

            "value": value,

            "detected_fault": fault_name,

            "stage": "AS5",

            "detection_method": detection_method,

            "source": "raw_iot_data"

        }

        event = self._add_event_metadata(
            event,
            row_index
        )

        return event

    # ======================================================
    # Detect AS2 Data Transmission Faults
    # ======================================================

    def detect_as2_events(self):

        print()

        print(
            "Detecting AS2 data transmission faults..."
        )

        print(
            "Supported faults: "
            "CommunicationLoss, PacketDelay, "
            "GatewayFailure"
        )

        as2_events = []

        # ==================================================
        # AS2 Fault 1: CommunicationLoss
        #
        # PacketReceived = 0
        # ==================================================

        if "PacketReceived" in self.data.columns:

            packet_received = pd.to_numeric(

                self.data["PacketReceived"],

                errors="coerce"

            )

            communication_loss_indices = (

                packet_received[

                    packet_received
                    == self.packet_loss_value

                    ]

                .index

                .tolist()

            )

            for row_index in communication_loss_indices:
                event = self._create_as2_event(

                    row_index=row_index,

                    fault_name="CommunicationLoss",

                    measurement="PacketReceived",

                    value=float(
                        packet_received.loc[
                            row_index
                        ]
                    ),

                    detection_method=(
                        "packet_not_received"
                    )

                )

                as2_events.append(
                    event
                )

        # ==================================================
        # AS2 Fault 2: PacketDelay
        #
        # PacketLatency > configured threshold
        # ==================================================

        if "PacketLatency" in self.data.columns:

            packet_latency = pd.to_numeric(

                self.data["PacketLatency"],

                errors="coerce"

            )

            packet_delay_indices = (

                packet_latency[

                    packet_latency
                    > self.packet_delay_threshold

                    ]

                .index

                .tolist()

            )

            for row_index in packet_delay_indices:
                event = self._create_as2_event(

                    row_index=row_index,

                    fault_name="PacketDelay",

                    measurement="PacketLatency",

                    value=float(

                        packet_latency.loc[
                            row_index
                        ]

                    ),

                    detection_method=(
                        "latency_threshold_exceeded"
                    )

                )

                as2_events.append(
                    event
                )

        # ==================================================
        # AS2 Fault 3: GatewayFailure
        #
        # GatewayStatus = 0
        # ==================================================

        if "GatewayStatus" in self.data.columns:

            gateway_status = pd.to_numeric(

                self.data["GatewayStatus"],

                errors="coerce"

            )

            gateway_failure_indices = (

                gateway_status[

                    gateway_status
                    == self.gateway_failure_value

                    ]

                .index

                .tolist()

            )

            for row_index in gateway_failure_indices:
                event = self._create_as2_event(

                    row_index=row_index,

                    fault_name="GatewayFailure",

                    measurement="GatewayStatus",

                    value=float(

                        gateway_status.loc[
                            row_index
                        ]

                    ),

                    detection_method=(
                        "gateway_unavailable"
                    )

                )

                as2_events.append(
                    event
                )

        # ==================================================
        # Print AS2 Summary
        # ==================================================

        fault_counts = {

            "CommunicationLoss": 0,

            "PacketDelay": 0,

            "GatewayFailure": 0

        }

        for event in as2_events:
            fault_name = (

                event[
                    "detected_fault"
                ]

            )

            fault_counts[
                fault_name
            ] += 1

        print()

        print("=" * 60)

        print(
            "AS2 Data Transmission Fault Detection Summary"
        )

        print("=" * 60)

        print(

            f"CommunicationLoss : "
            f"{fault_counts['CommunicationLoss']}"

        )

        print(

            f"PacketDelay       : "
            f"{fault_counts['PacketDelay']}"

        )

        print(

            f"GatewayFailure    : "
            f"{fault_counts['GatewayFailure']}"

        )

        print("-" * 60)

        print(

            f"Total AS2 Fault Events : "
            f"{len(as2_events)}"

        )

        print("=" * 60)

        return as2_events

    # ======================================================
    # Detect AS3 Data Analytics Faults
    # ======================================================

    def detect_as3_events(self):

        print()

        print(
            "Detecting AS3 data analytics faults..."
        )

        print(
            "Supported faults: "
            "AnalyticsFailure, ModelDrift"
        )

        as3_events = []

        # ==================================================
        # AS3 Fault 1: AnalyticsFailure
        #
        # AnalyticsStatus = 0
        # ==================================================

        if "AnalyticsStatus" in self.data.columns:

            analytics_status = pd.to_numeric(

                self.data["AnalyticsStatus"],

                errors="coerce"

            )

            failure_indices = (

                analytics_status[

                    analytics_status
                    == self.analytics_failure_value

                    ]

                .index

                .tolist()

            )

            for row_index in failure_indices:
                event = self._create_as3_event(

                    row_index=row_index,

                    fault_name="AnalyticsFailure",

                    measurement="AnalyticsStatus",

                    value=float(

                        analytics_status.loc[
                            row_index
                        ]

                    ),

                    detection_method=(
                        "analytics_service_unavailable"
                    )

                )

                as3_events.append(
                    event
                )

        # ==================================================
        # AS3 Fault 2: ModelDrift
        #
        # ModelError must remain above the configured
        # threshold for several consecutive observations.
        #
        # One sustained sequence is represented as one
        # ModelDrift fault event.
        # ==================================================

        if "ModelError" in self.data.columns:

            model_error = pd.to_numeric(

                self.data["ModelError"],

                errors="coerce"

            )

            above_threshold = (

                    model_error
                    > self.model_error_threshold

            )

            position = 0

            while position < len(
                    model_error
            ):

                # --------------------------------------
                # Skip normal observations
                # --------------------------------------

                if not bool(

                        above_threshold.iloc[
                            position
                        ]

                ):
                    position += 1

                    continue

                # --------------------------------------
                # Start possible drift sequence
                # --------------------------------------

                start_position = position

                end_position = position

                # --------------------------------------
                # Extend consecutive abnormal sequence
                # --------------------------------------

                while (

                        end_position + 1
                        < len(model_error)

                        and

                        bool(

                            above_threshold.iloc[
                                end_position + 1
                            ]

                        )

                ):
                    end_position += 1

                sequence_length = (

                        end_position
                        - start_position
                        + 1

                )

                # --------------------------------------
                # Register sustained model degradation
                # --------------------------------------

                if (

                        sequence_length
                        >= self.model_drift_min_points

                ):
                    drift_indices = (

                        model_error.index[

                            start_position:
                            end_position + 1

                        ]

                        .tolist()

                    )

                    event_index = (

                        drift_indices[0]

                    )

                    mean_model_error = float(

                        model_error.loc[
                            drift_indices
                        ].mean()

                    )

                    event = self._create_as3_event(

                        row_index=event_index,

                        fault_name="ModelDrift",

                        measurement="ModelError",

                        value=float(

                            model_error.loc[
                                event_index
                            ]

                        ),

                        detection_method=(
                            "sustained_model_error"
                        ),

                        drift_start=int(
                            drift_indices[0]
                        ),

                        drift_end=int(
                            drift_indices[-1]
                        ),

                        drift_length=int(
                            sequence_length
                        ),

                        mean_model_error=(
                            mean_model_error
                        )

                    )

                    as3_events.append(
                        event
                    )

                # --------------------------------------
                # Continue after examined sequence
                # --------------------------------------

                position = (
                        end_position + 1
                )

        # ==================================================
        # AS3 Summary
        # ==================================================

        fault_counts = {

            "AnalyticsFailure": 0,

            "ModelDrift": 0

        }

        for event in as3_events:
            fault_name = (

                event[
                    "detected_fault"
                ]

            )

            fault_counts[
                fault_name
            ] += 1

        print()

        print("=" * 60)

        print(
            "AS3 Data Analytics Fault Detection Summary"
        )

        print("=" * 60)

        print(

            f"AnalyticsFailure : "
            f"{fault_counts['AnalyticsFailure']}"

        )

        print(

            f"ModelDrift       : "
            f"{fault_counts['ModelDrift']}"

        )

        print("-" * 60)

        print(

            f"Total AS3 Fault Events : "
            f"{len(as3_events)}"

        )

        print("=" * 60)

        return as3_events

    # ======================================================
    # Detect AS4 Information Transmission Faults
    # ======================================================

    def detect_as4_events(self):

        if not self.as4_columns:
            return []

        print()

        print("Detecting AS4 information transmission faults...")

        print("Supported faults: InformationDelay")

        as4_events = []

        information_delay = 0

        # ------------------------------------------
        # Information latency
        # ------------------------------------------

        if "InformationLatency" in self.data.columns:

            for idx, value in self.data["InformationLatency"].items():

                if value > self.information_delay_threshold:
                    information_delay += 1

                    event = self._create_as4_event(

                        row_index=idx,

                        fault_name="InformationDelay",

                        measurement="InformationLatency",

                        value=value,

                        detection_method="Threshold"

                    )

                    as4_events.append(event)

        print()

        print("=" * 60)

        print("AS4 Information Transmission Fault Detection Summary")

        print("=" * 60)

        print(f"InformationDelay : {information_delay}")

        print("-" * 60)

        print(f"Total AS4 Fault Events : {len(as4_events)}")

        print("=" * 60)

        return as4_events

    # ======================================================
    # Detect AS5 Actuation Faults
    # ======================================================

    def detect_as5_events(self):

        if not self.as5_columns:
            return []

        print()

        print("Detecting AS5 actuation faults...")

        print("Supported faults: ActuatorFailure")

        as5_events = []

        actuator_failure = 0

        if "ActuatorStatus" in self.data.columns:

            for idx, value in self.data["ActuatorStatus"].items():

                if str(value).lower() in [

                    "failed",
                    "fault",
                    "failure",
                    "off"

                ] or value == 0:
                    actuator_failure += 1

                    event = self._create_as5_event(

                        row_index=idx,

                        fault_name="ActuatorFailure",

                        measurement="ActuatorStatus",

                        value=value,

                        detection_method="Status"

                    )

                    as5_events.append(event)

        print()

        print("=" * 60)

        print("AS5 Actuation Fault Detection Summary")

        print("=" * 60)

        print(f"ActuatorFailure : {actuator_failure}")

        print("-" * 60)

        print(f"Total AS5 Fault Events : {len(as5_events)}")

        print("=" * 60)

        return as5_events
    def detect_events(self):

        print()

        print(
            "Detecting AS1 sensing faults..."
        )

        print(
            "Supported faults: "
            "SensorDrift, SensorNoise, MissingData"
        )

        self.detected_events = []

        # --------------------------------------------------
        # Track points already assigned to a fault
        #
        # Format:
        # (row_index, measurement_column)
        # --------------------------------------------------

        classified_points = set()

        # ==================================================
        # Process every numerical measurement column
        # ==================================================

        for column in self.sensor_columns:

            print()

            print(
                f"Analysing measurement: {column}"
            )

            # ------------------------------------------
            # Convert measurement to numeric values
            # ------------------------------------------

            series = pd.to_numeric(

                self.data[column],

                errors="coerce"

            )

            # ==================================================
            # AS1 Fault 1: MissingData
            # ==================================================

            missing_indices = (

                series[
                    series.isna()
                ]

                .index

                .tolist()

            )

            for row_index in missing_indices:
                event = {

                    "row_index":
                        int(row_index),

                    "measurement":
                        column,

                    "value":
                        np.nan,

                    "z_score":
                        np.nan,

                    "detected_fault":
                        "MissingData",

                    "stage":
                        "AS1",

                    "detection_method":
                        "missing_value",

                    "source":
                        "raw_iot_data"

                }

                event = self._add_event_metadata(

                    event,

                    row_index

                )

                self.detected_events.append(
                    event
                )

                classified_points.add(

                    (
                        int(row_index),
                        column
                    )

                )

            # ==================================================
            # Create Historical Rolling Baseline
            #
            # shift(1) is important:
            # the current observation must not influence
            # its own reference baseline.
            # ==================================================

            rolling_mean = (

                series

                .rolling(

                    window=self.window_size,

                    min_periods=self.window_size

                )

                .mean()

                .shift(1)

            )

            rolling_std = (

                series

                .rolling(

                    window=self.window_size,

                    min_periods=self.window_size

                )

                .std()

                .shift(1)

            )

            # ------------------------------------------
            # Prevent division by zero
            # ------------------------------------------

            rolling_std = (

                rolling_std.replace(
                    0,
                    np.nan
                )

            )

            # ==================================================
            # Calculate Signed and Absolute Z-Scores
            # ==================================================

            signed_z_scores = (

                    (
                            series
                            - rolling_mean
                    )

                    / rolling_std

            )

            absolute_z_scores = (

                signed_z_scores.abs()

            )

            # ==================================================
            # AS1 Fault 2: SensorDrift
            #
            # A drift is a sustained deviation in the same
            # direction for several consecutive observations.
            #
            # IMPORTANT:
            # Detect drift before noise so points belonging
            # to a drift are not classified as isolated spikes.
            # ==================================================

            position = 0

            while position < len(series):

                # --------------------------------------
                # Check whether current point exceeds
                # the drift threshold
                # --------------------------------------

                current_score = (

                    absolute_z_scores.iloc[
                        position
                    ]

                )

                if (

                        pd.isna(current_score)

                        or

                        current_score
                        < self.drift_threshold

                ):
                    position += 1

                    continue

                # --------------------------------------
                # Start possible drift sequence
                # --------------------------------------

                start_position = position

                current_direction = np.sign(

                    signed_z_scores.iloc[
                        position
                    ]

                )

                end_position = position

                # --------------------------------------
                # Extend while consecutive points:
                #
                # 1. remain above drift threshold
                # 2. deviate in the same direction
                # --------------------------------------

                while (

                        end_position + 1
                        < len(series)

                ):

                    next_position = (

                            end_position + 1

                    )

                    next_score = (

                        absolute_z_scores.iloc[
                            next_position
                        ]

                    )

                    next_direction = np.sign(

                        signed_z_scores.iloc[
                            next_position
                        ]

                    )

                    if pd.isna(next_score):
                        break

                    if (

                            next_score
                            >= self.drift_threshold

                            and

                            next_direction
                            == current_direction

                    ):

                        end_position = (
                            next_position
                        )

                    else:

                        break

                # --------------------------------------
                # Calculate sustained sequence length
                # --------------------------------------

                sequence_length = (

                        end_position
                        - start_position
                        + 1

                )

                # --------------------------------------
                # Register only sufficiently long
                # sequences as SensorDrift
                # --------------------------------------

                if (

                        sequence_length
                        >= self.drift_min_points

                ):

                    drift_indices = (

                        series.index[

                            start_position:
                            end_position + 1

                        ]

                        .tolist()

                    )

                    event_index = (

                        drift_indices[0]

                    )

                    drift_scores = (

                        absolute_z_scores.loc[
                            drift_indices
                        ]

                    )

                    event = {

                        "row_index":
                            int(event_index),

                        "measurement":
                            column,

                        "value":
                            series.loc[
                                event_index
                            ],

                        "z_score":
                            float(
                                drift_scores.mean()
                            ),

                        "detected_fault":
                            "SensorDrift",

                        "stage":
                            "AS1",

                        "detection_method":
                            "sustained_deviation",

                        "source":
                            "raw_iot_data",

                        "drift_start":
                            int(
                                drift_indices[0]
                            ),

                        "drift_end":
                            int(
                                drift_indices[-1]
                            ),

                        "drift_length":
                            int(
                                sequence_length
                            )

                    }

                    event = self._add_event_metadata(

                        event,

                        event_index

                    )

                    self.detected_events.append(
                        event
                    )

                    # ----------------------------------
                    # Prevent drift observations from
                    # later becoming SensorNoise events
                    # ----------------------------------

                    for drift_index in drift_indices:
                        classified_points.add(

                            (
                                int(drift_index),
                                column
                            )

                        )

                # --------------------------------------
                # Continue after examined sequence
                # --------------------------------------

                position = (
                        end_position + 1
                )

            # ==================================================
            # AS1 Fault 3: SensorNoise
            #
            # Any remaining large isolated deviation is
            # treated as SensorNoise.
            # ==================================================

            noise_indices = (

                absolute_z_scores[

                    absolute_z_scores
                    >= self.z_threshold

                    ]

                .index

                .tolist()

            )

            for row_index in noise_indices:

                # --------------------------------------
                # Skip observations already classified
                # as MissingData or SensorDrift
                # --------------------------------------

                if (

                        (
                                int(row_index),
                                column
                        )

                        in classified_points

                ):
                    continue

                event = {

                    "row_index":
                        int(row_index),

                    "measurement":
                        column,

                    "value":
                        float(
                            series.loc[
                                row_index
                            ]
                        ),

                    "z_score":
                        float(
                            absolute_z_scores.loc[
                                row_index
                            ]
                        ),

                    "detected_fault":
                        "SensorNoise",

                    "stage":
                        "AS1",

                    "detection_method":
                        "isolated_zscore_outlier",

                    "source":
                        "raw_iot_data"

                }

                event = self._add_event_metadata(

                    event,

                    row_index

                )

                self.detected_events.append(
                    event
                )

                classified_points.add(

                    (
                        int(row_index),
                        column
                    )

                )

        # ==================================================
        # Sort Events by Original Dataset Position
        # ==================================================

        self.detected_events.sort(

            key=lambda event: (

                event["row_index"],

                event["measurement"]

            )

        )

        # ==================================================
        # AS1 Detection Summary
        # ==================================================

        fault_counts = {

            "SensorDrift": 0,

            "SensorNoise": 0,

            "MissingData": 0

        }

        for event in self.detected_events:

            fault_name = (

                event[
                    "detected_fault"
                ]

            )

            if fault_name in fault_counts:
                fault_counts[
                    fault_name
                ] += 1

        print()

        print("=" * 60)

        print(
            "AS1 Sensing Fault Detection Summary"
        )

        print("=" * 60)

        print(

            f"SensorDrift : "
            f"{fault_counts['SensorDrift']}"

        )

        print(

            f"SensorNoise : "
            f"{fault_counts['SensorNoise']}"

        )

        print(

            f"MissingData : "
            f"{fault_counts['MissingData']}"

        )

        print("-" * 60)

        print(

            f"Total AS1 Fault Events : "
            f"{sum(fault_counts.values())}"

        )

        print("=" * 60)

        # ==================================================
        # Detect AS2 Faults
        # ==================================================

        as2_events = (

            self.detect_as2_events()

        )

        self.detected_events.extend(

            as2_events

        )

        # ==================================================
        # Detect AS3 Faults
        # ==================================================

        as3_events = (

            self.detect_as3_events()

        )

        self.detected_events.extend(

            as3_events

        )

        # ------------------------------------------
        # AS4
        # ------------------------------------------

        as4_events = self.detect_as4_events()

        self.detected_events.extend(as4_events)

        # ------------------------------------------
        # AS5
        # ------------------------------------------

        as5_events = self.detect_as5_events()

        self.detected_events.extend(as5_events)

        # ==================================================
        # Sort All Lifecycle Fault Events
        # ==================================================

        self.detected_events.sort(

            key=lambda event: (

                event["row_index"],

                event["stage"],

                event["measurement"]

            )

        )

        # ==================================================
        # Overall Detection Summary
        # ==================================================

        print()

        print("=" * 60)

        print("Overall Raw IoT Fault Detection Summary")

        print("=" * 60)

        print(f"AS1 Fault Events : {len([e for e in self.detected_events if e['stage'] == 'AS1'])}")

        print(f"AS2 Fault Events : {len([e for e in self.detected_events if e['stage'] == 'AS2'])}")

        print(f"AS3 Fault Events : {len([e for e in self.detected_events if e['stage'] == 'AS3'])}")

        print(f"AS4 Fault Events : {len([e for e in self.detected_events if e['stage'] == 'AS4'])}")

        print(f"AS5 Fault Events : {len([e for e in self.detected_events if e['stage'] == 'AS5'])}")

        print("-" * 60)

        print(f"Total Fault Events : {len(self.detected_events)}")

        print("=" * 60)
        # ==================================================
        # Sort all events by original dataset position
        # ==================================================

        self.detected_events.sort(

            key=lambda event:
            event["row_index"]

        )

        # ==================================================
        # Print Detection Summary
        # ==================================================

        fault_counts = {}

        for event in self.detected_events:
            fault_name = (
                event["detected_fault"]
            )

            fault_counts[fault_name] = (

                    fault_counts.get(
                        fault_name,
                        0
                    )
                    + 1

            )

        print()

        print("Detection Summary")

        print("-" * 40)

        print(
            f"MissingData  : "
            f"{fault_counts.get('MissingData', 0)}"
        )

        print(
            f"SensorNoise : "
            f"{fault_counts.get('SensorNoise', 0)}"
        )

        print(
            f"SensorDrift : "
            f"{fault_counts.get('SensorDrift', 0)}"
        )

        print("-" * 40)

        print(

            f"Total candidate fault events: "
            f"{len(self.detected_events)}"

        )

        return self.detected_events
        # ------------------------------------------
        # Sort events by original row position
        # ------------------------------------------

        self.detected_events.sort(

            key=lambda event:
                event["row_index"]

        )

        print(

            f"Candidate anomalies detected: "
            f"{len(self.detected_events)}"

        )

        return self.detected_events

    # ======================================================
    # Convert to ResIoT-Compatible Events
    # ======================================================

    # ======================================================
    # Convert to ResIoT-Compatible Events
    # ======================================================

    # ======================================================
    # Convert to ResIoT-Compatible Events
    # ======================================================

    def generate_resiot_events(self):

        resiot_events = []

        for episode, event in enumerate(

                self.detected_events,

                start=1

        ):

            # --------------------------------------
            # Retrieve existing ResIoT Fault object
            # --------------------------------------

            fault = get_fault(

                event["detected_fault"]

            )

            # --------------------------------------
            # Create standard ResIoT event
            # --------------------------------------

            resiot_event = {

                "episode":
                    episode,

                "fault":
                    fault,

                "source":
                    event["source"],

                "row_index":
                    event["row_index"],

                "measurement":
                    event["measurement"],

                "observed_value":
                    event["value"],

                "anomaly_score":
                    event.get(
                    "z_score",
                     None
                ),

                "detection_method":
                    event["detection_method"]

            }

            # --------------------------------------
            # Preserve optional metadata
            # --------------------------------------

            optional_fields = [

                "timestamp",

                "device_id",

                "drift_start",

                "drift_end",

                "drift_length",

                "mean_model_error"

            ]

            for field in optional_fields:

                if field in event:
                    resiot_event[field] = (
                        event[field]
                    )

            resiot_events.append(
                resiot_event
            )

        return resiot_events

# ==========================================================
# Standalone Test
# ==========================================================

if __name__ == "__main__":

    adapter = GenericCSVAdapter(

        filepath=(
            "input/example_raw_iot_data.csv"
        ),

        timestamp_column="Timestamp",

        device_column="DeviceID",

        window_size=20,

        z_threshold=3.0

    )

    events = adapter.process()

    print()

    print("Generated ResIoT Events")

    print("-" * 70)

    for event in events[:20]:

        print(

            f"Episode: "
            f"{event['episode']} | "

            f"Fault: "
            f"{event['fault'].name} | "

            f"Stage: "
            f"{event['fault'].stage} | "

            f"Measurement: "
            f"{event['measurement']} | "

            f"Value: "
            f"{event['observed_value']} | "

            f"Score: "
            f"{event['anomaly_score']:.2f}"

        )