# Conceptual Example: Defining Hierarchy
from google.adk.agents import Agent
import os
import json
import requests
import pandas as pd
from pathlib import Path
from constants import DATA_DOWNLOADS_DIR

GDC_API = "https://api.gdc.cancer.gov"

def get_available_workflows(project_id):
    """Return workflow types available for RNA-seq data in the project."""
    url = f"{GDC_API}/files"
    params = {
        "filters": json.dumps({
            "op": "and",
            "content": [
                {"op": "=", "content": {"field": "cases.project.project_id", "value": project_id}},
                {"op": "=", "content": {"field": "data_type", "value": "Gene Expression Quantification"}}
            ]
        }),
        "fields": "analysis.workflow_type",
        "format": "JSON",
        "size": "5000"
    }

    r = requests.get(url, params=params)
    r.raise_for_status()
    hits = r.json()["data"]["hits"]

    workflows = [h["analysis"]["workflow_type"] for h in hits if "analysis" in h]
    return workflows

#"TCGA-LAML", "TCGA-COAD"
def download_tcga_data(project_id):
    data_dir = Path(DATA_DOWNLOADS_DIR) / "tcga_download" / project_id
    Path(data_dir).mkdir(exist_ok=True, parents=True)

    # --------------------------------------------------
    # STEP 1 – Detect available workflow types
    # --------------------------------------------------
    workflows = get_available_workflows(project_id)

    if not workflows:
        raise ValueError(f"No RNA-seq workflows found for project {project_id}")

    # Pick most common workflow
    workflow_type = pd.Series(workflows).value_counts().idxmax()
    print(f"Using workflow type: {workflow_type}")

    # --------------------------------------------------
    # STEP 2 – Query RNA-seq files
    # --------------------------------------------------
    files_url = f"{GDC_API}/files"

    filter_json = {
        "op": "and",
        "content": [
            {"op": "=", "content": {"field": "cases.project.project_id", "value": project_id}},
            {"op": "=", "content": {"field": "data_type", "value": "Gene Expression Quantification"}},
            {"op": "=", "content": {"field": "experimental_strategy", "value": "RNA-Seq"}},
            {"op": "=", "content": {"field": "analysis.workflow_type", "value": workflow_type}}
        ]
    }

    params = {
        "filters": json.dumps(filter_json),
        "fields": "file_id,file_name,cases.submitter_id",
        "format": "JSON",
        "size": 5000
    }

    r = requests.get(files_url, params=params)
    r.raise_for_status()
    records = r.json()["data"]["hits"]

    file_ids = [rec["file_id"] for rec in records]
    print(f"Found {len(file_ids)} RNA-seq files for {project_id}.")

    if len(file_ids) == 0:
        raise ValueError(f"No files returned. Workflows: {set(workflows)}")

    # --------------------------------------------------
    # STEP 3 – Download tarball (POST /data)
    # --------------------------------------------------
    data_url = f"{GDC_API}/data"
    out_tar = os.path.join(data_dir, f"{project_id}_rnaseq.tar.gz")

    print("Downloading RNA-seq archive...")

    with requests.post(data_url, data={"ids": file_ids}, stream=True) as resp:
        resp.raise_for_status()
        with open(out_tar, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

    print(f"Saved RNA-seq: {out_tar}")

    # --------------------------------------------------
    # STEP 4 – Download clinical metadata
    # --------------------------------------------------
    clin_url = f"{GDC_API}/cases"
    clin_params = {
        "filters": json.dumps({
            "op": "=",
            "content": {"field": "project.project_id", "value": project_id}
        }),
        "fields": ",".join([
            "case_id", "submitter_id",
            "diagnoses.vital_status",
            "diagnoses.days_to_death",
            "diagnoses.days_to_last_follow_up",
            "diagnoses.tumor_stage"
        ]),
        "format": "JSON",
        "size": 5000
    }

    resp = requests.get(clin_url, params=clin_params)
    resp.raise_for_status()

    clinical_df = pd.json_normalize(resp.json()["data"]["hits"])
    clin_file = os.path.join(data_dir, f"{project_id}_clinical_metadata.csv")
    clinical_df.to_csv(clin_file, index=False)

    print(f"Saved clinical metadata: {clin_file}")

    return out_tar, clin_file, workflow_type

# Create parent agent and assign children via sub_agents
root_agent = Agent(
    name="tcga_agent",
    model="gemini-flash-latest",
    description=(
        "Agent to download and process TCGA RNA-seq data for a specified project."
    ),
    instruction=(
        "You are a helpful agent who can download and process TCGA RNA-seq data for a specified project."
    ),
    tools=[get_available_workflows, download_tcga_data],
)

