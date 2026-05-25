# AI-Powered Trading Journal & Analysis App

This is a comprehensive AI-powered trading journal and analysis application built with Flask. It helps traders track their performance, analyze their entry models, and improve their trading discipline through AI-driven insights.

## Features

*   **Screenshot Review:** Upload and analyze trading screenshots.
*   **Entry Model Analysis:** Detects MSS (Market Structure Shift), FVG (Fair Value Gap), and Liquidity Sweeps.
*   **HTF Bias Alignment:** Checks if your trades align with higher timeframe bias.
*   **Setup Quality Scoring:** Assigns a score (0-100) to each setup.
*   **Emotional Entry Warning:** Detects potential emotional or FOMO-driven entries.
*   **Risk Management:** Enforces a maximum 1% risk per trade rule.
*   **Automated Journaling:** Generates journal entries automatically based on AI analysis.
*   **Performance Tracking:** Tracks win rate, portfolio growth, and consistent pairs.

## Tech Stack

*   **Backend:** Flask (Python)
*   **Frontend:** HTML5, CSS3, JavaScript, Chart.js
*   **Database:** SQLite
*   **AI Logic:** Custom Python-based analysis module

## Installation & Deployment

1.  **Extract the Files:** Unzip the provided project file.
2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the Application:**
    ```bash
    python app.py
    ```
4.  **Access the App:** Open your browser and go to `http://127.0.0.1:5000`.

## Project Structure

*   `app.py`: Main Flask application and API endpoints.
*   `ai_analysis.py`: AI analysis logic for trades and screenshots.
*   `database.db`: SQLite database (created on first run).
*   `templates/`: HTML templates.
*   `static/`: CSS, JavaScript, and uploaded screenshots.
*   `requirements.txt`: List of Python dependencies.

## Usage

1.  **Dashboard:** View your portfolio growth and performance metrics.
2.  **New Trade:** Enter your trade details, upload a screenshot, and set your risk (max 1%).
3.  **Journal:** Review your trades and the automatically generated AI insights.
4.  **Analysis:** See which pairs and setups are performing best for you.

---
Created by Manus AI
