from google.adk.agents import Agent
import requests
import xml.etree.ElementTree as ET

# -----------------------------
# PubMed Tools
# -----------------------------

NCBI_SEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
NCBI_SUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"


def fetch_abstracts(pmids):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml"
    }

    r = requests.get(url, params=params)
    r.raise_for_status()

    abstracts = {}
    root = ET.fromstring(r.text)

    for article in root.findall(".//PubmedArticle"):
        pmid = article.findtext(".//PMID")
        abstract_elems = article.findall(".//Abstract/AbstractText")
        abstract_text = " ".join(
            elem.text or "" for elem in abstract_elems
        )
        abstracts[pmid] = abstract_text

    return abstracts


def pubmed_search(query: str, max_results: int = 10):
    """Return PubMed IDs for a given search term."""
    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json"
    }
    r = requests.get(NCBI_SEARCH_URL, params=params)
    r.raise_for_status()
    data = r.json()
    return data.get("esearchresult", {}).get("idlist", [])

def pubmed_summary(pmid_list):
    """Return PubMed metadata for a list of PMIDs."""
    if not pmid_list:
        return []

    params = {
        "db": "pubmed",
        "id": ",".join(pmid_list),
        "retmode": "json"
    }
    r = requests.get(NCBI_SUMMARY_URL, params=params)
    r.raise_for_status()
    data = r.json()

    result = []

    abstracts = fetch_abstracts(pmid_list)
    
    for pmid in pmid_list:
        info = data.get("result", {}).get(pmid, {})
        if info:
            result.append({
                "pmid": pmid,
                "title": info.get("title", ""),
                "journal": info.get("fulljournalname", ""),
                "pubdate": info.get("pubdate", ""),
                "authors": [a.get("name") for a in info.get("authors", [])],
                "abstract": abstracts.get(pmid, "")
            })

    return result

root_agent = Agent(
    name="bio_lit_search_agent",
    model="gemini-flash-latest",
    description=(
        "Agent to answer questions about biological and literary topics."
    ),
    instruction=(
        "You are a helpful agent who can search for information on biological and literary topics. Use the 'pubmed_search' tool to retrieve information about biological topics, and the 'pubmed_summary' tool to retrieve information about literary topics."
    ),
    tools=[pubmed_search, pubmed_summary],
)