# Glints Job Scraper and Skill

This project scrapes job listings from Glints Indonesia using Selenium and authenticated cookies, then cleans and normalizes the scraped data into a final edges CSV that can be used for graph visualization (for example, in Gephi). The workflow consists of scraping, cleaning, and generating an edge list linking job titles to skills.

## Project Structure

| File / Folder      | Description                                                                                                                                               |
| ------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scrap-glints.py`  | Scrapes job listings from Glints. Saves raw CSV files into the `csv/` directory.                                                                          |
| `clean-data.py`    | Cleans and normalizes the scraped CSV files, removes noise, standardizes job titles, filters skills, and produces the final CSV containing three columns. |
| `csv/`             | Directory that stores all raw scraped CSV data.                                                                                                           |
| `requirements.txt` | Contains all Python package dependencies for the project.                                                                                                 |

## Important: Cookie Setup

The scraper requires authentication cookies to access job listings. Before running `scrap-glints.py`, update the following section with your own Glints cookies:

```
CUSTOM_COOKIES = [
    {"name": "session", "value": ""},
    {"name": "device_id", "value": ""},
    {"name": "glints_tracking_id", "value": ""},
]
```

## Output

After running `clean-data.py`, the final output is a consolidated CSV with three columns: job title, skill, and normalized cleaned title. This CSV can be imported into graph tools for visualization.

---
