# Deep Cut

Live Application: https://deep-cut.streamlit.app/

Project Video: https://youtu.be/yOgyjiwWK58

## Project Purpose

Deep Cut is a discovery application designed to help users find lesser-known anime and television shows. Rather than focusing on the most popular titles, the application emphasizes smaller studios, niche productions, older releases, and overlooked series. Users can search, filter, and explore shows while gaining insights into studio prominence and content tags.

## Database Technology

This project uses Supabase PostgreSQL as its database platform. PostgreSQL was selected because the project relies heavily on relational data, many-to-many relationships, joins, aggregations, and data integrity constraints. These features make a relational database an appropriate solution for the application's discovery and analysis goals.

## Database Design

The database follows a normalized relational structure consisting of four primary tables:

### Shows

Stores information about individual shows, including title, description, ranking, release year, type, and associated studio.

### Studios

Stores studio information, including studio name and a derived prominence classification (High, Medium, or Low).

### Tags

Stores descriptive content tags that help categorize shows.

### Show_Tags

A junction table used to implement the many-to-many relationship between shows and tags.

## ETL and Data Engineering

Data was cleaned, standardized, and transformed into a relational model designed for discovery and analysis rather than simply mirroring its original structure.

The ETL process included:

- Data cleaning and standardization
- Relationship mapping across datasets
- Creation of unique identifiers
- Construction of normalized relational tables
- Creation of studio prominence classifications
- Creation of database views used by the application

The resulting schema supports search, filtering, aggregation, and analytical database queries.

## Derived Information

The project derives useful information from the underlying data through:

- Studio prominence classifications
- Studio prominence distributions
- Tag frequency analysis
- Discovery-focused filtering
- Randomized recommendations through Deep Cut Roulette

These derived measures help users identify patterns and discover lesser-known content.

## Application Features

### Discover

Users can search and filter shows by:

- Title
- Release year
- Type
- Studio prominence
- Tags

### Deep Cut Roulette

Provides randomized recommendations from smaller and medium-prominence studios.

### Insights

Displays:

- Show counts by type
- Studio prominence distributions
- Top-ranked examples
- Most frequently used tags

### Explorer

Allows users to inspect individual shows and view associated metadata and tags.

## Technologies Used

- Python
- Streamlit
- Pandas
- Supabase
- PostgreSQL
- SQL

## Running Locally

Install dependencies:

pip install -r requirements.txt

Run the application:

streamlit run app.py

## Design Decisions and Tradeoffs

A PostgreSQL database was selected because relationships between shows, studios, and tags are central to the project. A normalized relational design supports efficient joins, data integrity, and flexible analytical queries.

To improve application responsiveness, the deployed application uses a representative subset of the database through a database view. This reduces load times while preserving meaningful examples from studios across different prominence levels.

One limitation of the current implementation is that recommendations are exploratory rather than personalized. Future improvements could include recommendation scoring, similarity matching, and user-specific preferences.

## Author

Created as the final project for the Bring Your Own Data course.
