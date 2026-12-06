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

## 🛠️ Technologies Used

- **Python** — Main programming language
- **Streamlit** — Web application framework
- **Pandas** — Data processing and manipulation
- **Plotly** — Interactive data visualization
- **Google Books API** — Book cover retrieval

## 📁 Project Structure

```text
Book-Finder/
│
├── app.py
├── pages/
│   ├── 1_Home.py
│   ├── 2_Library.py
│   └── 3_About.py
│
├── algorithms/
│   ├── searching.py
│   └── sorting.py
│
├── services/
│   ├── google_books.py
│   └── book_enrichment.py
│
├── utils/
│   ├── data_loader.py
│   ├── filters.py
│   ├── components.py
│   └── theme.py
│
├── data/
│   └── books.csv
│
├── assets/
│
└── requirements.txt
```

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
