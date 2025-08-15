# Mascot Product Recommendation & Information Tool

This is the GitLab repository for the **Mascot Query Analyser** developed by the **Center for Hybrid Intelligence**.  
The goal of this project is to provide an AI-powered application that allows users to retrieve data from unstructured natural language queries.

To achieve this, we designed a sequence of small, manageable tasks performed by agents, with the results fed as input to subsequent agents.

This app supports two use cases:

- **Recommendation Queries**: These queries aim to return a list of products that best match a user's description.
- **ID-Based Queries**: These queries reference one or more specific products based on their respective IDs.

These two use cases are handled by separate routes. It is the user's responsibility to ensure they are using the correct interface for the type of query they are entering (a warning message may appear if the AI agent detects misuse).  
The application is hosted at: https://mascot.hybridintelligence.eu/

---

## Recommendation Queries

This route is accessible via `/mascot-product-recommendation/`.  
It leads to an interface where you can enter a **recommendation query** in a text field. Once the AI model completes its processing, you'll be able to review intermediate results and optionally provide "human-in-the-loop" inputs. You can also directly edit the prompts used for information extraction and generation.

The app tries to find the best-matching products from the database according to a number of criteria. Technically, the AI model extracts keywords or keyword groups from the input query corresponding to each **attributes** (search criteria), matches them against known values in the database, ranks products accordingly, and displays the results. Additionally, you can generate a response email based on the input text.

The seven attributes are:

- **Product type**: The actual type of product described (e.g., pants, shirts, shoes).
- **Available colors**: The product's color.
- **Product range**: A classification defined by Mascot (always written in all caps).
- **Certifications**: The product's certification codes (related to safety, physical properties, etc.).
- **Features**: Unique or notable features of the product.
- **Industry name**: The intended workplace environment for the product.
- **Customer segment**: For who the product is designed (age, gender, profession).

> Note: This version does not support information unrelated to those attributes (e.g., logo placement, size, or price), which will be ignored.

All information regarding the backend computations are available in the `backend/recommendation/README.md` document.

---

## ID-Based Queries

This route is accessible via `/mascot-product-information/`.  
It leads to a chatbot-like interface where users can view the history of their interactions.  
You may enter a query **containing a product ID** and ask any related question.

In practice, the AI model attempts to extract an ID, the backend verifies whether it is valid (i.e., the database contains the ID), and then responds using the corresponding product information (in JSON format).

All information regarding the backend computations are available in the `backend/information/README.md` document.

## The Database

We use as a database a .xlsx file that has been turned into a JSON to make it easier to handle the data in the code. The AI can't answer to any question for which the answer is not in this JSON. Note also that some information present in the .xlsx may have been discarded when transforming it into a JSON (as we try to summarize duplicated information).
The whole logic of this transformation can be found in the file `/backend/information/core/reformat_database.py` as well as the result `/backend/information/core/product_database.json`.

---

# Quickstart

## Environment Files

To run the project, add two `.env` files containing settings and credentials. These should be structured as follows:

- **In `./`:**

```.env
# Default values for serving the app
BACKEND_PORT = 3333
FRONTEND_PORT = 8888
```

- **In `/backend`:**

```.env
# Backend settings from /backend/backend/settings.py
DEBUG = False
ALLOWED_HOSTS = ["localhost"]
CSRF_TRUSTED_ORIGINS = ["http://localhost:<your_chosen_frontend_port>"]
CORS_ALLOWED_ORIGINS = ["http://localhost:<your_chosen_frontend_port>"]

# AZURE OpenAI settings

AZURE_ENDPOINT = "your_deployment_endpoint"
AZURE_API_VERSION = "2025-01-01-preview"
GPT_COMPLETION_MODEL = "gpt-4.1-2025-01-01-preview"

# Credentials

# API key for Azure OpenAI
AZURE_OPENAI_KEY = "your_api_key"

# Google credentials for logging (must be written on a single line)
GOOGLE_CREDENTIALS = {}
```

**In `/frontend`:**

```.env
# All variables are uppercase and prefixed with VUE_APP
VUE_APP_BACKEND_URL = "http://localhost:<your_chosen_backend_port>"
VUE_APP_SHEET_ID = "Your Google Sheet ID used for logs"

# URLs used for routing
VUE_APP_RECOMMENDATION_URL = "http://localhost:<your_chosen_frontend_port>/mascot/mascot-product-recommendation/"
VUE_APP_INFORMATION_URL = "http://localhost:<your_chosen_frontend_port>/mascot/mascot-product-information/"
VUE_APP_HOME_URL = "http://localhost:<your_chosen_frontend_port>/mascot/"

VUE_APP_BASE_URL = "/mascot/"
```

## Running via Docker

The project includes a `docker-compose.yml` file and two Dockerfiles (`/backend/Dockerfile` and `/frontend/Dockerfile`) for easy setup.  
After cloning the repository and adding the two `.env` files and run the following command:

```
docker compose up --build -d
```

You might need to create a docker network **caddy** (optional) if you plan to host it via caddy instead of nginx. In that case, you need to uncomment the lines in `docker-compose.yml` refering this network.

## Running Local Development

You can refer to the sections below if you want to run both the frontend and the backend in two separate terminals.

---

# The Overall Structure

## Backend

### Overview

The backend is developed using **Python** and the **Django** framework, offering an easy way to expose Python code as a server hosting useful endpoints for the frontend.

It is composed of five main folders for development:

- `/backend`: the root folder used by Django to route incoming requests.
- `/middleware`: contains basic middleware logic for security purposes (e.g., blocks certain external requests).
- `/recommendation`: handles logic for queries describing a product.
- `/information`: handles logic for queries referencing specific product IDs.
- `/shared`: contains utility functions for using the OpenAI API and Google API to write logs to Google Sheets.

The two most important folders for development and maintenance are `/recommendation` and `/information`.

Django handles requests as follows:

1. `/backend/urls.py` receives the URL and redirects it to either `/recommendation/urls.py` or `/information/urls.py` based on the first segment of the path.
2. The URL is matched against defined patterns, triggering the corresponding function in `views.py`.
3. A `JsonResponse` object is returned at the end of execution.

### Technical Information

To run a local instance of the backend, install dependencies by running one of the following commands from the root folder (the one containing `requirements.txt`):

```Python
pip install -r requirements.txt
```

or

```Python
python -m pip install -r requirements.txt
```

or

```Python
python3 -m pip install -r requirements.txt
```

After that, you can run the following command from the same folder to start a local server on port <your_chosen_backend_port>:

```Python
python manage.py runserver <your_chosen_backend_port>
```

or

```Python
python3 manage.py runserver <your_chosen_backend_port>
```

Access the backend at `http://localhost:<your_chosen_backend_port>`.  
Note: There is no web interface; it’s a pure backend.

### CSRF

The backend uses CSRF cookies for protection against cross-site requests.  
To disable CSRF protection for specific endpoints, use Django’s `@csrf_exempt` decorator on the corresponding view functions.

---

## Frontend

### Overview

The frontend is built using the **Vue** framework, allowing integration of **HTML** and **JavaScript** in single-file components.

Key folders in `/frontend/src`:

- `/router`: Defines route-to-component mappings.
- `/components/information`: Vue components for the **ID-based queries** interface.
- `/components/recommendation`: Vue components for the **recommendation queries** interface.

### Technical Information

This Vue app uses **Babel** (not Vite).  
To install dependencies, run from `/frontend`:

```bash
npm i
```

To start a local development server:

```bash
npm run serve
```

The frontend will be available at `http://localhost:<VUE_APP_PORT>` where `VUE_APP_PORT` is defined in your `.env` file.
