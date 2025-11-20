import pandas as pd
import glob
import re

files = glob.glob("csv/*.csv")

print("Found files:", files)

df_list = [pd.read_csv(f) for f in files]
df = pd.concat(df_list, ignore_index=True)

print("Total rows before cleaning:", len(df))


TECH_SKILLS = {
    # programming languages
    "python", "java", "javascript", "typescript", "golang", "go",
    "php", "c#", "c++", "ruby", "rust", "scala", "kotlin", "swift",

    # frameworks & libs
    "react", "react.js", "reactjs",
    "vue", "vuejs", "angular", "svelte",
    "nextjs", "nuxt",
    "node", "node.js", "express",
    "spring", "spring boot", "springboot",
    "laravel", "django", "flask", "fastapi",

    # mobile
    "android", "ios", "flutter", "react native",

    # devops tools
    "docker", "kubernetes", "ci/cd", "cicd", "jenkins",
    "ansible", "terraform", "prometheus", "grafana",

    # databases
    "mysql", "postgres", "postgresql", "mongodb", "redis",
    "mariadb", "sqlite", "oracle", "bigquery", "snowflake",

    # cloud
    "aws", "gcp", "azure",

    # backend concepts
    "rest", "rest api", "api",
    "microservices", "rpc", "grpc", "graphql",

    # cybersec
    "networking", "lan", "ids", "ips", "siem",
    "oscp", "burpsuite", "wireshark", "pentest", "tcp/ip",

    # data engineering
    "kafka", "hadoop", "spark", "hive", "airflow",
    "dbt", "databricks", "redshift", "etl", "pipelines",

    # ai/ml
    "machine learning", "ml", "deep learning",
    "nlp", "ai", "opencv",
    "tensorflow", "pytorch", "sklearn",
    "huggingface", "transformers", "llm",

    # misc tech
    "git", "linux", "bash", "shell", "docker-compose",
    "excel", "google sheets"
}

def clean_job_title(t):
    if not isinstance(t, str):
        return None

    t = t.lower().strip()

    # Remove special chars
    t = re.sub(r"[^a-zA-Z\s]", " ", t)

    # Remove noise
    remove_words = [
        "senior", "sr", "junior", "jr", "intern",
        "internship", "lead", "principal", "prefer asap",
        "asap", "remote", "ship", "fulltime", "full time", "bootcamp"
    ]

    for w in remove_words:
        t = t.replace(w, "")

    t = re.sub(r"\s+", " ", t).strip()

    mapping = {
        "backend dev": "backend developer",
        "backend java developer": "backend developer",
        "backend engineer": "backend developer",
        "software engineer": "software engineer",
        "fullstack developer": "full stack developer",
        "ai spesialist": "ai specialist",
        "operational er": "operations engineer",
        "ai engineer tester": "ai engineer",
        "devops e engineer": "devops engineer",
    }

    for k, v in mapping.items():
        if t.startswith(k):
            return v

    return t

df["clean_title"] = df["title"].apply(clean_job_title)

def parse_skill_list(x):
    if isinstance(x, str):
        try:
            lst = eval(x)
            if isinstance(lst, list):
                return lst
        except:
            return []
    return []

df["skills_list"] = df["skills_list"].apply(parse_skill_list)

# REMOVE EMPTY SKILLS
df = df[df["skills_list"].map(len) > 0]

def clean_skill(s):
    if not isinstance(s, str):
        return None

    s = s.lower().strip()

    # normalize common variations
    replacements = {
        "natural language processing": "nlp",
        "microsoft sql server": "sql",
        "google cloud platform": "gcp",
        "amazon web services": "aws",
        "go / golang": "golang",
        "go/golang": "golang",
        "nodejs": "node.js",
        "reactjs": "react.js",
        "vuejs": "vue",
        "ci cd": "ci/cd",
        "cicd": "ci/cd",
        "restful api": "rest api",
        "oop": "oop",
    }

    for key, val in replacements.items():
        if key in s:
            s = val

    # direct match
    if s in TECH_SKILLS:
        return s

    return None

def process_skill_list(lst):
    cleaned = []
    for item in lst:
        skill = clean_skill(item)
        if skill:
            cleaned.append(skill)
    return list(set(cleaned))

df["skills_list"] = df["skills_list"].apply(process_skill_list)
df = df[df["skills_list"].map(len) > 0]

edges = []

for _, row in df.iterrows():
    job = row["clean_title"]
    for skill in row["skills_list"]:
        edges.append({"src": job, "dst": skill})


edges_df = pd.DataFrame(edges)
edges_df.to_csv("csv/gephi_edges.csv", index=False)
edges_df = edges_df.groupby(['src', 'dst']).size().reset_index(name='weight')
edges_df.to_csv("csv/gephi_edges.csv", index=False)

print("Final edge count:", len(edges_df))
print("Saved as gephi_edges.csv")