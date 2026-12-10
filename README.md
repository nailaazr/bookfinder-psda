# Book Finder 📚

**An interactive digital catalog to explore and discover Amazon bestselling books from 2009 to 2019.**

Book Finder is a read-only web application built with Python and Streamlit. It allows users to browse, search, filter, sort, and discover books through an interactive and user-friendly interface.

## ✨ Features

- **Home Dashboard** — Provides an overview of the book collection through summary statistics and interactive visualizations.
- **Book Library** — Displays the book collection with searching, filtering, and sorting functionality.
- **Book Search** — Find books by title or author using a custom Linear Search algorithm.
- **Autocomplete Search** — Provides real-time search suggestions for book titles and author names using a Trie data structure.
- **Filtering** — Narrow down the book collection based on genre, minimum rating, price range, and author.
- **Multi-Level Sorting** — Organize books based on multiple criteria using a custom Merge Sort implementation.
  - Rating
  - Price
  - Title
  - Author
- **Related Books** — Discover similar books based on genre, author, rating, and price using graph-based recommendations and Breadth-First Search (BFS).
- **Book Details** — View detailed information about selected books, including genre, year, reviews, rating, and price.
- **Book Covers** — Retrieve book cover images and additional metadata through the Google Books API when available.
- **Your Activity** — Keep track of recent searches and recently viewed books during the current application session.
- **About** — Provides information about the application and project.

## 🧮 Algorithm Implementation

Book Finder implements custom algorithms and data structures to support book searching, organizing, discovering, and activity tracking.

### 1. Searching Algorithm — Linear Search

The application uses a custom Linear Search algorithm to find books based on user input.

Key characteristics:
- Searches through the book collection sequentially.
- Supports keyword-based and partial text matching.
- Case-insensitive searching.
- Uses AND matching, meaning all search keywords must be found in the book information.
- Supports searching by title and author.

### 2. Autocomplete Algorithm — Trie

The application implements a Trie data structure to provide search suggestions while users type.

Key characteristics:
- Stores book titles and author names in a prefix-based tree structure.
- Searches for matching prefixes efficiently.
- Displays relevant suggestions below the search bar.
- Allows users to select a suggestion to perform a search directly.

### 3. Sorting Algorithm — Merge Sort

The application implements a custom Merge Sort algorithm to organize books based on selected attributes.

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

Additional characteristics:
- Multi-level sorting to organize books using multiple criteria.
- Stable sorting to preserve the relative order of equal elements.
- Missing values are consistently placed at the end, regardless of sorting direction.

### 4. Recommendation Algorithm — Graph and Breadth-First Search (BFS)

The Related Books feature uses a graph-based approach to discover books with similar characteristics.

Implementation details:
- Each book is represented as a node in the graph.
- Edges connect books whose similarity scores meet the defined threshold.
- Similarity is calculated using four attributes: Genre, Author, Rating, and Price.
- BFS explores connected books level by level.
- Books within the same exploration level are ranked using the existing Merge Sort algorithm.

The similarity scoring uses the following attribute weights:

| Attribute | Weight |
|---|---:|
| Genre | 20% |
| Author | 30% |
| Rating | 25% |
| Price | 25% |
| **Total** | **100%** |

This approach helps users discover books related to a selected title rather than simply filtering the collection based on independent criteria.

### 5. Activity Tracking — Sequential Search and Queue-Based History Management

The Your Activity feature uses Sequential Search and a queue-based history management approach to maintain users' recent activity.

It consists of two components:

**Recent Searches**
- Records search queries submitted by users or selected from autocomplete suggestions.
- Uses Sequential Search to check whether a query already exists.
- Moves repeated queries to the most recent position instead of creating duplicate entries.

**Recently Viewed**
- Records books whose detail pages have been opened.
- Uses Sequential Search to identify previously viewed books based on their book IDs.
- Moves previously viewed books to the most recent position.

**History Management**
- Keeps the newest activity at the beginning of the history list.
- Limits each history category to a maximum of 10 entries.
- Removes the oldest activity when the limit is exceeded.
- Allows users to clear their activity history.

The activity history is stored using Streamlit Session State, so users do not need to create an account. The history is maintained during the current application session.

### 6. Book Cover Retrieval — Google Books API

Book Finder integrates the Google Books API to retrieve book cover images and additional metadata when available.

The retrieval process works as follows:
1. Checks the cache for previously retrieved book metadata.
2. Searches using the book title and author as keywords.
3. Retrieves available book cover thumbnails and additional metadata.
4. Displays a fallback image when no matching cover is found.

The application uses caching to reduce repeated API requests and improve loading performance.

Google Books API is used for additional book information and cover retrieval, while the main book information remains based on the original dataset.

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

**Dataset Notes:**

The dataset contains more than 500 records covering Amazon bestselling books from 2009 to 2019. Since a book can appear on the bestseller list across multiple years, the same title may occur in several records with different year values. As a result, the dataset contains approximately 300 unique book titles.

These repeated entries represent the books' appearances in different yearly bestseller lists rather than duplicate records. This also allows the application to explore how consistently certain books appeared on the bestseller list over time.

## 🛠️ Technologies Used

- **Python** — Main programming language
- **Streamlit** — Web application framework
- **Pandas** — Data processing and manipulation
- **Plotly** — Interactive data visualization
- **Google Books API** — Book cover retrieval and additional metadata

## 📁 Project Structure

```text
bookfinder-psda/
│
├── .devcontainer/
│   └── devcontainer.json
│
├── algorithms/
│   ├── __init__.py
│   ├── activity.py
│   ├── autocomplete.py
│   ├── related_books.py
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
│   ├── 3_Your_Activity.py
│   └── 4_About.py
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
| `algorithms/` | Contains custom implementations of searching, sorting, autocomplete, recommendation, and activity management algorithms |
| `data/` | Stores the book dataset and book metadata |
| `pages/` | Contains the Home, Library, Your Activity, and About pages |
| `services/` | Handles book enrichment and Google Books API integration |
| `styles/` | Stores custom CSS styles for the application |
| `utils/` | Contains reusable components, data loading, filtering, and theme utilities |
| `app.py` | Main entry point and navigation configuration of the Streamlit application |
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
