AI-Based Hospital Appointment Scheduler

Project Overview

The AI-Based Hospital Appointment Scheduler is a smart scheduling system designed to optimize hospital appointment allocation. It uses machine learning and priority-based scheduling to manage patient appointments efficiently, reduce waiting time, and improve resource utilization.

Problem Statement

Traditional hospital appointment systems often struggle with long waiting times, appointment conflicts, and handling emergency cases. This project aims to provide an intelligent scheduling solution that considers patient priorities and appointment details.

Key Features

- AI-Based Scheduling: Uses a Decision Tree model for intelligent appointment allocation.
- Priority-Based Allocation: Gives priority to elderly patients, children, and emergency cases.
- Emergency Handling: Considers critical cases such as heart attacks, breathing difficulties, and accidents.
- Waiting Time Optimization: Considers waiting days and appointment timing.
- Conflict Management: Supports priority-based handling of multiple appointment requests.
- Historical Data Analysis: Uses previous appointment records for scheduling decisions.

Technologies Used

- Python
- Machine Learning
- Scikit-learn
- Pandas
- NumPy
- Jupyter Notebook

Machine Learning Approach

The project uses a Decision Tree classification model to assist in determining appointment priorities.

The model considers factors such as:

- Patient age
- Waiting days
- Weekday
- Appointment hour
- Emergency priority

Project Structure

    Hospital-Appointment-Scheduler/
    │
    ├── app_try6.py
    ├── appointment_scheduler_model.pkl
    ├── appointments_history_modified.csv
    ├── priority_encoder.pkl
    ├── projmini1_updated.ipynb
    ├── requirements.txt
    └── .gitignore

Installation and Setup

1. Clone the repository:

   git clone https://github.com/Anagha-gr076/Hospital-Appointment-Scheduler.git

2. Navigate to the project directory:

   cd Hospital-Appointment-Scheduler

3. Create a virtual environment:

   python -m venv .venv

4. Activate the virtual environment:

   .venv\Scripts\activate

5. Install the required dependencies:

   pip install -r requirements.txt

6. Run the application:

   python app_try6.py

Future Enhancements

- Integration with real-time hospital databases.
- Improved emergency appointment handling.
- Doctor availability management.
- Patient notification system.
- Web-based hospital management dashboard.

Project Information

Project Name: AI-Based Hospital Appointment Scheduler

Repository: Hospital-Appointment-Scheduler

Developed using: Python and Machine Learning
