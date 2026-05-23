# Warsaw Salons

![Application demo](demo/screen.png)

## How To Run

From the project root:

```bash
chmod +x start.sh
./start.sh
```

The launcher handles the setup automatically:

- creates the backend virtual environment if it does not exist
- installs Python dependencies from `backend/requirements.txt`
- installs frontend dependencies if `frontend/node_modules` is missing
- starts the backend API
- starts the frontend dev server

After startup, the app is available at:

- Frontend: `http://localhost:5173`
- Backend API: `http://127.0.0.1:8000`

Press `Ctrl+C` in the terminal running `start.sh` to stop both servers.

## Technical Solution

### Backend

The backend is built with **FastAPI**. I chose FastAPI because the scraper was already written in Python, and keeping the API layer in the same ecosystem keeps the project simple. It is also the Python web framework I am most comfortable with, and it works well for small JSON APIs.

The backend uses:

- **FastAPI** for the REST API
- **SQLAlchemy** for database models and queries
- **SQLite** as the local database
- **Pydantic** schemas for API response and update validation
- **Uvicorn** as the development server

The API currently supports:

- listing salons
- reading a single salon by ID
- updating salon data

On startup, the backend creates the database tables and loads salon data from the merged CSV if the database is empty.

### Scraper

The scraper is written in Python with:

- **requests** for fetching Booksy pages
- **BeautifulSoup** for parsing HTML
- **pandas** for CSV export and merging

### Frontend

The frontend is built with:

- **React**
- **TypeScript**
- **Vite**
- **TanStack Query**
- **Tailwind CSS v4**

I used Vite because this is a simple single-page application that fetches and filters API data. A heavier framework such as Next.js would add unnecessary overhead here because the app does not need server-side rendering, file-based routing, or a more complex deployment model.

TanStack Query handles API fetching, caching, and mutation invalidation. Tailwind CSS is used for styling because it keeps the UI work fast and local to the components.

## What I Would Improve With More Time

The first area I would improve is the scraper. Price detection needs to be treated carefully because Booksy pages can contain hidden sections, discounted prices, non-breaking spaces in currency values, and service data that is not always obvious in the visible UI.

I would also collect more data and make the scraper more resilient to Booksy markup changes. The current scraper works for the current data shape, but production scraping would need better validation, retries, and logging.

On the frontend/API side, the current implementation loads all salons at once and filters them in the browser. That is acceptable for the current dataset, but it will become a bottleneck with thousands of records. I would move filtering, sorting, and pagination to the backend, then expose query parameters such as `search`, `district`, `category`, `page`, and `page_size`.

I would also add a debounce hook for search input so the frontend does not hit the backend on every keystroke once filtering becomes server-side.