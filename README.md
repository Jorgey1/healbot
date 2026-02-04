# HealBot - AI-Powered Rehabilitation Assistant

HealBot is an AI-powered post-surgical rehabilitation assistant that provides personalized daily recovery plans for patients. It uses AI to generate tailored exercise recommendations, track progress, and provide motivational support throughout the recovery journey.

## Features

- Personalized rehabilitation plans based on surgery type and recovery progress
- Daily health metric tracking (wellness, pain levels, activity)
- AI-generated exercise recommendations with detailed instructions
- Progress tracking across recovery days
- Motivational support and guidance
- Secure user authentication
- HIPAA-aware data handling practices

## Prerequisites

- Python 3.11 or higher
- Poetry (dependency management)
- Relevance.ai API credentials

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd healbot
   ```

2. **Set up Python environment**
   ```bash
   # Using venv
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

   # Or using conda
   conda create -n healbot python=3.11
   conda activate healbot
   ```

3. **Install Poetry and dependencies**
   ```bash
   pip install poetry
   poetry install
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your credentials:
   ```
   RELEVANCE_PROJECT_ID=your-project-id
   RELEVANCE_API_KEY=sk-your-api-key
   RELEVANCE_REGION=f1db6c
   RELEVANCE_AGENT_ID=your-agent-id
   DATABASE_PATH=healbot.db
   DEBUG_MODE=false
   ```

5. **Run the application**
   ```bash
   streamlit run healbot/streamlit.py
   ```

## Usage

1. **Create an account** - Register with your email and password
2. **Accept Terms & Privacy Policy** - Review and accept the legal agreements
3. **Enter surgery information** - Provide details about your surgery
4. **Daily check-in** - Report your wellness metrics each morning
5. **Follow your plan** - Review your personalized exercise recommendations
6. **Track progress** - See your recovery journey over time

## Project Structure

```
healbot/
├── healbot/
│   ├── auth.py              # User authentication
│   ├── config.py            # Configuration management
│   ├── data_models.py       # Pydantic data models
│   ├── database.py          # SQLite database operations
│   ├── legal_pages.py       # Terms & Privacy Policy
│   ├── llm_text_generation.py  # AI integration
│   ├── streamlit.py         # Main application
│   ├── ui_components.py     # Reusable UI components
│   └── utils.py             # Helper functions
├── .env.example             # Environment template
├── pyproject.toml           # Project configuration
└── README.md
```

## Security Features

- Password hashing with salt
- Parameterized SQL queries (SQL injection protection)
- Environment-based credential management
- Session-based authentication
- Consent collection workflow

## Medical Disclaimer

**IMPORTANT**: HealBot is an AI-powered tool for informational purposes only. It is NOT a substitute for professional medical advice, diagnosis, or treatment. Always consult with your physician, physiotherapist, or qualified healthcare provider before starting any exercise program or following rehabilitation recommendations.

## Development

### Running in Development Mode

Set `DEBUG_MODE=true` in your `.env` file to enable debug logging.

### Running Tests

```bash
poetry run pytest
```

## License

[License information here]

## Contributing

[Contribution guidelines here]

## Support

For questions or issues, please [contact information here].
