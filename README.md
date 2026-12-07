# Open Source Issue Finder

**Discover beginner-friendly open-source issues and find contribution opportunities that match your skills.**

Open Source Issue Finder is a Python-based application that helps developers discover relevant GitHub issues. It searches open issues, evaluates their suitability, ranks them using a recommendation algorithm, and allows users to save interesting issues for later.

## Features

### 1. GitHub Issue Discovery
- Search open GitHub issues by programming language, labels, and keywords.
- Sort issues by recently updated, creation date, or comment count.
- Exclude pull requests from search results.
- Support pagination for GitHub search results.

### 2. Intelligent Issue Recommendations
- Match issues against selected programming languages and technical skills.
- Estimate issue difficulty.
- Calculate recommendation scores using multiple factors.
- Rank issues based on their suitability.
- Display matching skills and explanations behind recommendations.

### 3. Bookmark Management
- Save interesting issues.
- Remove saved issues.
- Store bookmarks locally using SQLite.

### 4. Reliable GitHub API Integration
- Handle authentication and rate-limit errors.
- Handle network failures and connection timeouts.
- Validate API responses.
- Validate pagination parameters.
- Handle missing optional issue information.

### 5. User Interface and Backend
- Streamlit dashboard for searching and exploring issues.
- FastAPI backend for application functionality.
- Interactive API documentation through Swagger UI.

## Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | SQLite |
| External API | GitHub REST API |
| HTTP Requests | Requests |
| Testing | Pytest |
| Version Control | Git and GitHub |

## Project Architecture

```text
open-source-issue-finder/
│
├── app/
│   ├── github_client.py
│   ├── main.py
│   ├── database.py
│   ├── config.py
│   ├── recommender.py
│   └── schemas.py
│
├── tests/
│   ├── test_database.py
│   ├── test_difficulty.py
│   ├── test_github_client.py
│   └── test_recommender.py
│
├── streamlit_app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

**Main components:**

- `github_client.py` – Communicates with the GitHub REST API, constructs search queries, and processes issue results.
- `main.py` – Provides FastAPI application routes.
- `database.py` – Manages SQLite bookmark storage.
- `config.py` – Handles application configuration.
- `recommender.py` – Calculates issue recommendation scores and estimates difficulty.
- `streamlit_app.py` – Provides the interactive dashboard.
- `tests/` – Contains automated tests for application functionality.

## Recommendation Algorithm

The application ranks issues using a weighted recommendation score.

| Factor | Weight |
|---|---:|
| Skill and language match | 40% |
| Beginner-friendly contribution labels | 25% |
| Difficulty suitability | 20% |
| Issue recency | 15% |

The recommendation score is calculated using:

```text
Recommendation Score =
    (Match Score × 0.40)
  + (Label Score × 0.25)
  + (Difficulty Score × 0.20)
  + (Recency Score × 0.15)
```

Issues with higher recommendation scores appear first.

The score is a prioritization aid, not a guarantee that an issue is available or suitable. Always verify the issue on GitHub before contributing.

## Installation and Setup

### Prerequisites

- Python 3.10 or newer
- Git
- Internet connection
- Optional GitHub personal access token

### 1. Clone the repository

```powershell
git clone https://github.com/ujjwalkrmfp16-creator/open-source-issue-finder.git

cd open-source-issue-finder
```

### 2. Create a virtual environment

```powershell
py -m venv .venv
```

### 3. Activate the environment

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 5. Configure environment variables

Create a local `.env` file:

```powershell
Copy-Item .env.example .env
```

Add your GitHub token if required:

```env
GITHUB_TOKEN=your_github_token_here
```

A token can help with GitHub API rate limits. Use only the permissions necessary for your application.

**Security:** Never commit your `.env` file or expose your personal access token.

## Running the Application

The backend and frontend run in separate terminals.

### Terminal 1 – Start FastAPI

```powershell
python -m uvicorn app.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### Terminal 2 – Start Streamlit

```powershell
python -m streamlit run streamlit_app.py
```

Dashboard:

`http://localhost:8501`

## API Example

Example GitHub issue search:

```http
GET /issues?language=Python&label=good%20first%20issue&per_page=10
```

The API supports filters such as programming language, labels, keywords, sorting, and pagination.

## Running Tests

Run the complete automated test suite:

```powershell
python -m pytest -v
```

Run tests quietly:

```powershell
python -m pytest -q
```

The test suite covers:

- GitHub search query construction.
- API authentication and rate-limit errors.
- Network failures and timeouts.
- Invalid JSON and unexpected API responses.
- Missing optional issue fields.
- Pagination parameters and validation.
- Pull request filtering.
- Repository name extraction.
- Issue recommendation and ranking functionality.

## Development Roadmap

Planned improvements include:

1. Add repository health metrics.
2. Detect contribution guidelines and repository activity.
3. Improve issue suitability analysis.
4. Add caching to reduce unnecessary API requests.
5. Improve frontend experience and filtering.
6. Add integration tests for the complete application.
7. Explore deployment options for the backend and frontend.

## Contributing

Contributions and suggestions are welcome!

1. Open an issue describing the proposed improvement.
2. Fork the repository.
3. Create a feature branch.

```bash
git switch -c feat/your-feature-name
```

4. Implement the change.
5. Add or update automated tests.
6. Run the test suite.

```bash
python -m pytest -v
```

7. Commit your changes.

```bash
git add .
git commit -m "feat: describe your change"
```

8. Push your branch and open a pull request explaining the change and test results.

## License

This project is intended to use the MIT License. See the `LICENSE` file for the complete license terms.
