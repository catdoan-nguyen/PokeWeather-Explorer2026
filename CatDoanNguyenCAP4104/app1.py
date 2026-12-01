import streamlit as st
import pandas as pd
import time
import os

# Create a folder called data in the main project folder
DATA_FOLDER = "data"
os.makedirs(DATA_FOLDER, exist_ok=True)

# Define CSV file paths for each part of the usability testing
CONSENT_CSV = os.path.join(DATA_FOLDER, "consent_data.csv")
DEMOGRAPHIC_CSV = os.path.join(DATA_FOLDER, "demographic_data.csv")
TASK_CSV = os.path.join(DATA_FOLDER, "task_data.csv")
EXIT_CSV = os.path.join(DATA_FOLDER, "exit_data.csv")


def save_to_csv(data_dict, csv_file):
    """Save one participant response to a CSV file."""
    df_new = pd.DataFrame([data_dict])

    if not os.path.isfile(csv_file):
        df_new.to_csv(csv_file, mode="w", header=True, index=False)
    else:
        df_new.to_csv(csv_file, mode="a", header=False, index=False)


def load_from_csv(csv_file):
    """Load a CSV file, or return an empty DataFrame if it does not exist."""
    if os.path.isfile(csv_file):
        return pd.read_csv(csv_file)
    return pd.DataFrame()


def main():
    st.set_page_config(page_title="Usability Testing Tool", layout="wide")
    st.title("Automated Usability Testing Tool")

    home, consent, demographics, task_tab, exit_tab, report = st.tabs(
        ["Home", "Consent", "Demographics", "Task", "Exit Questionnaire", "Report"]
    )

    # --- TAB 1: HOME ---
    with home:
        st.header("Introduction")
        st.write("""
Welcome to the Automated Usability Testing Platform.

This application guides participants through:

1. Providing consent for data collection.
2. Completing a short demographic questionnaire.
3. Performing usability tasks in PokéWeather Explorer.
4. Answering an exit questionnaire about their experience.
5. Reviewing a summary of the collected results.
        """)

    # --- TAB 2: CONSENT FORM ---
    with consent:
        st.header("Consent Form")
        st.markdown("""
### Informed Consent Agreement

You are invited to participate in a usability study. Your participation is voluntary,
and you may stop at any time.

- **Purpose:** Evaluate the interface design and user workflow of PokéWeather Explorer.
- **Data Collected:** Task completion time, task success, observer notes, and survey responses.
- **Privacy:** The collected data will be used for this educational project.
        """)

        consent_given = st.checkbox(
            "I have read and agree to the terms of this study.",
            key="consent_checkbox"
        )

        if st.button("Submit Consent"):
            if not consent_given:
                st.warning("You must agree to the consent terms before proceeding.")
            else:
                data_dict = {
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "consent_given": consent_given
                }
                save_to_csv(data_dict, CONSENT_CSV)
                st.success("Consent recorded successfully!")

    # --- TAB 3: DEMOGRAPHICS ---
    with demographics:
        st.header("Demographic Questionnaire")

        with st.form("demographic_form"):
            name = st.text_input("Participant ID or Name")
            age = st.number_input("Age", min_value=18, max_value=100, value=20)
            occupation = st.text_input("Major or Occupation")
            familiarity = st.selectbox(
                "Familiarity with similar weather applications",
                [
                    "Beginner (Never or rarely used)",
                    "Intermediate (Occasional use)",
                    "Expert (Frequent use)"
                ]
            )
            submitted = st.form_submit_button("Submit Demographics")

        if submitted:
            if not name.strip() or not occupation.strip():
                st.warning("Please enter the participant ID/name and major or occupation.")
            else:
                data_dict = {
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "name": name.strip(),
                    "age": age,
                    "occupation": occupation.strip(),
                    "familiarity": familiarity
                }
                save_to_csv(data_dict, DEMOGRAPHIC_CSV)
                st.success("Demographic data saved!")

    # --- TAB 4: TASKS ---
    with task_tab:
        st.header("Task Page")
        st.write(
            "Please select a task. Start the timer when the participant begins "
            "and stop it when the participant finishes."
        )

        task_options = [
            "Task 1: Search for the weather in Alaska, USA, and identify the current temperature and weather conditions.",
            "Task 2: Change the temperature unit from Celsius to Fahrenheit and explore the weather forecast.",
            "Task 3: Find the Pokémon associated with the current weather and identify its Pokémon type."
        ]

        selected_task = st.selectbox("Select Task", task_options)

        st.info(
            "Task Description: Ask the participant to complete the selected task "
            "in PokéWeather Explorer without giving them step-by-step instructions."
        )

        # Timer controls
        col1, col2 = st.columns(2)

        with col1:
            if st.button("Start Task Timer"):
                st.session_state["start_time"] = time.time()
                st.session_state.pop("task_duration", None)
                st.info("Timer started...")

        with col2:
            if st.button("Stop Task Timer"):
                if "start_time" in st.session_state:
                    duration = time.time() - st.session_state["start_time"]
                    st.session_state["task_duration"] = round(duration, 2)
                    st.session_state.pop("start_time", None)
                    st.success("Timer stopped.")
                else:
                    st.warning("Please click 'Start Task Timer' first.")

        # Timer feedback
        if "task_duration" in st.session_state:
            st.success(
                f"Recorded Completion Time: "
                f"{st.session_state['task_duration']} seconds"
            )
        elif "start_time" in st.session_state:
            st.warning("Timer is running... Click 'Stop Task Timer' when completed.")

        success = st.radio(
            "Was the task completed successfully?",
            ["Yes", "No", "Partial"],
            horizontal=True
        )

        difficulty = st.slider(
            "How difficult was this task? (1 = Very Easy, 5 = Very Difficult)",
            min_value=1,
            max_value=5,
            value=3
        )

        notes = st.text_area("Observer Notes")

        if st.button("Save Task Results"):
            duration_val = st.session_state.get("task_duration")

            if duration_val is None:
                st.warning("Please start and stop the timer before saving the task.")
            else:
                data_dict = {
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "task": selected_task,
                    "success": success,
                    "difficulty": difficulty,
                    "duration": duration_val,
                    "notes": notes
                }
                save_to_csv(data_dict, TASK_CSV)
                st.success("Task results saved.")

                # Clear timer values after saving
                st.session_state.pop("start_time", None)
                st.session_state.pop("task_duration", None)

    # --- TAB 5: EXIT QUESTIONNAIRE ---
    with exit_tab:
        st.header("Exit Questionnaire")

        with st.form("exit_form"):
            st.write(
                "Please rate your experience using PokéWeather Explorer "
                "on a scale of 1 (Lowest) to 5 (Highest)."
            )

            search_ease = st.slider(
                "1. How easy was it to search for a location?",
                1, 5, 3
            )

            weather_clarity = st.slider(
                "2. How easy was it to understand the weather information?",
                1, 5, 3
            )

            forecast_ease = st.slider(
                "3. How easy was it to explore the weather forecast?",
                1, 5, 3
            )

            pokemon_ease = st.slider(
                "4. How easy was it to find Pokémon based on the weather?",
                1, 5, 3
            )

            satisfaction = st.slider(
                "5. Overall Satisfaction",
                1, 5, 3
            )

            open_feedback = st.text_area(
                "6. What problems did you encounter? What improvements would you suggest?"
            )

            submitted_exit = st.form_submit_button("Submit Exit Questionnaire")

        if submitted_exit:
            data_dict = {
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "satisfaction": satisfaction,
                "search_ease": search_ease,
                "weather_clarity": weather_clarity,
                "forecast_ease": forecast_ease,
                "pokemon_ease": pokemon_ease,
                "feedback": open_feedback
            }

            save_to_csv(data_dict, EXIT_CSV)
            st.success("Exit questionnaire data saved!")

    # --- TAB 6: REPORT & VISUALIZATIONS ---
    with report:
        st.header("Usability Report - Aggregated Results")

        st.subheader("1. Consent Log")
        consent_df = load_from_csv(CONSENT_CSV)
        if not consent_df.empty:
            st.dataframe(consent_df, use_container_width=True)
        else:
            st.info("No consent data available yet.")

        st.subheader("2. Demographics")
        demographic_df = load_from_csv(DEMOGRAPHIC_CSV)
        if not demographic_df.empty:
            st.dataframe(demographic_df, use_container_width=True)
        else:
            st.info("No demographic data available yet.")

        st.subheader("3. Task Performance Data")
        task_df = load_from_csv(TASK_CSV)
        if not task_df.empty:
            st.dataframe(task_df, use_container_width=True)

            if "success" in task_df.columns:
                st.write("**Task Success Rates:**")
                success_counts = task_df["success"].value_counts()
                st.bar_chart(success_counts)

                total_tasks = len(task_df)
                successful_tasks = (task_df["success"] == "Yes").sum()
                success_rate = (successful_tasks / total_tasks) * 100
                st.metric("Task Success Rate", f"{success_rate:.1f}%")

            if "duration" in task_df.columns:
                durations = pd.to_numeric(task_df["duration"], errors="coerce")
                if durations.notna().any():
                    st.metric(
                        "Average Task Completion Time",
                        f"{durations.mean():.2f} seconds"
                    )

            if "difficulty" in task_df.columns:
                difficulties = pd.to_numeric(task_df["difficulty"], errors="coerce")
                if difficulties.notna().any():
                    st.metric(
                        "Average Task Difficulty",
                        f"{difficulties.mean():.2f} / 5"
                    )
        else:
            st.info("No task data available yet.")

        st.subheader("4. Exit Questionnaire Analytics")
        exit_df = load_from_csv(EXIT_CSV)

        if not exit_df.empty:
            st.dataframe(exit_df, use_container_width=True)

            # Handle older CSV files that may not contain every new column
            rating_columns = [
                "satisfaction",
                "search_ease",
                "weather_clarity",
                "forecast_ease",
                "pokemon_ease"
            ]

            for column in rating_columns:
                if column in exit_df.columns:
                    exit_df[column] = pd.to_numeric(exit_df[column], errors="coerce")

            avg_satisfaction = (
                exit_df["satisfaction"].mean()
                if "satisfaction" in exit_df.columns else None
            )
            avg_search = (
                exit_df["search_ease"].mean()
                if "search_ease" in exit_df.columns else None
            )
            avg_weather = (
                exit_df["weather_clarity"].mean()
                if "weather_clarity" in exit_df.columns else None
            )
            avg_forecast = (
                exit_df["forecast_ease"].mean()
                if "forecast_ease" in exit_df.columns else None
            )
            avg_pokemon = (
                exit_df["pokemon_ease"].mean()
                if "pokemon_ease" in exit_df.columns else None
            )

            col1, col2, col3 = st.columns(3)

            if avg_satisfaction is not None:
                col1.metric("Average Satisfaction", f"{avg_satisfaction:.2f} / 5")
            if avg_search is not None:
                col2.metric("Location Search Ease", f"{avg_search:.2f} / 5")
            if avg_weather is not None:
                col3.metric("Weather Information Clarity", f"{avg_weather:.2f} / 5")

            col4, col5 = st.columns(2)
            if avg_forecast is not None:
                col4.metric("Forecast Ease", f"{avg_forecast:.2f} / 5")
            if avg_pokemon is not None:
                col5.metric("Pokémon Search Ease", f"{avg_pokemon:.2f} / 5")

            if "satisfaction" in exit_df.columns:
                st.write("**Satisfaction Rating Distribution:**")
                st.bar_chart(exit_df["satisfaction"].value_counts().sort_index())
        else:
            st.info("No exit questionnaire data available yet.")


if __name__ == "__main__":
    main()
