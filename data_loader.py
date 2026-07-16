"""
==========================================================
ResIoT Simulator 2.0

Module : data_loader.py

Author : Kaneez Fizza

Description
-----------
Loads a user-provided labelled fault dataset and converts
each row into a fault event that can be processed by the
existing ResIoT simulation environment.
==========================================================
"""

from pathlib import Path
import pandas as pd

from failures import get_fault, list_faults


class UserDataLoader:
    """
    Loads labelled fault-event data from a CSV file.

    Required column:
        Fault

    Optional columns:
        Timestamp
        DeviceID
        Severity
    """

    REQUIRED_COLUMNS = ["Fault"]

    # ======================================================
    # Constructor
    # ======================================================

    def __init__(self, filepath):

        self.filepath = Path(filepath)

        # ------------------------------------------
        # Check file exists
        # ------------------------------------------

        if not self.filepath.exists():

            raise FileNotFoundError(
                f"Input file not found: {self.filepath}"
            )

        # ------------------------------------------
        # Check file type
        # ------------------------------------------

        if self.filepath.suffix.lower() != ".csv":

            raise ValueError(
                "Currently, only CSV input files are supported."
            )

        # ------------------------------------------
        # Load CSV
        # ------------------------------------------

        self.data = pd.read_csv(
            self.filepath
        )

        # ------------------------------------------
        # Validate dataset
        # ------------------------------------------

        self._validate()

    # ======================================================
    # Validate Input Dataset
    # ======================================================

    def _validate(self):

        # ------------------------------------------
        # Check required columns
        # ------------------------------------------

        missing_columns = [

            column

            for column in self.REQUIRED_COLUMNS

            if column not in self.data.columns

        ]

        if missing_columns:

            raise ValueError(

                "Input CSV is missing required "
                f"columns: {missing_columns}"

            )

        # ------------------------------------------
        # Check empty dataset
        # ------------------------------------------

        if self.data.empty:

            raise ValueError(
                "The input CSV file contains no rows."
            )

        # ------------------------------------------
        # Check fault names
        # ------------------------------------------

        valid_faults = set(
            list_faults()
        )

        invalid_faults = [

            fault

            for fault in self.data["Fault"].dropna().unique()

            if fault not in valid_faults

        ]

        if invalid_faults:

            raise ValueError(

                "Unknown fault names found in CSV: "
                f"{invalid_faults}\n"
                "Valid fault names are: "
                f"{sorted(valid_faults)}"

            )

        print()
        print("=" * 60)
        print("User Dataset Loaded Successfully")
        print("=" * 60)

        print(
            f"File    : {self.filepath}"
        )

        print(
            f"Rows    : {len(self.data)}"
        )

        print(
            f"Columns : {list(self.data.columns)}"
        )

        print("=" * 60)

    # ======================================================
    # Generate Fault Events
    # ======================================================

    def generate_events(self):

        events = []

        for index, row in self.data.iterrows():

            # --------------------------------------
            # Retrieve existing simulator fault
            # --------------------------------------

            fault = get_fault(
                row["Fault"]
            )

            # --------------------------------------
            # Create event
            # --------------------------------------

            event = {

                "episode":
                    index + 1,

                "fault":
                    fault,

                "source":
                    "user_data"

            }

            # --------------------------------------
            # Preserve optional metadata
            # --------------------------------------

            if "Timestamp" in self.data.columns:

                event["timestamp"] = (
                    row["Timestamp"]
                )

            if "DeviceID" in self.data.columns:

                event["device_id"] = (
                    row["DeviceID"]
                )

            if "Severity" in self.data.columns:

                event["input_severity"] = (
                    row["Severity"]
                )

            events.append(
                event
            )

        return events

# ==========================================================
# Test
# ==========================================================

if __name__ == "__main__":

    print("Starting data loader test...")

    loader = UserDataLoader(
        "input/example_fault_events.csv"
    )

    events = loader.generate_events()

    print()
    print("Generated Fault Events")
    print("-" * 60)

    for event in events:

        print(
            f"Episode: {event['episode']} | "
            f"Fault: {event['fault'].name} | "
            f"Stage: {event['fault'].stage} | "
            f"Device: {event.get('device_id', 'N/A')}"
        )