"""
==========================================================
ResIoT Simulator 2.0

Module 14 : main.py

Author : Kaneez Fizza

Description
-----------
Main entry point for the ResIoT simulator.

Execution Modes

1. Synthetic Fault Simulation
2. User-Provided Labelled Fault Dataset
3. Raw IoT Dataset Analysis

==========================================================
"""

import os
import time

from experiments import ExperimentManager
from plotting import PlotManager


# ==========================================================
# Create Output Directories
# ==========================================================

def create_directories():

    directories = [

        "outputs",

        "outputs/csv",

        "outputs/figures",

        "input"

    ]

    for directory in directories:

        os.makedirs(
            directory,
            exist_ok=True
        )


# ==========================================================
# Banner
# ==========================================================

def banner():

    print()

    print("=" * 70)

    print(
        "        ResIoT Multi-Agent Resilience Simulator 2.0"
    )

    print("=" * 70)

    print("Author  : Kaneez Fizza")

    print("Version : 2.0")

    print("=" * 70)

    print()


# ==========================================================
# Display Execution Menu
# ==========================================================

def display_menu():

    print("Select Execution Mode")

    print("-" * 40)

    print("1. Synthetic Fault Simulation")

    print(
        "2. User-Provided Labelled Fault Dataset"
    )

    print(
        "3. Raw IoT Dataset Analysis"
    )

    print("-" * 40)

    return input(
        "Enter choice [1/2/3]: "
    ).strip()


# ==========================================================
# Mode 1
# Synthetic Simulation
# ==========================================================

def run_synthetic_mode():

    print()

    print("=" * 70)

    print("MODE 1: Synthetic Fault Simulation")

    print("=" * 70)

    manager = ExperimentManager(

        episodes=1000,

        seed=42

    )

    print()

    print("Running Experiments...")

    print()

    # Run complete existing experiment suite
    manager.run_all()

    print()

    print("Experiments Finished")

    # ------------------------------------------------------
    # Generate Figures
    # ------------------------------------------------------

    print()

    print("Generating Figures...")

    plotter = PlotManager(

        csv_dir="outputs/csv",

        fig_dir="outputs/figures"

    )

    plotter.plot_all()

    print()

    print("Figures Generated")

    # ------------------------------------------------------
    # Print Summary
    # ------------------------------------------------------

    manager.print_summary()


# ==========================================================
# Mode 2
# User-Provided Labelled Fault Dataset
# ==========================================================

def run_labelled_data_mode():

    print()

    print("=" * 70)

    print(
        "MODE 2: User-Provided Labelled Fault Dataset"
    )

    print("=" * 70)

    print()

    filepath = input(

        "Enter path to labelled CSV file: "

    ).strip()

    # Remove quotation marks if the user
    # copied the path with quotes
    filepath = filepath.strip(
        "\"'"
    )

    manager = ExperimentManager(

        episodes=1000,

        seed=42

    )

    print()

    rows = manager.run_resiot_from_file(
        filepath
    )

    # ------------------------------------------------------
    # Print Mode 2 Summary
    # ------------------------------------------------------

    if rows:

        total_events = len(rows)

        successful = sum(

            1

            for row in rows

            if row["Success"]

        )

        success_rate = (
            successful / total_events
        )

        mean_mttd = sum(

            row["MTTD"]

            for row in rows

        ) / total_events

        mean_mttr = sum(

            row["MTTR"]

            for row in rows

        ) / total_events

        mean_messages = sum(

            row["Messages"]

            for row in rows

        ) / total_events

        print()

        print("=" * 60)

        print("User Dataset Evaluation Summary")

        print("=" * 60)

        print(
            f"Fault Events       : {total_events}"
        )

        print(
            f"Success   : "
            f"{success_rate:.2%}"
        )

        print(
            f"Mean MTTD          : "
            f"{mean_mttd:.3f}"
        )

        print(
            f"Mean MTTR          : "
            f"{mean_mttr:.3f}"
        )

        print(
            f"Average Messages   : "
            f"{mean_messages:.3f}"
        )

        print("=" * 60)

        print()

        print(
            "Results saved to:"
        )

        print(
            "outputs/csv/"
            "resiot_user_data_results.csv"
        )


# ==========================================================
# Mode 3
# Raw IoT Dataset Analysis
# ==========================================================

def run_raw_data_mode():

    print()

    print("=" * 70)

    print(
        "MODE 3: Raw IoT Dataset Analysis"
    )

    print("=" * 70)

    print()

    filepath = input(

        "Enter path to raw IoT CSV file: "

    ).strip()

    filepath = filepath.strip(
        "\"'"
    )

    print()

    timestamp_column = input(

        "Enter timestamp column name "
        "(press Enter if none): "

    ).strip()

    if not timestamp_column:

        timestamp_column = None

    print()

    device_column = input(

        "Enter device ID column name "
        "(press Enter if none): "

    ).strip()

    if not device_column:

        device_column = None

    # ------------------------------------------
    # Create experiment manager
    # ------------------------------------------

    manager = ExperimentManager(

        episodes=1000,

        seed=42

    )

    # ------------------------------------------
    # Run raw-data analysis
    # ------------------------------------------

    rows = manager.run_resiot_from_raw_data(

        filepath=filepath,

        timestamp_column=timestamp_column,

        device_column=device_column,

        window_size=20,

        z_threshold=3.0

    )

    # ------------------------------------------
    # Print summary
    # ------------------------------------------

    if rows:

        total_events = len(rows)

        successful = sum(

            1

            for row in rows

            if row["Success"]

        )

        success_rate = (
            successful / total_events
        )

        mean_mttd = sum(

            row["MTTD"]

            for row in rows

        ) / total_events

        mean_mttr = sum(

            row["MTTR"]

            for row in rows

        ) / total_events

        print()

        print("=" * 60)

        print(
            "Raw IoT Dataset Evaluation Summary"
        )

        print("=" * 60)

        print(
            f"Detected Events    : "
            f"{total_events}"
        )

        print(
            f" Success   : "
            f"{success_rate:.2%}"
        )

        print(
            f"Mean MTTD          : "
            f"{mean_mttd:.3f}"
        )

        print(
            f"Mean MTTR          : "
            f"{mean_mttr:.3f}"
        )

        print("=" * 60)

        print()

        print(
            "Results saved to:"
        )

        print(
            "outputs/csv/"
            "resiot_raw_data_results.csv"
        )

        # ---------------------------------------------
        # Generate figures
        # ---------------------------------------------

        print()

        print("Generating Figures...")

        plotter = PlotManager(

            csv_dir="outputs/csv",

            fig_dir="outputs/figures"

        )

        plotter.plot_all()

        print("Figures Generated.")

# ==========================================================
# Main
# ==========================================================

def main():

    banner()

    create_directories()

    start = time.time()

    # ------------------------------------------------------
    # Select Mode
    # ------------------------------------------------------

    choice = display_menu()

    # ------------------------------------------------------
    # Mode 1
    # ------------------------------------------------------

    if choice == "1":

        run_synthetic_mode()

    # ------------------------------------------------------
    # Mode 2
    # ------------------------------------------------------

    elif choice == "2":

        run_labelled_data_mode()

    # ------------------------------------------------------
    # Mode 3
    # ------------------------------------------------------

    elif choice == "3":

        run_raw_data_mode()

    # ------------------------------------------------------
    # Invalid Selection
    # ------------------------------------------------------

    else:

        print()

        print(
            "Invalid selection."
        )

        print(
            "Please restart the simulator "
            "and choose 1, 2, or 3."
        )

        return

    # ------------------------------------------------------
    # Completion
    # ------------------------------------------------------

    end = time.time()

    print()

    print("=" * 70)

    print(
        "Execution Completed Successfully"
    )

    print(
        f"Execution Time : "
        f"{end - start:.2f} seconds"
    )

    print("=" * 70)


# ==========================================================
# Entry Point
# ==========================================================

if __name__ == "__main__":

    main()