# Book Finder 📚

**An interactive digital catalog to explore and discover Amazon bestselling books from 2009 to 2019.**

Book Finder is a read-only web application built with Python and Streamlit. It allows users to browse, search, filter, sort, and explore a collection of bestselling books through an interactive and user-friendly interface.

## ✨ Features

- **Home Dashboard** — Provides an overview of the book collection through summary statistics and interactive visualizations.
- **Book Library** — Displays the complete book collection with search, filtering, and sorting functionality.
- **Book Search** — Find books by title or author.
- **Custom Sorting Algorithms** — Sort books based on four criteria:
  - Rating
  - Price
  - Title
  - Author

  Users can choose between **Ascending (ASC)** and **Descending (DESC)** order depending on their preferences.
- **Book Details** — View detailed information about each selected book.
- **Book Covers** — Retrieve book cover images through the Google Books API when available.

## 🧮 Algorithm Implementation

Book Finder implements custom searching and sorting algorithms to help users efficiently explore and organize the book collection.

### 1. Searching Algorithm — Linear Search

The application uses a custom Linear Search algorithm to find books based on user input.

Key characteristics:
- Searches through the book collection sequentially.
- Supports keyword-based and partial text matching.
- Case-insensitive searching.
- Uses AND matching, meaning all search keywords must be found in the book information.
- Supports searching by title and author.

### 2. Sorting Algorithm — Merge Sort

The application implements the Merge Sort algorithm to organize books based on selected attributes.

Available sorting criteria:

| Attribute | Description |
|---|---|
| Rating | Sort by average book rating |
| Price | Sort by listed book price |
| Title | Sort alphabetically by book title |
| Author | Sort alphabetically by author name |

Each criterion supports:
- **Ascending (ASC)** — Sort values from lowest to highest or A to Z.
- **Descending (DESC)** — Sort values from highest to lowest or Z to A.

**Additional Features:**
- Multi-level sorting to organize books using multiple criteria.
- Stable sorting to preserve the relative order of equal elements.
- Missing values are consistently placed at the end, regardless of sorting direction.

### 3. Book Cover Retrieval — Google Books API

Book Finder integrates the Google Books API to retrieve book cover images.

The retrieval process works as follows:
1. Checks the cache for previously retrieved book covers.
2. Searches using ISBN when available.
3. Uses the book title and author as search keywords when ISBN is unavailable.
4. Retrieves the available book cover thumbnail.
5. Displays a fallback image when no matching cover is found.

The application uses caching to reduce repeated API requests and improve loading performance.

Google Books API is used specifically for book cover retrieval, while the main book information remains based on the original dataset.

## 📊 Dataset

This application uses an Amazon Bestselling Books dataset covering the period from **2009 to 2019**.

The dataset includes the following attributes:

| Attribute | Description |
|---|---|
| Title | Book title |
| Author | Book author |
| Genre | Book category |
| Year | Year the book appeared in the dataset |
| Reviews | Number of customer reviews |
| Rating | Average customer rating |
| Price | Listed book price |

_Note: The dataset contains more than 500 records covering Amazon bestselling books from 2009 to 2019. Since a book can appear on the bestseller list across multiple years, the same title may occur in several records with different year values. As a result, the dataset contains approximately 300 unique book titles.

These repeated entries represent the books' appearances in different yearly bestseller lists rather than duplicate records. This also allows the application to explore how consistently certain books appeared on the bestseller list over time._

## 🛠️ Technologies Used

- **Python** — Main programming language
- **Streamlit** — Web application framework
- **Pandas** — Data processing and manipulation
- **Plotly** — Interactive data visualization
- **Google Books API** — Book cover retrieval

## 📁 Project Structure

```text
bookfinder-psda/
│
├── .devcontainer/
│   └── devcontainer.json
│
├── algorithms/
│   ├── __init__.py
│   ├── searching.py
│   └── sorting.py
│
├── data/
│   ├── book_metadata.json
│   └── books.csv
│
├── pages/
│   ├── 1_Home.py
│   ├── 2_Library.py
│   └── 3_About.py
│
├── services/
│   ├── __init__.py
│   ├── book_enrichment.py
│   └── google_books.py
│
├── styles/
│   └── style.css
│
├── utils/
│   ├── __init__.py
│   ├── components.py
│   ├── data_loader.py
│   ├── filters.py
│   └── theme.py
│
├── README.md
├── app.py
└── requirements.txt
```

### Folder and File Descriptions

| Folder/File | Description |
|---|---|
| `.devcontainer/` | Configuration for the development environment using GitHub Codespaces |
| `algorithms/` | Contains custom searching and sorting algorithm implementations |
| `data/` | Stores the book dataset and book metadata |
| `pages/` | Contains the Home, Library, and About pages |
| `services/` | Handles book enrichment and Google Books API integration |
| `styles/` | Stores custom CSS styles for the application |
| `utils/` | Contains reusable components, data loading, filtering, and theme utilities |
| `app.py` | Main entry point of the Streamlit application |
| `requirements.txt` | Lists the Python libraries and dependencies required by the project |
| `README.md` | Provides project documentation and usage instructions |

## 🚀 Getting Started

Follow these steps to run Book Finder locally on your computer.

### 1. Clone the Repository

```bash
git clone https://github.com/nailaazr/bookfinder-psda.git
```

### 2. Navigate to the Project Directory

```bash
cd bookfinder-psda
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
streamlit run app.py
```

The application will automatically open in your browser. If it doesn't, open the local URL displayed in your terminal.

## 🌐 Live Demo

Try the application here:

[**Open Book Finder**](https://bookfinder-psda.streamlit.app/)

## 👥 Contributors

This project was developed collaboratively by:

1. Hilmiya Nailatul Izzah — 5052251007
2. Jovani Ramadhania Kanedi — 5052251009
3. Hanun Naila Zahra — 5052251021
4. Nabilah Nurusshoffa Maryam — 5052251022

## 🎯 Project Purpose

Book Finder was developed as part of a Data Science academic project to implement searching and sorting algorithms in a practical web application while exploring and presenting data through interactive visualizations.

---

**Book Finder — Find your next favorite book! 📖**
