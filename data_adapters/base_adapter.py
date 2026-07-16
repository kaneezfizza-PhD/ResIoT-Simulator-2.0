"""
==========================================================
ResIoT Simulator 2.0

Module : base_adapter.py

Author : Kaneez Fizza

Description
-----------
Defines the abstract interface for raw IoT dataset adapters.

Every dataset-specific adapter must implement methods for:

1. Loading data
2. Validating data
3. Detecting candidate fault events
4. Converting detected events into ResIoT-compatible events

This allows ResIoT to support heterogeneous IoT datasets
without modifying the core multi-agent environment.
==========================================================
"""

from abc import ABC, abstractmethod
from pathlib import Path


class BaseDataAdapter(ABC):

    # ======================================================
    # Constructor
    # ======================================================

    # ======================================================
    # Constructor
    # ======================================================

    def __init__(self, filepath):

        # ------------------------------------------
        # Determine ResIoT project root
        #
        # base_adapter.py is located inside:
        # project_root/data_adapters/base_adapter.py
        #
        # Therefore:
        # parent        -> data_adapters/
        # parent.parent -> project root/
        # ------------------------------------------

        self.project_root = (
            Path(__file__).resolve().parent.parent
        )

        # ------------------------------------------
        # Convert supplied filepath to Path
        # ------------------------------------------

        input_path = Path(filepath)

        # ------------------------------------------
        # Resolve filepath
        #
        # Absolute paths are used directly.
        # Relative paths are resolved from the
        # ResIoT project root.
        # ------------------------------------------

        if input_path.is_absolute():

            self.filepath = input_path

        else:

            self.filepath = (
                    self.project_root / input_path
            ).resolve()

        self.data = None

        self.detected_events = []

        # ------------------------------------------
        # Check that input file exists
        # ------------------------------------------

        if not self.filepath.exists():
            raise FileNotFoundError(

                "\nInput file not found.\n"
                f"Requested path : {filepath}\n"
                f"Resolved path  : {self.filepath}\n"
                f"Project root   : {self.project_root}"

            )

    # ======================================================
    # Load Dataset
    # ======================================================

    @abstractmethod
    def load_data(self):
        """
        Load the raw dataset.

        Must set:

            self.data

        and return the loaded dataset.
        """

        pass

    # ======================================================
    # Validate Dataset
    # ======================================================

    @abstractmethod
    def validate_data(self):
        """
        Validate the structure and content of the dataset.

        Examples:

        - Check that the dataset is not empty
        - Check that numerical measurement columns exist
        - Check timestamp columns if configured
        """

        pass

    # ======================================================
    # Detect Fault Events
    # ======================================================

    @abstractmethod
    def detect_events(self):
        """
        Analyse the raw dataset and identify candidate
        anomaly or fault events.

        Must return a list of detected event dictionaries.
        """

        pass

    # ======================================================
    # Convert to ResIoT Events
    # ======================================================

    @abstractmethod
    def generate_resiot_events(self):
        """
        Convert detected events into the standard event
        format expected by the ResIoT simulator.
        """

        pass

    # ======================================================
    # Run Complete Adapter Pipeline
    # ======================================================

    def process(self):

        print()

        print("=" * 60)

        print(
            f"Processing Dataset with "
            f"{self.__class__.__name__}"
        )

        print("=" * 60)

        # ------------------------------------------
        # Step 1: Load
        # ------------------------------------------

        self.load_data()

        # ------------------------------------------
        # Step 2: Validate
        # ------------------------------------------

        self.validate_data()

        # ------------------------------------------
        # Step 3: Detect events
        # ------------------------------------------

        self.detect_events()

        # ------------------------------------------
        # Step 4: Convert to ResIoT events
        # ------------------------------------------

        events = self.generate_resiot_events()

        print()

        print("=" * 60)

        print("Adapter Processing Completed")

        print(
            f"Detected Events : {len(events)}"
        )

        print("=" * 60)

        return events